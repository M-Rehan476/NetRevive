"""One live monitoring pass with separate reachability and configuration results."""

from __future__ import annotations

from netrevive.client_diagnostics import current_status
from netrevive.database import connect, get_baseline, initialize
from netrevive.detection import detect_faults
from netrevive.incidents import record_detection
from netrevive.routeros import RouterError, RouterOSClient, load_settings
from netrevive.snapshot import build_snapshot


def poll_once() -> dict:
    with connect() as db:
        initialize(db)
        baseline = get_baseline(db)
        client_connectivity = current_status(db)
    if baseline is None:
        return {"reachability": "not_checked", "configuration": "unavailable",
                "message": "No approved baseline", "client_connectivity": client_connectivity}
    try:
        raw = RouterOSClient(load_settings()).snapshot()
    except RouterError as exc:
        return {"reachability": "unavailable", "configuration": "unknown",
                "message": str(exc), "client_connectivity": client_connectivity}

    snapshot = build_snapshot(raw)
    result = detect_faults(snapshot, baseline["snapshot"])
    with connect() as db:
        changes = record_detection(db, result)
    resource = raw.get("resource") if isinstance(raw.get("resource"), dict) else {}
    leases = raw.get("dhcp_leases")
    routes = raw.get("routes")
    return {
        "reachability": "available", "configuration": result["status"],
        "message": None, "checked_at": snapshot["captured_at"],
        "router": {"identity": snapshot["router_identity"],
                   "version": snapshot["router_version"],
                   "uptime": resource.get("uptime"),
                   "cpu_load": resource.get("cpu-load"),
                   "free_memory": resource.get("free-memory"),
                   "total_memory": resource.get("total-memory")},
        "resources": snapshot["resources"],
        "checks": snapshot["checks"],
        "faults": result["faults"], "blockers": result["blockers"],
        "bound_leases": sum(1 for item in leases if item.get("status") == "bound")
                        if isinstance(leases, list) else None,
        "route_count": len(routes) if isinstance(routes, list) else None,
        "incident_changes": changes,
        "client_connectivity": client_connectivity,
    }
