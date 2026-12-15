"""One read-only live detection pass against the locally approved baseline."""

from __future__ import annotations

import sys

from netrevive.client_diagnostics import current_status
from netrevive.database import connect, get_baseline, initialize
from netrevive.detection import detect_faults
from netrevive.incidents import record_detection
from netrevive.routeros import RouterError, RouterOSClient, load_settings
from netrevive.snapshot import build_snapshot


def main() -> int:
    with connect() as db:
        initialize(db)
        baseline = get_baseline(db)
        client_connectivity = current_status(db)
    if baseline is None:
        print("Detection unavailable: no approved baseline")
        return 2

    try:
        current = build_snapshot(RouterOSClient(load_settings()).snapshot())
    except RouterError as exc:
        print(f"Router reachability unavailable: {exc}", file=sys.stderr)
        return 1

    result = detect_faults(current, baseline["snapshot"])
    with connect() as db:
        incident_changes = record_detection(db, result)
    print(f"Router reachability: available ({current['router_identity']})")
    print(f"Configuration status: {result['status']}")
    for blocker in result["blockers"]:
        print(f"Blocker: {blocker}")
    for fault in result["faults"]:
        print(f"Fault: {fault['type']} on {fault['resource']} {fault['resource_id']}; "
              f"{fault['property']}={fault['actual']!r}, expected={fault['expected']!r}")
    print(f"Incidents: {len(incident_changes['opened'])} opened, "
          f"{len(incident_changes['still_open'])} still open, "
          f"{len(incident_changes['resolved'])} resolved")
    print(f"Client connectivity: {client_connectivity}")
    print("Recovery: not attempted")
    return 0 if result["status"] == "healthy" else 3


if __name__ == "__main__":
    raise SystemExit(main())
