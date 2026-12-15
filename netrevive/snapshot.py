"""Extract the small, nonsecret part of RouterOS used by NetRevive."""

from __future__ import annotations

from datetime import datetime, timezone


# These are the verified lab identities. They are guardrails, not a baseline approval.
LAN_NAME = "ether2"
LAN_MAC = "08:00:27:7F:E7:DF"
WAN_NAME = "ether1"
WAN_MAC = "08:00:27:AE:B8:98"
MANAGEMENT_NAME = "ether3"
MANAGEMENT_MAC = "08:00:27:F8:E5:55"
DHCP_NAME = "netrevive-dhcp"
DHCP_NETWORK = "10.77.20.0/24"
DHCP_GATEWAY = "10.77.20.1"
DNS_OFFER = "1.1.1.1"
NAT_COMMENT = "netrevive-managed-nat"


def _selected(records: object, **matches: str) -> list[dict]:
    """Return matching RouterOS records without retaining unrelated fields."""
    if not isinstance(records, list):
        return []
    return [
        record for record in records
        if isinstance(record, dict)
        and all(record.get(key) == value for key, value in matches.items())
    ]


def _fields(record: dict, *names: str) -> dict:
    return {name: record.get(name) for name in names}


def _one(records: list[dict], *names: str) -> dict | None:
    return _fields(records[0], *names) if len(records) == 1 else None


def _enabled(record: dict | None) -> bool:
    # RouterOS omits disabled=false for some firewall rules.
    return bool(record) and record.get("disabled", "false") == "false"


def build_snapshot(raw: dict) -> dict:
    """Create a reviewable candidate; raw REST records and credentials never enter it."""
    interfaces = raw.get("interfaces")
    dhcp_servers = raw.get("dhcp_servers")
    dhcp_networks = raw.get("dhcp_networks")
    nat_rules = raw.get("nat")
    addresses = raw.get("addresses")

    lan = _one(_selected(interfaces, name=LAN_NAME), ".id", "name", "mac-address", "disabled")
    wan = _one(_selected(interfaces, name=WAN_NAME), ".id", "name", "mac-address")
    management = _one(
        _selected(interfaces, name=MANAGEMENT_NAME), ".id", "name", "mac-address"
    )
    dhcp = _one(
        _selected(dhcp_servers, name=DHCP_NAME),
        ".id", "name", "interface", "address-pool", "disabled"
    )
    network = _one(
        _selected(dhcp_networks, address=DHCP_NETWORK),
        ".id", "address", "gateway", "dns-server"
    )
    nat = _one(
        _selected(nat_rules, comment=NAT_COMMENT),
        ".id", "comment", "chain", "src-address", "out-interface", "action", "disabled"
    )
    if nat is not None and nat["disabled"] is None:
        # RouterOS omits disabled=false from enabled firewall rule records.
        nat["disabled"] = "false"
    lan_address = _one(
        _selected(addresses, interface=LAN_NAME, address=f"{DHCP_GATEWAY}/24"),
        ".id", "address", "interface"
    )
    management_address = _one(
        _selected(addresses, interface=MANAGEMENT_NAME, address="192.168.56.10/24"),
        ".id", "address", "interface"
    )

    checks = {
        "wan_identity": bool(wan) and wan.get("mac-address") == WAN_MAC,
        "management_identity": bool(management) and management.get("mac-address") == MANAGEMENT_MAC,
        "management_address": management_address is not None,
        "lan_identity": bool(lan) and lan.get("mac-address") == LAN_MAC,
        "lan_enabled": _enabled(lan),
        "lan_address": lan_address is not None,
        "dhcp_identity": bool(dhcp) and dhcp.get("interface") == LAN_NAME
        and dhcp.get("address-pool") == "netrevive-pool",
        "dhcp_enabled": _enabled(dhcp),
        "dhcp_network": bool(network) and network.get("gateway") == DHCP_GATEWAY,
        "dns_offer": bool(network) and network.get("dns-server") == DNS_OFFER,
        "nat_identity": bool(nat) and nat.get("chain") == "srcnat"
        and nat.get("src-address") == DHCP_NETWORK
        and nat.get("out-interface") == WAN_NAME and nat.get("action") == "masquerade",
        "nat_enabled": _enabled(nat),
    }
    identity = raw.get("identity") if isinstance(raw.get("identity"), dict) else {}
    resource = raw.get("resource") if isinstance(raw.get("resource"), dict) else {}
    return {
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "router_identity": identity.get("name"),
        "router_version": resource.get("version"),
        "resources": {
            "wan": wan,
            "management": management,
            "management_address": management_address,
            "lan": lan,
            "lan_address": lan_address,
            "dhcp_server": dhcp,
            "dhcp_network": network,
            "nat": nat,
        },
        "checks": checks,
        "configuration_healthy": all(checks.values()),
    }


def compare_snapshots(current: dict, baseline: dict) -> list[dict]:
    """Return changes in the saved, nonsecret managed configuration fields."""
    changes = []
    for resource_name in ("lan", "dhcp_server", "dhcp_network", "nat"):
        actual = current["resources"].get(resource_name) or {}
        expected = baseline["resources"].get(resource_name) or {}
        for field in sorted(set(actual) | set(expected)):
            if actual.get(field) != expected.get(field):
                changes.append({"resource": resource_name, "field": field,
                                "expected": expected.get(field), "actual": actual.get(field)})
    return changes
