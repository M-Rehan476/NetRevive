"""Client report tests use constructed probe output, not a live Ubuntu run."""

from datetime import datetime, timedelta, timezone

import pytest

from netrevive.client_diagnostics import _run, latest, save, validate, verify_incident
from netrevive.database import connect, initialize


def report(now):
    return {"schema": 1, "checked_at": now.isoformat(timespec="seconds"),
            "address": "10.77.20.200", "gateway": "10.77.20.1",
            "gateway_ping": True, "internet_ping": True, "dns_ok": True}


def test_client_status_requires_traffic_and_expires(tmp_path):
    now = datetime.now(timezone.utc)
    db = connect(tmp_path / "checks.sqlite3")
    initialize(db)
    assert save(db, report(now))["result"] == "healthy"
    assert latest(db, now)["fresh"] is True
    assert latest(db, now + timedelta(seconds=121))["fresh"] is False
    failed = report(now)
    failed["address"] = ""
    failed["gateway"] = ""
    failed["internet_ping"] = False
    assert save(db, failed)["result"] == "degraded"
    assert latest(db, now)["result"] == "degraded"


def test_rejects_stale_or_malformed_client_report():
    now = datetime.now(timezone.utc)
    with pytest.raises(ValueError, match="stale"):
        validate(report(now - timedelta(minutes=11)), now)
    bad = report(now)
    bad["dns_ok"] = "true"
    with pytest.raises(ValueError, match="true or false"):
        validate(bad, now)
    bad = report(now)
    bad["router_command"] = "/ip service set www disabled=yes"
    with pytest.raises(ValueError, match="Expected"):
        validate(bad, now)


def test_command_timeout_is_a_failed_check(monkeypatch):
    import subprocess
    from netrevive import client_diagnostics

    def time_out(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], timeout=8)

    monkeypatch.setattr(client_diagnostics.subprocess, "run", time_out)
    assert _run("ping", "1.1.1.1").returncode != 0


def test_fresh_report_verifies_only_a_matching_repair(tmp_path):
    now = datetime.now(timezone.utc)
    db = connect(tmp_path / "checks.sqlite3")
    initialize(db)
    with db:
        db.execute(
            """INSERT INTO incidents(fault_type, resource_id, detected_at, status,
               previous_json, expected_json, recovery_finished_at, config_verified)
               VALUES ('nat_disabled', '*1', ?, 'resolved', '{}', '{}', ?, 1)""",
            ((now - timedelta(minutes=1)).isoformat(timespec="seconds"),
             (now - timedelta(seconds=30)).isoformat(timespec="seconds")),
        )
    old = report(now - timedelta(seconds=60))
    save(db, old)
    with pytest.raises(ValueError, match="follow this repair"):
        verify_incident(db, 1)
    save(db, report(now))
    result = verify_incident(db, 1)
    assert result["client_verified"] is True
    assert db.execute("SELECT client_verified FROM incidents WHERE id=1").fetchone()[0] == 1
    assert db.execute("SELECT result FROM verifications WHERE incident_id=1 AND kind='client'").fetchone()[0] == "pass"
    with pytest.raises(ValueError, match="not ready"):
        verify_incident(db, 1)

    with db:
        db.execute(
            """INSERT INTO incidents(fault_type, resource_id, detected_at, status,
               previous_json, expected_json, recovery_finished_at, config_verified)
               VALUES ('dhcp_disabled', '*1', ?, 'resolved', '{}', '{}', ?, 1)""",
            (now.isoformat(timespec="seconds"), now.isoformat(timespec="seconds")),
        )
    with pytest.raises(ValueError, match="already verified another"):
        verify_incident(db, 2)
    degraded = report(now)
    degraded["internet_ping"] = False
    save(db, degraded)
    assert verify_incident(db, 2)["client_verified"] is False
    assert db.execute("SELECT client_verified FROM incidents WHERE id=2").fetchone()[0] == 0
