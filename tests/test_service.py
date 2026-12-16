"""Monitoring service tests use mocked RouterOS responses."""

import copy
import socket
from datetime import datetime, timezone

from netrevive import service
from netrevive.client_diagnostics import save as save_client_check
from netrevive.database import approve_baseline, connect, initialize, save_snapshot
from netrevive.routeros import RouterOSClient, Settings
from netrevive.snapshot import build_snapshot
from test_detection import healthy_raw


def test_connection_failure_keeps_an_open_incident(tmp_path, monkeypatch):
    db_path = tmp_path / "service.sqlite3"
    with connect(db_path) as db:
        initialize(db)
        snapshot_id = save_snapshot(db, build_snapshot(healthy_raw()))
        approve_baseline(db, snapshot_id, approval_note="mock test approval")
    monkeypatch.setattr(service, "connect", lambda: connect(db_path))
    monkeypatch.setattr(service, "load_settings", lambda: object())
    raw = copy.deepcopy(healthy_raw())
    raw["dhcp_servers"][0]["disabled"] = "true"

    class Router:
        def __init__(self, settings):
            pass

        def snapshot(self):
            return copy.deepcopy(raw)

    monkeypatch.setattr(service, "RouterOSClient", Router)
    first = service.poll_once()
    assert first["reachability"] == "available"
    assert first["configuration"] == "fault"
    assert first["client_connectivity"] == "not_measured"
    with connect(db_path) as db:
        save_client_check(db, {"schema": 1,
                               "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                               "address": "10.77.20.200", "gateway": "10.77.20.1",
                               "gateway_ping": True, "internet_ping": True, "dns_ok": True})
    assert first["incident_changes"]["opened"]
    # Reserve a loopback port without listening to cause a real transport failure.
    with socket.socket() as offline:
        offline.bind(("127.0.0.1", 0))
        port = offline.getsockname()[1]
        monkeypatch.setenv("NO_PROXY", "127.0.0.1")
        monkeypatch.setattr(service, "RouterOSClient", RouterOSClient)
        monkeypatch.setattr(service, "load_settings",
                            lambda: Settings(f"http://127.0.0.1:{port}/rest", "test", "test", 1))
        outage = service.poll_once()
    assert outage["reachability"] == "unavailable"
    assert outage["configuration"] == "unknown"
    assert outage["client_connectivity"] == "healthy"
    with connect(db_path) as db:
        assert db.execute("SELECT COUNT(*) FROM incidents WHERE status='observed'").fetchone()[0] == 1


def test_no_baseline_makes_no_router_call(tmp_path, monkeypatch):
    db_path = tmp_path / "service.sqlite3"
    monkeypatch.setattr(service, "connect", lambda: connect(db_path))
    monkeypatch.setattr(service, "load_settings", lambda: 1 / 0)
    result = service.poll_once()
    assert result["reachability"] == "not_checked"
    assert result["configuration"] == "unavailable"
