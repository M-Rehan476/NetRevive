"""Detection tests use constructed RouterOS responses, not a live router."""

import copy

import pytest

from netrevive.detection import detect_faults
from netrevive.database import approve_baseline, connect, initialize, save_snapshot
from netrevive import monitor
from netrevive.routeros import RouterError
from netrevive.snapshot import build_snapshot


def healthy_raw():
    return {
        "identity": {"name": "CHR"},
        "resource": {"version": "7.24.8 (long-term)"},
        "interfaces": [
            {".id": "*2", "name": "ether1", "mac-address": "08:00:27:AE:B8:98"},
            {".id": "*3", "name": "ether2", "mac-address": "08:00:27:7F:E7:DF", "disabled": "false"},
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


@pytest.mark.parametrize("resource,field,value,fault_type", [
    ("dhcp_servers", "disabled", "true", "dhcp_disabled"),
    ("dhcp_networks", "dns-server", "8.8.8.8", "client_dns_changed"),
    ("nat", "disabled", "true", "nat_disabled"),
    ("interfaces", "disabled", "true", "client_lan_disabled"),
])
def test_detects_each_supported_fault(resource, field, value, fault_type):
    raw = healthy_raw()
    baseline = build_snapshot(raw)
    changed = copy.deepcopy(raw)
    record = changed[resource][1] if resource == "interfaces" else changed[resource][0]
    record[field] = value
    result = detect_faults(build_snapshot(changed), baseline)
    assert result["status"] == "fault"
    assert result["blockers"] == []
    assert [fault["type"] for fault in result["faults"]] == [fault_type]


def test_simultaneous_faults_are_separate():
    raw = healthy_raw()
    changed = copy.deepcopy(raw)
    changed["dhcp_servers"][0]["disabled"] = "true"
    changed["nat"][0]["disabled"] = "true"
    result = detect_faults(build_snapshot(changed), build_snapshot(raw))
    assert {fault["type"] for fault in result["faults"]} == {"dhcp_disabled", "nat_disabled"}


def test_changed_management_identity_blocks_repair_classification():
    raw = healthy_raw()
    changed = copy.deepcopy(raw)
    changed["interfaces"][2]["mac-address"] = "00:11:22:33:44:55"
    result = detect_faults(build_snapshot(changed), build_snapshot(raw))
    assert result["status"] == "blocked"
    assert result["faults"] == []
    assert "management guardrail changed" in result["blockers"]


def test_missing_managed_resource_is_blocked_not_inferred_disabled():
    raw = healthy_raw()
    changed = copy.deepcopy(raw)
    changed["dhcp_servers"] = []
    result = detect_faults(build_snapshot(changed), build_snapshot(raw))
    assert result["status"] == "blocked"
    assert result["faults"] == []
    assert "dhcp_server is missing or ambiguous" in result["blockers"]


def test_unrelated_nat_change_blocks_repair():
    raw = healthy_raw()
    changed = copy.deepcopy(raw)
    changed["nat"][0]["disabled"] = "true"
    changed["nat"][0]["out-interface"] = "ether3"
    result = detect_faults(build_snapshot(changed), build_snapshot(raw))
    assert result["status"] == "blocked"
    assert result["faults"] == []
    assert "nat identity or unrelated setting changed" in result["blockers"]


def test_unhealthy_candidate_cannot_act_as_baseline():
    raw = healthy_raw()
    raw["dhcp_servers"][0]["disabled"] = "true"
    with pytest.raises(ValueError, match="healthy approved baseline"):
        detect_faults(build_snapshot(healthy_raw()), build_snapshot(raw))


def test_monitor_without_baseline_never_calls_router(tmp_path, monkeypatch, capsys):
    db_path = tmp_path / "netrevive.sqlite3"
    monkeypatch.setattr(monitor, "connect", lambda: connect(db_path))

    def unexpected_router_call():
        raise AssertionError("Router must not be called before baseline approval")

    monkeypatch.setattr(monitor, "load_settings", unexpected_router_call)
    assert monitor.main() == 2
    assert "no approved baseline" in capsys.readouterr().out


def test_router_error_is_reachability_problem_not_fault(tmp_path, monkeypatch, capsys):
    db_path = tmp_path / "netrevive.sqlite3"
    with connect(db_path) as db:
        initialize(db)
        snapshot_id = save_snapshot(db, build_snapshot(healthy_raw()))
        approve_baseline(db, snapshot_id, approval_note="mock test approval")
    monkeypatch.setattr(monitor, "connect", lambda: connect(db_path))
    monkeypatch.setattr(monitor, "load_settings", lambda: object())

    class UnreachableRouter:
        def __init__(self, settings):
            pass

        def snapshot(self):
            raise RouterError("test outage")

    monkeypatch.setattr(monitor, "RouterOSClient", UnreachableRouter)
    assert monitor.main() == 1
    output = capsys.readouterr()
    assert "Router reachability unavailable" in output.err
    assert "Fault:" not in output.out
    with connect(db_path) as db:
        assert db.execute("SELECT COUNT(*) FROM incidents").fetchone()[0] == 0
