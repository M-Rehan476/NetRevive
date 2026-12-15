import copy
import sqlite3

import pytest

from netrevive.database import (
    approve_baseline, connect, get_baseline, get_snapshot, initialize, save_snapshot,
)
from netrevive.snapshot import build_snapshot, compare_snapshots


def healthy_raw():
    return {
        "identity": {"name": "CHR", "secret": "must-not-save"},
        "resource": {"version": "7.24.8", "serial-number": "must-not-save"},
        "interfaces": [
            {".id": "*2", "name": "ether1", "mac-address": "08:00:27:AE:B8:98"},
            {".id": "*3", "name": "ether2", "mac-address": "08:00:27:7F:E7:DF",
             "disabled": "false", "private-field": "must-not-save"},
            {".id": "*4", "name": "ether3", "mac-address": "08:00:27:F8:E5:55"},
        ],
        "addresses": [
            {".id": "*2", "address": "192.168.56.10/24", "interface": "ether3"},
            {".id": "*3", "address": "10.77.20.1/24", "interface": "ether2"},
        ],
        "dhcp_servers": [
            {".id": "*1", "name": "netrevive-dhcp", "interface": "ether2",
             "address-pool": "netrevive-pool", "disabled": "false"},
        ],
        "dhcp_networks": [
            {".id": "*1", "address": "10.77.20.0/24", "gateway": "10.77.20.1",
             "dns-server": "1.1.1.1"},
        ],
        "nat": [
            {".id": "*1", "comment": "netrevive-managed-nat", "chain": "srcnat",
             "src-address": "10.77.20.0/24", "out-interface": "ether1",
             "action": "masquerade"},
        ],
    }


def test_snapshot_whitelists_fields_and_requires_unique_resources():
    raw = healthy_raw()
    snapshot = build_snapshot(raw)
    assert snapshot["configuration_healthy"]
    assert "must-not-save" not in str(snapshot)
    assert snapshot["resources"]["nat"]["disabled"] == "false"

    raw["dhcp_servers"].append(copy.deepcopy(raw["dhcp_servers"][0]))
    ambiguous = build_snapshot(raw)
    assert not ambiguous["configuration_healthy"]
    assert ambiguous["resources"]["dhcp_server"] is None


def test_dns_change_is_visible_in_diff():
    raw = healthy_raw()
    baseline = build_snapshot(raw)
    raw["dhcp_networks"][0]["dns-server"] = "8.8.8.8"
    current = build_snapshot(raw)
    assert not current["configuration_healthy"]
    assert compare_snapshots(current, baseline) == [
        {"resource": "dhcp_network", "field": "dns-server",
         "expected": "1.1.1.1", "actual": "8.8.8.8"}
    ]


def test_database_starts_monitor_only_and_requires_review(tmp_path):
    with connect(tmp_path / "netrevive.sqlite3") as db:
        initialize(db)
        settings = dict(db.execute("SELECT key, value FROM settings").fetchall())
        assert settings == {"automation_mode": "monitor_only", "paused": "false",
                            "emergency_stop": "false"}
        healthy_id = save_snapshot(db, build_snapshot(healthy_raw()))
        assert get_snapshot(db, healthy_id)["configuration_healthy"]
        assert get_baseline(db) is None
        with pytest.raises(ValueError, match="approval note"):
            approve_baseline(db, healthy_id, approval_note=" ")

        raw = healthy_raw()
        raw["dhcp_servers"][0]["disabled"] = "true"
        unhealthy_id = save_snapshot(db, build_snapshot(raw))
        with pytest.raises(ValueError, match="healthy"):
            approve_baseline(db, unhealthy_id, approval_note="student approved")
        with pytest.raises(ValueError, match="most recent"):
            approve_baseline(db, healthy_id, approval_note="student approved")
        assert get_baseline(db) is None

        reviewed_id = save_snapshot(db, build_snapshot(healthy_raw()))
        approve_baseline(db, reviewed_id, approval_note="test approval of reviewed candidate")
        approved = get_baseline(db)
        assert approved["snapshot"]["id"] == reviewed_id
        assert approved["approval_note"] == "test approval of reviewed candidate"


def test_database_foreign_keys_enabled(tmp_path):
    with connect(tmp_path / "netrevive.sqlite3") as db:
        initialize(db)
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(
                "INSERT INTO approved_baseline(singleton,snapshot_id,approved_at,approval_note) "
                "VALUES (1,999,'now','invalid')"
            )
