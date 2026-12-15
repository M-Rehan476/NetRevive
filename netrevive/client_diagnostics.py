"""Fixed Ubuntu connectivity checks and time-limited operator import.

The Ubuntu VM has only an internal LAN adapter. Its console report is imported
locally; a CHR DHCP lease alone is never treated as client connectivity.
"""

from __future__ import annotations

import ipaddress
import json
import sqlite3
import subprocess
from datetime import datetime, timezone


REPORT_MAX_AGE_SECONDS = 600
DISPLAY_MAX_AGE_SECONDS = 120


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=8, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return subprocess.CompletedProcess(args, returncode=124, stdout="", stderr="")


def collect() -> dict:
    """Run only the fixed checks from the Ubuntu client console."""
    try:
        addresses = json.loads(_run("ip", "-j", "address", "show", "dev", "enp0s3").stdout)
        routes = json.loads(_run("ip", "-j", "route", "show", "default").stdout)
    except json.JSONDecodeError:
        addresses, routes = [], []
    ipv4 = next((item["local"] for interface in addresses
                 for item in interface.get("addr_info", [])
                 if item.get("family") == "inet"), "")
    gateway = next((item.get("gateway", "") for item in routes
                    if item.get("dev") == "enp0s3"), "")
    return {
        "schema": 1,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "address": ipv4,
        "gateway": gateway,
        "gateway_ping": _run("ping", "-n", "-c", "2", "-W", "2", "10.77.20.1").returncode == 0,
        "internet_ping": _run("ping", "-n", "-c", "2", "-W", "2", "1.1.1.1").returncode == 0,
        "dns_ok": _run("getent", "ahostsv4", "example.com").returncode == 0,
    }


def validate(report: object, now: datetime | None = None) -> dict:
    if not isinstance(report, dict) or set(report) != {
        "schema", "checked_at", "address", "gateway", "gateway_ping", "internet_ping", "dns_ok"
    } or type(report["schema"]) is not int or report["schema"] != 1:
        raise ValueError("Expected one NetRevive client diagnostic report")
    now = now or datetime.now(timezone.utc)
    try:
        checked = datetime.fromisoformat(report["checked_at"])
        address = ipaddress.ip_address(report["address"]) if report["address"] else None
        gateway = ipaddress.ip_address(report["gateway"]) if report["gateway"] else None
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError("Invalid diagnostic time or address") from exc
    if checked.tzinfo is None or not -30 <= (now - checked).total_seconds() <= REPORT_MAX_AGE_SECONDS:
        raise ValueError("Diagnostic report is stale or from the future")
    for key in ("gateway_ping", "internet_ping", "dns_ok"):
        if type(report[key]) is not bool:
            raise ValueError("Diagnostic results must be true or false")
    healthy = (address is not None and address in ipaddress.ip_network("10.77.20.0/24")
               and gateway == ipaddress.ip_address("10.77.20.1")
               and all(report[key] for key in ("gateway_ping", "internet_ping", "dns_ok")))
    return {**report, "result": "healthy" if healthy else "degraded"}


def save(db: sqlite3.Connection, report: dict) -> dict:
    valid = validate(report)
    with db:
        db.execute(
            """INSERT INTO client_checks
               (checked_at, recorded_at, address, gateway, gateway_ping, internet_ping, dns_ok, result)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (valid["checked_at"], datetime.now(timezone.utc).isoformat(timespec="seconds"),
             valid["address"], valid["gateway"], int(valid["gateway_ping"]),
             int(valid["internet_ping"]), int(valid["dns_ok"]), valid["result"]),
        )
    return valid


def latest(db: sqlite3.Connection, now: datetime | None = None) -> dict | None:
    row = db.execute("SELECT * FROM client_checks ORDER BY id DESC LIMIT 1").fetchone()
    if row is None:
        return None
    now = now or datetime.now(timezone.utc)
    age = (now - datetime.fromisoformat(row["checked_at"])).total_seconds()
    return {"id": row["id"], "linked_incident_id": row["incident_id"],
            "checked_at": row["checked_at"], "address": row["address"],
            "gateway": row["gateway"], "gateway_ping": bool(row["gateway_ping"]),
            "internet_ping": bool(row["internet_ping"]), "dns_ok": bool(row["dns_ok"]),
            "result": row["result"], "fresh": 0 <= age <= DISPLAY_MAX_AGE_SECONDS,
            "source": "Ubuntu console report (operator imported)"}


def current_status(db: sqlite3.Connection) -> str:
    check = latest(db)
    return check["result"] if check and check["fresh"] else "stale" if check else "not_measured"


def verify_incident(db: sqlite3.Connection, incident_id: int) -> dict:
    """Attach a fresh, after-repair client report to one resolved incident."""
    if type(incident_id) is not int or incident_id < 1:
        raise ValueError("Choose a valid incident ID")
    incident = db.execute(
        """SELECT id, status, config_verified, client_verified, recovery_finished_at
           FROM incidents WHERE id=?""", (incident_id,)
    ).fetchone()
    if (incident is None or incident["status"] != "resolved"
            or incident["config_verified"] != 1 or incident["client_verified"] is not None
            or not incident["recovery_finished_at"]):
        raise ValueError("Incident is not ready for client verification")
    check = latest(db)
    if check is None or not check["fresh"]:
        raise ValueError("A fresh Ubuntu client report is required")
    delay = (datetime.fromisoformat(check["checked_at"])
             - datetime.fromisoformat(incident["recovery_finished_at"])).total_seconds()
    if not 0 <= delay <= REPORT_MAX_AGE_SECONDS:
        raise ValueError("Client check must follow this repair within ten minutes")
    passed = check["result"] == "healthy"
    with db:
        reserved = db.execute(
            "UPDATE client_checks SET incident_id=? WHERE id=? AND incident_id IS NULL",
            (incident_id, check["id"]),
        )
        if reserved.rowcount != 1:
            raise ValueError("This client report already verified another incident")
        db.execute("UPDATE incidents SET client_verified=? WHERE id=?", (int(passed), incident_id))
        db.execute(
            """INSERT INTO verifications(incident_id, checked_at, kind, result, details_json)
               VALUES (?, ?, 'client', ?, ?)""",
            (incident_id, check["checked_at"], "pass" if passed else "fail",
             json.dumps({"client_check_id": check["id"], "source": check["source"]})),
        )
    return {"incident_id": incident_id, "client_verified": passed,
            "client_check_id": check["id"]}


def main() -> None:
    print(json.dumps(collect(), indent=2))


if __name__ == "__main__":
    main()
