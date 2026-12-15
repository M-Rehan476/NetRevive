# NetRevive demo guide

## Start and observe

1. Start only `NetRevive-Router` and `NetRevive-Client` in VirtualBox. Check that router adapter 1 is NAT WAN, 2 is internal `NetRevive-LAN`, and 3 is host-only management; the Ubuntu VM has only the internal LAN adapter. Leave VMware and physical networking untouched.
2. In PowerShell at `D:\SNA LAB PROJECT`, run `& '.\.venv\Scripts\python.exe' -m netrevive.dashboard`. Open `http://127.0.0.1:5000/`. The dashboard refreshes its local status every five seconds while the monitor polls RouterOS every ten seconds.
3. Point out the three independent labels: router reachability, selected configuration health, and client connectivity. The last is `not measured` until a separate Ubuntu test is performed. Show baseline #2, current CPU/memory, service states, routes, lease count, incidents, and monitor-only mode.
4. Run `& '.\.venv\Scripts\python.exe' -m pytest -q` to show the focused test suite. These are constructed-response tests, not live fault demonstrations.

## Controlled live fault tests — verified on 2026-12-15

The student specifically approved the separate recovery account and four one-at-a-time faults. `netrevive.live_demo` induced each fault through the isolated host-only REST link, detected it, invoked manual repair, and verified a fresh live read matched approved baseline #2. NAT, DHCP, DNS offer, and client LAN tests became incidents #1–#4, each resolved with one attempt and `config_verified=1`; client verification was not measured. Automatic mode stayed off. The console commands below are fallback/manual alternatives for a future demo. Keep only one fault active at a time and confirm management remains reachable.

| Fault | RouterOS console injection | Console rollback |
| --- | --- | --- |
| DHCP server disabled | `/ip dhcp-server set [find where name="netrevive-dhcp"] disabled=yes` | `/ip dhcp-server set [find where name="netrevive-dhcp"] disabled=no` |
| Client DNS offer changed | `/ip dhcp-server network set [find where address="10.77.20.0/24"] dns-server=8.8.8.8` | `/ip dhcp-server network set [find where address="10.77.20.0/24"] dns-server=1.1.1.1` |
| Managed NAT disabled | `/ip firewall nat set [find where comment="netrevive-managed-nat"] disabled=yes` | `/ip firewall nat set [find where comment="netrevive-managed-nat"] disabled=no` |
| Client LAN disabled | `/interface ethernet set [find where name="ether2"] disabled=yes` | `/interface ethernet set [find where name="ether2"] disabled=no` |

The repeatable local command is `& '.\.venv\Scripts\python.exe' -m netrevive.live_demo nat_disabled --confirm TEST-ISOLATED-CHR`; replace `nat_disabled` with `dhcp_disabled`, `client_dns_changed`, or `client_lan_disabled` for the other fixed cases. It refuses a router that does not match baseline #2, temporarily selects manual mode, tests one fault, attempts rollback in `finally`, and returns to the previous mode. Verify the dashboard incident afterward. The client LAN test may interrupt Ubuntu connectivity, but ether3 host-only management remained reachable at 2/2 pings before and after the actual test. DHCP leases, DNS caches, or NAT sessions may survive a fault; run new client-side traffic tests and label their results separately. After the four tests, independent client lease, route, gateway/internet ping, and DNS checks passed. Those later checks do not change the per-incident client-verification fields.

## Viva points

NetRevive is deterministic: each rule compares one named property against an approved baseline. The read-only account monitors; a different, source-restricted account is needed for repair. The app cannot change WAN or management records. Automatic recovery is off by default and requires explicit mode change; pause and emergency stop block repair. SQLite records observations, attempts, and verification, while the dashboard distinguishes unavailable data from healthy data. See [ARCHITECTURE.md](ARCHITECTURE.md) and [PROJECT_STATUS.md](PROJECT_STATUS.md) for actual results and remaining limits.
