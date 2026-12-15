"""Print a small live RouterOS summary without credentials or raw config dumps."""

from __future__ import annotations

import sys

from netrevive.routeros import RouterError, RouterOSClient, load_settings


def main() -> int:
    try:
        data = RouterOSClient(load_settings()).snapshot()
    except RouterError as exc:
        print(f"Router check failed: {exc}", file=sys.stderr)
        return 1

    identity = data["identity"]
    resource = data["resource"]
    print(f"Router: {identity.get('name', 'unknown')}")
    print(f"RouterOS: {resource.get('version', 'unknown')}; uptime: {resource.get('uptime', 'unknown')}")
    print(f"CPU load: {resource.get('cpu-load', 'unknown')}%; free memory: {resource.get('free-memory', 'unknown')} bytes")
    for name in ("interfaces", "addresses", "dhcp_servers", "dhcp_leases", "nat", "routes"):
        print(f"{name.replace('_', ' ').title()}: {len(data[name])} record(s)")
    print("Live read-only REST probe completed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
