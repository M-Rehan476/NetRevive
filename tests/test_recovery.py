"""Recovery tests use constructed RouterOS responses and temporary SQLite."""

import copy

import pytest

from netrevive.controls import set_control
from netrevive.database import approve_baseline, connect, initialize, save_snapshot
from netrevive.recovery import RecoveryBlocked, recover_one
from netrevive.routeros import RouterOSWriter, Settings
from netrevive.snapshot import build_snapshot
from test_detection import healthy_raw


def approved_db(tmp_path):
    db = connect(tmp_path / "netrevive.sqlite3")
    initialize(db)
    snapshot_id = save_snapshot(db, build_snapshot(healthy_raw()))
    approve_baseline(db, snapshot_id, approval_note="mock test approval")
    return db


class FakeReader:
    def __init__(self, raw):
        self.raw = raw

    def snapshot(self):
        return copy.deepcopy(self.raw)


class FakeWriter:
    def __init__(self, reader, resource, index=0):
        self.reader = reader
        self.resource = resource
        self.index = index
        self.calls = []

    def restore(self, fault):
        self.calls.append(fault)
        self.reader.raw[self.resource][self.index][fault["property"]] = fault["expected"]


@pytest.mark.parametrize("fault_type,resource,field,bad,index", [
    ("dhcp_disabled", "dhcp_servers", "disabled", "true", 0),
    ("client_dns_changed", "dhcp_networks", "dns-server", "8.8.8.8", 0),
    ("nat_disabled", "nat", "disabled", "true", 0),
    ("client_lan_disabled", "interfaces", "disabled", "true", 1),
])
def test_manual_repair_verifies_only_named_property(tmp_path, fault_type, resource, field, bad, index):
    with approved_db(tmp_path) as db:
        set_control(db, "automation_mode", "manual")
        raw = healthy_raw()
        raw[resource][index][field] = bad
        reader = FakeReader(raw)
        writer = FakeWriter(reader, resource, index)
        result = recover_one(db, reader, writer, fault_type)
        assert result["config_verified"] is True
        assert result["client_verified"] is None
        assert len(writer.calls) == 1
        assert writer.calls[0]["property"] == field
        row = db.execute("SELECT status, attempt_count, config_verified, client_verified "
                         "FROM incidents").fetchone()
        assert (row["status"], row["attempt_count"], row["config_verified"],
                row["client_verified"]) == ("resolved", 1, 1, None)


def test_monitor_only_and_management_change_block_write(tmp_path):
    with approved_db(tmp_path) as db:
        raw = healthy_raw()
        raw["dhcp_servers"][0]["disabled"] = "true"
        reader = FakeReader(raw)
        writer = FakeWriter(reader, "dhcp_servers")
        with pytest.raises(RecoveryBlocked, match="manual mode"):
            recover_one(db, reader, writer, "dhcp_disabled")
        assert writer.calls == []

        set_control(db, "automation_mode", "manual")
        raw["interfaces"][2]["mac-address"] = "00:11:22:33:44:55"
        with pytest.raises(RecoveryBlocked, match="identity"):
            recover_one(db, reader, writer, "dhcp_disabled")
        assert writer.calls == []


def test_emergency_stop_blocks_manual_repair(tmp_path):
    with approved_db(tmp_path) as db:
        set_control(db, "automation_mode", "manual")
        set_control(db, "emergency_stop", "true")
        raw = healthy_raw()
        raw["nat"][0]["disabled"] = "true"
        reader = FakeReader(raw)
        writer = FakeWriter(reader, "nat")
        with pytest.raises(RecoveryBlocked, match="Emergency stop"):
            recover_one(db, reader, writer, "nat_disabled")
        assert writer.calls == []


def test_pause_blocks_repair_and_automatic_mode_requires_explicit_source(tmp_path):
    with approved_db(tmp_path) as db:
        set_control(db, "automation_mode", "automatic")
        set_control(db, "paused", "true")
        raw = healthy_raw()
        raw["nat"][0]["disabled"] = "true"
        reader = FakeReader(raw)
        writer = FakeWriter(reader, "nat")
        with pytest.raises(RecoveryBlocked, match="paused"):
            recover_one(db, reader, writer, "nat_disabled", source="automatic")
        assert writer.calls == []
        set_control(db, "paused", "false")
        result = recover_one(db, reader, writer, "nat_disabled", source="automatic")
        assert result["config_verified"] is True
        assert len(writer.calls) == 1


def test_failed_readback_remains_open_and_cooldown_blocks_retry(tmp_path):
    with approved_db(tmp_path) as db:
        set_control(db, "automation_mode", "manual")
        raw = healthy_raw()
        raw["dhcp_servers"][0]["disabled"] = "true"
        reader = FakeReader(raw)

        class NoopWriter:
            def restore(self, fault):
                pass

        result = recover_one(db, reader, NoopWriter(), "dhcp_disabled")
        assert result["config_verified"] is False
        assert db.execute("SELECT status FROM incidents").fetchone()[0] == "observed"
        with pytest.raises(RecoveryBlocked, match="cooldown"):
            recover_one(db, reader, NoopWriter(), "dhcp_disabled")
        assert db.execute("SELECT attempt_count FROM incidents").fetchone()[0] == 1


def test_writer_uses_only_allowlisted_patch_path_and_body():
    class Response:
        def raise_for_status(self):
            pass

    class Session:
        def __init__(self):
            self.calls = []

        def patch(self, url, *, json, timeout):
            self.calls.append((url, json, timeout))
            return Response()

    session = Session()
    writer = RouterOSWriter(Settings("http://192.168.56.10/rest", "recovery", "private", 5), session)
    writer.restore({"type": "nat_disabled", "resource": "nat", "resource_id": "*1",
                    "property": "disabled", "expected": "false"})
    assert session.calls == [("http://192.168.56.10/rest/ip/firewall/nat/*1",
                              {"disabled": "false"}, 5)]
    with pytest.raises(ValueError):
        writer.restore({"type": "nat_disabled", "resource": "nat", "resource_id": "*1/../../ip/service",
                        "property": "disabled", "expected": "false"})
    with pytest.raises(ValueError):
        writer.restore({"type": "client_lan_disabled", "resource": "lan", "resource_id": "*2",
                        "property": "disabled", "expected": "false"})
    assert len(session.calls) == 1
