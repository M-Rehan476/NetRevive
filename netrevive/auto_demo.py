"""Prove one real CHR fault is repaired by the dashboard monitor, without a manual repair call."""

from __future__ import annotations

import argparse
import sys
from time import monotonic, sleep

from netrevive.controls import get_controls, set_control
from netrevive.database import connect, get_baseline, initialize
from netrevive.live_demo import CASES, MANAGEMENT_URL
from netrevive.recovery import RecoveryBlocked
from netrevive.routeros import RouterOSClient, RouterOSWriter
from netrevive.routeros import load_recovery_settings, load_settings
from netrevive.service import poll_once
from netrevive.snapshot import build_snapshot


def run_case(fault_type: str) -> int:
    monitor_settings = load_settings()
    recovery_settings = load_recovery_settings()
    if monitor_settings.base_url != MANAGEMENT_URL or recovery_settings.base_url != MANAGEMENT_URL:
        raise RecoveryBlocked("Demo is limited to the verified CHR management address")
    reader = RouterOSClient(monitor_settings)
    writer = RouterOSWriter(recovery_settings)
    resource, path, property_name, bad_value = CASES[fault_type]

    with connect() as db:
        initialize(db)
        approved = get_baseline(db)
        if not approved or approved["snapshot"]["id"] != 2:
            raise RecoveryBlocked("Demo requires approved baseline #2")
        controls = get_controls(db)
        if controls != {"automation_mode": "monitor_only", "paused": "false",
                        "emergency_stop": "false"}:
            raise RecoveryBlocked("Start in Monitor only with pause and emergency stop off")
        baseline = approved["snapshot"]
        before = build_snapshot(reader.snapshot())
        if not before["configuration_healthy"] or before["resources"] != baseline["resources"]:
            raise RecoveryBlocked("Live router does not exactly match approved baseline #2")
        target = baseline["resources"][resource]
        if (path, resource, target[".id"], property_name, target[property_name]) != writer.RESTORES[fault_type]:
            raise RecoveryBlocked("Demo target does not match the writer allowlist")
        previous_id = db.execute("SELECT COALESCE(MAX(id), 0) FROM incidents").fetchone()[0]
        rollback_fault = {"type": fault_type, "resource": resource,
                          "resource_id": target[".id"], "property": property_name,
                          "expected": target[property_name]}

        injected = False
        set_control(db, "automation_mode", "automatic")
        try:
            response = writer.session.patch(
                f"{MANAGEMENT_URL}/{path}/{target['.id']}",
                json={property_name: bad_value}, timeout=recovery_settings.timeout,
            )
            injected = True
            response.raise_for_status()
            print(f"Injected {fault_type} on approved record {target['.id']}; waiting for monitor")

            deadline = monotonic() + 45
            while monotonic() < deadline:
                incident = db.execute(
                    """SELECT id, action, status, attempt_count, config_verified,
                              recovery_finished_at, error_message
                       FROM incidents WHERE id > ? AND fault_type = ? AND resource_id = ?
                       ORDER BY id DESC LIMIT 1""",
                    (previous_id, fault_type, target[".id"]),
                ).fetchone()
                if incident and incident["recovery_finished_at"]:
                    if not (incident["action"] or "").startswith("automatic: "):
                        raise RecoveryBlocked("Incident did not use automatic recovery")
                    if incident["config_verified"] != 1 or incident["status"] != "resolved":
                        raise RecoveryBlocked("Automatic recovery did not verify configuration")
                    print(f"Automatic incident #{incident['id']}: one attempt="
                          f"{incident['attempt_count'] == 1}; configuration verified")
                    break
                sleep(0.5)
            else:
                raise RecoveryBlocked("Automatic recovery did not finish within 45 seconds")
        finally:
            set_control(db, "automation_mode", "monitor_only")
            print("Automation mode restored to monitor_only")
            if injected:
                current = build_snapshot(reader.snapshot())
                if current["resources"][resource] != target:
                    writer.restore(rollback_fault)
                    print("Fallback rollback sent to approved record")
                final = build_snapshot(reader.snapshot())
                if final["resources"] != baseline["resources"] or not final["configuration_healthy"]:
                    raise RecoveryBlocked("Final baseline check failed; inspect CHR console")
                poll_once()
                print("Final router configuration matches approved baseline #2")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Test one automatic repair on isolated CHR")
    parser.add_argument("fault", choices=CASES)
    parser.add_argument("--confirm", required=True)
    args = parser.parse_args()
    if args.confirm != "TEST-ISOLATED-CHR-AUTO":
        parser.error("Use --confirm TEST-ISOLATED-CHR-AUTO for an intentional live test")
    try:
        return run_case(args.fault)
    except Exception as exc:
        print(f"Live automatic test failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
