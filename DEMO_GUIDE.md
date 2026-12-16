# NetRevive demo guide

## Start and observe

1. Start only `NetRevive-Router` and `NetRevive-Client` in VirtualBox. Check that router adapter 1 is NAT WAN, 2 is internal `NetRevive-LAN`, and 3 is host-only management; the Ubuntu VM has only the internal LAN adapter. Leave VMware and physical networking untouched.
2. In PowerShell at `D:\SNA LAB PROJECT`, run `& '.\.venv\Scripts\python.exe' -m netrevive.dashboard`. Open `http://127.0.0.1:5000/`. The dashboard refreshes its local status every five seconds while the monitor polls RouterOS every ten seconds.
3. In **Overview**, point out the three independent labels: router reachability, selected configuration health, and client connectivity. Client connectivity is `not measured` before a report, shows the imported result for two minutes, then becomes `stale`. Show the four managed settings, topology, current mode and emergency stop. Use **Configurations** for baseline #2 and snapshots, **Diagnostics** for CPU/memory, routes, lease count and Ubuntu results, and **Incidents** for recovery history. See [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md) for the controls.
4. Run `& '.\.venv\Scripts\python.exe' -m pytest -q` to show the focused test suite. These are constructed-response tests, not live fault demonstrations.

## Repeat the independent Ubuntu client check

