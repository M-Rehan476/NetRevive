"""Incident tests use constructed router responses and temporary databases."""

import copy
import json

from netrevive.database import connect, initialize
from netrevive.detection import detect_faults
from netrevive.incidents import record_detection
from netrevive.snapshot import build_snapshot
from test_detection import healthy_raw


def test_deduplicates_and_resolves_only_from_complete_detection(tmp_path):
    baseline = build_snapshot(healthy_raw())
    changed = copy.deepcopy(healthy_raw())
    changed["dhcp_servers"][0]["disabled"] = "true"
    changed["nat"][0]["disabled"] = "true"
    db_path = tmp_path / "netrevive.sqlite3"

    with connect(db_path) as db:
        initialize(db)
        first = record_detection(db, detect_faults(build_snapshot(changed), baseline))
        assert len(first["opened"]) == 2
        assert not first["resolved"]
        second = record_detection(db, detect_faults(build_snapshot(changed), baseline))
        assert second["opened"] == []
        assert set(second["still_open"]) == set(first["opened"])
        assert db.execute("SELECT COUNT(*) FROM incidents").fetchone()[0] == 2

        blocked = {"status": "blocked", "faults": [], "blockers": ["router identity changed"]}
        assert record_detection(db, blocked) == {"opened": [], "still_open": [], "resolved": []}
        assert db.execute("SELECT COUNT(*) FROM incidents WHERE status='observed'").fetchone()[0] == 2

        changed["nat"][0].pop("disabled")
        third = record_detection(db, detect_faults(build_snapshot(changed), baseline))
        assert len(third["resolved"]) == 1
        assert len(third["still_open"]) == 1
        fourth = record_detection(db, detect_faults(baseline, baseline))
        assert len(fourth["resolved"]) == 1
        assert db.execute("SELECT COUNT(*) FROM incidents WHERE status='observed'").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM incidents WHERE resolved_at IS NOT NULL").fetchone()[0] == 2

        raw = db.execute("SELECT previous_json, expected_json, action, config_verified, "
                         "client_verified FROM incidents WHERE fault_type='dhcp_disabled'").fetchone()
        assert json.loads(raw["previous_json"]) == {"disabled": "true"}
        assert json.loads(raw["expected_json"]) == {"disabled": "false"}
        assert raw["action"] is None
        assert raw["config_verified"] is None
        assert raw["client_verified"] is None


def test_reappearing_fault_gets_new_incident(tmp_path):
    baseline = build_snapshot(healthy_raw())
    changed = copy.deepcopy(healthy_raw())
    changed["dhcp_servers"][0]["disabled"] = "true"
    fault = detect_faults(build_snapshot(changed), baseline)
    healthy = detect_faults(baseline, baseline)
    with connect(tmp_path / "netrevive.sqlite3") as db:
        initialize(db)
        first_id = record_detection(db, fault)["opened"][0]
        record_detection(db, healthy)
        next_id = record_detection(db, fault)["opened"][0]
        assert next_id != first_id
        assert db.execute("SELECT COUNT(*) FROM incidents").fetchone()[0] == 2


def test_phase5_database_migrates_incident_timestamps(tmp_path):
    with connect(tmp_path / "old.sqlite3") as db:
        db.execute("""CREATE TABLE incidents (
            id INTEGER PRIMARY KEY, fault_type TEXT NOT NULL, resource_id TEXT NOT NULL,
            detected_at TEXT NOT NULL, status TEXT NOT NULL, previous_json TEXT NOT NULL,
            expected_json TEXT NOT NULL, action TEXT, recovery_started_at TEXT,
            recovery_finished_at TEXT, duration_ms INTEGER, config_verified INTEGER,
            client_verified INTEGER, error_message TEXT)""")
        initialize(db)
        columns = {row["name"] for row in db.execute("PRAGMA table_info(incidents)")}
        assert {"last_seen_at", "resolved_at"} <= columns
