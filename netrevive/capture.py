"""Capture and display a sanitized live snapshot for baseline review."""

from __future__ import annotations

import sys

from netrevive.database import connect, get_baseline, initialize, save_snapshot
from netrevive.routeros import RouterError, RouterOSClient, load_settings
from netrevive.snapshot import build_snapshot, compare_snapshots


def main() -> int:
    try:
        snapshot = build_snapshot(RouterOSClient(load_settings()).snapshot())
    except RouterError as exc:
        print(f"Snapshot unavailable: {exc}", file=sys.stderr)
        return 1

    with connect() as connection:
        initialize(connection)
        snapshot_id = save_snapshot(connection, snapshot)
        baseline = get_baseline(connection)

    print(f"Snapshot #{snapshot_id} at {snapshot['captured_at']}")
    print(f"Router: {snapshot['router_identity']} ({snapshot['router_version']})")
    for name, record in snapshot["resources"].items():
        if record is not None:
            print(f"{name}: {record}")
    for name, passed in snapshot["checks"].items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")
    print(f"Configuration checks: {'all passed' if snapshot['configuration_healthy'] else 'failed'}")
    print(f"Approved baseline: #{baseline['snapshot']['id']}" if baseline else "Approved baseline: none")
    if baseline:
        changes = compare_snapshots(snapshot, baseline["snapshot"])
        for change in changes:
            print(f"Difference {change['resource']}.{change['field']}: "
                  f"expected={change['expected']!r}, actual={change['actual']!r}")
        if not changes:
            print("Managed configuration differences: none")
    print("Client connectivity: not measured by this snapshot")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