Log in to the `NetRevive-Client` VM console as `netrevive` and leave it at the shell prompt. From Windows PowerShell in the project directory, run `& '.\scripts\run-client-probe.ps1'`. If script execution is disabled in that shell, run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File '.\scripts\run-client-probe.ps1'`; this affects only that process. The script types a compressed copy of the fixed read-only probe into the authenticated console, runs it without installing a guest file, and saves `lab-assets\client-diagnostic.png` (ignored by Git). Read the JSON fields in the screenshot and paste the JSON into **Diagnostics → Import a client report**, then select **Import report**. The form accepts only the fixed schema and a recent timestamp. Check the three status labels again; after two minutes, client status becomes stale. A report measured after a recent repair can be linked through **Diagnostics → Link a report to a repaired incident** by entering that incident ID and selecting **Verify incident client**. The report must be fresh, after the repair, and within ten minutes. Incident #5 passed this live check following a repeated managed NAT repair; incidents #1–#4 remain client-unmeasured.

## Controlled live fault tests — verified on 2026-12-15

The student specifically approved the separate recovery account and four one-at-a-time faults. `netrevive.live_demo` induced each fault through the isolated host-only REST link, detected it, invoked manual repair, and verified a fresh live read matched approved baseline #2. NAT, DHCP, DNS offer, and client LAN tests became incidents #1–#4, each resolved with one attempt and `config_verified=1`; client verification was not measured. Automatic mode stayed off. The console commands below are fallback/manual alternatives for a future demo. Keep only one fault active at a time and confirm management remains reachable.

| Fault | RouterOS console injection | Console rollback |
| --- | --- | --- |
| DHCP server disabled | `/ip dhcp-server set [find where name="netrevive-dhcp"] disabled=yes` | `/ip dhcp-server set [find where name="netrevive-dhcp"] disabled=no` |
| Client DNS offer changed | `/ip dhcp-server network set [find where address="10.77.20.0/24"] dns-server=8.8.8.8` | `/ip dhcp-server network set [find where address="10.77.20.0/24"] dns-server=1.1.1.1` |
| Managed NAT disabled | `/ip firewall nat set [find where comment="netrevive-managed-nat"] disabled=yes` | `/ip firewall nat set [find where comment="netrevive-managed-nat"] disabled=no` |
| Client LAN disabled | `/interface ethernet set [find where name="ether2"] disabled=yes` | `/interface ethernet set [find where name="ether2"] disabled=no` |

The repeatable local command is `& '.\.venv\Scripts\python.exe' -m netrevive.live_demo nat_disabled --confirm TEST-ISOLATED-CHR`; replace `nat_disabled` with `dhcp_disabled`, `client_dns_changed`, or `client_lan_disabled` for the other fixed cases. It refuses a router that does not match baseline #2, temporarily selects manual mode, tests one fault, attempts rollback in `finally`, and returns to the previous mode. Verify the dashboard incident afterward. The client LAN test may interrupt Ubuntu connectivity, but ether3 host-only management remained reachable at 2/2 pings before and after the actual test. DHCP leases, DNS caches, or NAT sessions may survive a fault; run new client-side traffic tests and label their results separately. After the four tests, independent client lease, route, gateway/internet ping, and DNS checks passed. Those later checks do not change the per-incident client-verification fields.

## Automatic recovery demonstration - verified on 2026-12-15

With separate student approval, `netrevive.auto_demo` tested the same four settings **one at a time** on the isolated CHR. It checked live baseline #2 before each change, temporarily enabled automatic mode, injected one approved fault, waited for the running dashboard monitor to detect and repair it, checked a new incident's `automatic:` action and router readback, restored `monitor_only`, and verified the full baseline. It never called the manual repair endpoint. Incidents #6 NAT, #7 DHCP, #8 DNS offer and #9 client LAN each resolved with one automatic attempt and configuration verification. Management ping passed before and after the LAN test. A fresh Ubuntu console probe after all four repairs reported `10.77.20.200`, gateway `10.77.20.1`, gateway/internet ping and DNS all passing; its imported result verified incident #9 specifically. Incidents #6–#8 remain client-unmeasured.

### Live viva sequence

1. Start the two VMs and open the dashboard. In Overview, show the available router, healthy configuration, and approved baseline #2. Explain that WinBox and NetRevive reach the router over the separate host-only adapter.
2. Sign in to the lab router in WinBox. In the dashboard, enable Automatic recovery with its exact confirmation phrase. In the WinBox Terminal, introduce the managed NAT fault using the single command in the table above.
3. Wait for the dashboard monitor and open **Incidents**. Expand the new NAT row and point out the automatic action and verified configuration readback. The repair duration measures the write and readback. The monitor's polling interval determines how long detection may take.
4. Verify Ubuntu independently using the gateway, internet and DNS commands in the operating guide. If you import a fresh report, link it to the new incident. Return the dashboard to Monitor only and confirm the configuration is healthy.

If the new incident does not show a verified recovery within 30 seconds, turn off Automatic recovery and use the NAT rollback command from the table. Refresh the dashboard to confirm configuration health.

The local test harness is a repeatable backup. Run `& '.\.venv\Scripts\python.exe' -m netrevive.auto_demo nat_disabled --confirm TEST-ISOLATED-CHR-AUTO` (or use one of the other three fault names). It requires the dashboard monitor to be running and starts only when the router exactly matches approved baseline #2 and controls are Monitor only, unpaused and unstopped. It restores the mode and checks for rollback even if the fault request times out.

On 2026-12-16 the supervised NAT demonstration produced incident #10 with both router and Ubuntu verification. The operator authorized the assistant to introduce the fault through the isolated REST connection when native WinBox control was unavailable. The actual WinBox Terminal step remains open.

The follow-up safety test verified a live router outage and separate automatic repairs for paired DNS/NAT faults. In Incidents, #11 and #12 show the two verified router readbacks. Pause and Emergency Stop held both faults at zero attempts until cleared. Ubuntu connectivity passed after both repairs. A missing readback during a write is covered by the constructed-response tests. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the measured results.

## Viva points

NetRevive is deterministic: each rule compares one named property against an approved baseline. The read-only account monitors; a different, source-restricted account is needed for repair. The app cannot change WAN or management records. Automatic recovery is off by default and requires explicit mode change; pause and emergency stop block repair. SQLite records observations, attempts, and verification, while the dashboard distinguishes unavailable data from healthy data. See [ARCHITECTURE.md](ARCHITECTURE.md) and [PROJECT_STATUS.md](PROJECT_STATUS.md) for actual results and remaining limits.
