"""Classify supported configuration faults using an approved snapshot.

This module only compares sanitized data. It never sends a RouterOS write.
"""

from __future__ import annotations


FAULTS = (
    ("dhcp_disabled", "dhcp_server", "disabled"),
    ("client_dns_changed", "dhcp_network", "dns-server"),
    ("nat_disabled", "nat", "disabled"),
    ("client_lan_disabled", "lan", "disabled"),
)
GUARDRAILS = ("wan", "management", "management_address", "lan_address")


def detect_faults(current: dict, baseline: dict) -> dict:
    """Return observed faults and blockers; callers must supply an approved baseline.

    A changed resource identity or unrelated property blocks future repair. A
    disabled fault is recognized only when RouterOS explicitly reports ``true``.
    Router/API errors belong to the caller and must never be converted to faults.
    """
    if not baseline.get("configuration_healthy"):
        raise ValueError("Detection requires a healthy approved baseline")

    actual_resources = current.get("resources") or {}
    expected_resources = baseline.get("resources") or {}
    blockers: list[str] = []
    faults: list[dict] = []

    if current.get("router_identity") != baseline.get("router_identity"):
        blockers.append("router identity changed")
    if current.get("router_version") != baseline.get("router_version"):
        blockers.append("router version changed")
    for name in GUARDRAILS:
        if actual_resources.get(name) != expected_resources.get(name):
            blockers.append(f"{name} guardrail changed")

    for fault_type, resource_name, property_name in FAULTS:
        actual = actual_resources.get(resource_name)
        expected = expected_resources.get(resource_name)
        if not isinstance(expected, dict):
            raise ValueError(f"Approved baseline lacks {resource_name}")
        if not isinstance(actual, dict):
            blockers.append(f"{resource_name} is missing or ambiguous")
            continue

        other_fields = (set(actual) | set(expected)) - {property_name}
        if any(actual.get(field) != expected.get(field) for field in other_fields):
            blockers.append(f"{resource_name} identity or unrelated setting changed")
            continue

        expected_value = expected.get(property_name)
        actual_value = actual.get(property_name)
        if actual_value == expected_value:
            continue
        if property_name == "disabled" and (expected_value, actual_value) != ("false", "true"):
            blockers.append(f"{resource_name} has an unrecognized disabled state")
            continue
        if property_name == "dns-server" and not isinstance(actual_value, str):
            blockers.append("dhcp_network has an unrecognized DNS offer")
            continue
        faults.append({
            "type": fault_type,
            "resource": resource_name,
            "resource_id": expected[".id"],
            "property": property_name,
            "expected": expected_value,
            "actual": actual_value,
        })

    status = "blocked" if blockers else "fault" if faults else "healthy"
    return {"status": status, "faults": faults, "blockers": blockers}
