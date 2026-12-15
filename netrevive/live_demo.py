"""Explicit one-fault-at-a-time CHR demonstration with best-effort rollback."""

from __future__ import annotations

import argparse
import sys

from netrevive.controls import get_controls, set_control
from netrevive.database import connect, get_baseline, initialize
from netrevive.recovery import RecoveryBlocked, recover_one
from netrevive.routeros import RouterOSClient, RouterOSWriter
from netrevive.routeros import load_recovery_settings, load_settings
from netrevive.service import poll_once
from netrevive.snapshot import build_snapshot


CASES = {
    "dhcp_disabled": ("dhcp_server", "ip/dhcp-server", "disabled", "true"),
    "client_dns_changed": ("dhcp_network", "ip/dhcp-server/network", "dns-server", "8.8.8.8"),
    "nat_disabled": ("nat", "ip/firewall/nat", "disabled", "true"),
    "client_lan_disabled": ("lan", "interface/ethernet", "disabled", "true"),
}
MANAGEMENT_URL = "http://192.168.56.10/rest"


def run_case(fault_type: str) -> int:
    monitor_settings = load_settings()
    recovery_settings = load_recovery_settings()
    if monitor_settings.base_url != MANAGEMENT_URL or recovery_settings.base_url != MANAGEMENT_URL:
        raise RecoveryBlocked("Demo is limited to the verified CHR management address")
    reader = RouterOSClient(monitor_settings)
    writer = RouterOSWriter(recovery_settings)
    with connect() as db:
        initialize(db)
        approved = get_baseline(db)
        if not approved or approved["snapshot"]["id"] != 2:
            raise RecoveryBlocked("Demo requires approved baseline #2")
        controls = get_controls(db)
        if controls["emergency_stop"] != "false" or controls["paused"] != "false":
            raise RecoveryBlocked("Pause or emergency stop is active")
        original_mode = controls["automation_mode"]
        if original_mode == "automatic":
            raise RecoveryBlocked("Disable automatic mode before a controlled demo")
        baseline = approved["snapshot"]
        before = build_snapshot(reader.snapshot())
        if not before["configuration_healthy"] or before["resources"] != baseline["resources"]:
            raise RecoveryBlocked("Live router does not exactly match the approved baseline")

        resource, path, property_name, bad_value = CASES[fault_type]
        target = baseline["resources"][resource]
        if (path, resource, target[".id"], property_name, target[property_name]) != writer.RESTORES[fault_type]:
            raise RecoveryBlocked("Demo target does not match the writer allowlist")
        restore_fault = {"type": fault_type, "resource": resource,
                         "resource_id": target[".id"], "property": property_name,
                         "expected": target[property_name]}
        injection_attempted = False
        set_control(db, "automation_mode", "manual")
        try:
            injection_attempted = True
            response = writer.session.patch(
                f"{MANAGEMENT_URL}/{path}/{target['.id']}",
                json={property_name: bad_value}, timeout=recovery_settings.timeout,
            )
            response.raise_for_status()
            print(f"Injected {fault_type} on approved record {target['.id']}")
            observed = poll_once()
            print(f"Detection: {observed['configuration']}; "
                  f"incidents opened: {len(observed['incident_changes']['opened'])}")
            if observed["configuration"] != "fault":
                raise RecoveryBlocked("Fault was not classified as repairable")
            result = recover_one(db, reader, writer, fault_type)
            print(f"Recovery incident #{result['incident_id']}: "
                  f"configuration verified={result['config_verified']}; "
                  "client connectivity=not measured")
            if not result["config_verified"]:
                raise RecoveryBlocked("Application readback did not verify the repair")
        finally:
            try:
                if injection_attempted:
                    current = build_snapshot(reader.snapshot())
                    if current["resources"][resource] != target:
                        writer.restore(restore_fault)
                        print("Fallback rollback sent to the approved record")
                    final = build_snapshot(reader.snapshot())
                    if final["resources"] != baseline["resources"] or not final["configuration_healthy"]:
                        raise RecoveryBlocked("Rollback verification failed; inspect CHR console")
                    poll_once()
                    print("Final router configuration matches approved baseline #2")
            finally:
                set_control(db, "automation_mode", original_mode)
                print(f"Automation mode restored to {original_mode}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Test one fixed NetRevive fault on isolated CHR")
    parser.add_argument("fault", choices=CASES)
    parser.add_argument("--confirm", required=True)
    args = parser.parse_args()
    if args.confirm != "TEST-ISOLATED-CHR":
        parser.error("Use --confirm TEST-ISOLATED-CHR for an intentional live test")
    try:
        return run_case(args.fault)
    except Exception as exc:
        print(f"Live test failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
