# NetRevive dashboard operating guide

This guide is for a student operating the local VirtualBox lab. NetRevive watches four approved MikroTik settings, records faults, and can repair only those settings when recovery is enabled. The page is local to this Windows computer: `http://127.0.0.1:5000/`.

## Start the lab

1. Start `NetRevive-Router` and `NetRevive-Client` in VirtualBox. The router has NAT WAN, an internal client LAN, and a separate host-only management adapter. Leave the Ubuntu client logged in at its shell prompt if you plan to run a client test.
2. Open PowerShell in `D:\SNA LAB PROJECT` and run `& '.\.venv\Scripts\python.exe' -m netrevive.dashboard`. If the dashboard is already running, use the existing window or background process.
3. Open `http://127.0.0.1:5000/`. The page reads the local API every five seconds; the monitor polls RouterOS every ten seconds. **Refresh** requests an immediate router read.

## Read the four sections

| Section | What to look for | When to use it |
| --- | --- | --- |
| **Overview** | Router connection, configuration health, Ubuntu client result, four managed settings, network map, active faults, latest recovery, recovery mode and emergency stop. | Start every demo here. Check the three health results separately. |
| **Incidents** | When a fault was found, what was repaired, verification result and recovery time. Open **View details** for the incident ID, RouterOS record and error, if any. | Show the evidence after a repair. |
| **Configurations** | Approved baseline number, current comparison and snapshot history. Expand **Manual recovery and advanced controls** to choose monitor-only/manual mode, pause recovery or run an available manual repair. | Explain the known-good reference and fallback actions. |
| **Diagnostics** | Latest imported Ubuntu result and live router identity, version, uptime, CPU, memory, leases and route count. Expand the lower tools to import a fresh client report, link it to an incident, or inspect technical addresses. | Confirm real client traffic and inspect router data. |

The **Router connection** label says whether NetRevive can reach CHR over the independent management link. **Configuration** says whether the four approved settings match the baseline. **Ubuntu client** comes from a separate client-side report; it is **stale** after two minutes. A healthy router configuration does not prove Ubuntu connectivity.

## Recovery controls

NetRevive starts in **Monitor only**: it detects and records faults without writing to the router. **Manual recovery** lets you select a detected fault under Configurations and confirm its narrow repair. **Automatic recovery** is an opt-in control on Overview. Its exact confirmation phrase is required; enable it only for an authorized, controlled lab demonstration after the live automatic-mode checks are complete. The four approved settings are DHCP server state, client DNS offer, managed NAT rule state and client LAN interface state. WAN and management interfaces are outside the repair scope.

**Pause recovery** blocks repair while monitoring continues. **Emergency stop** on Overview also blocks repair immediately and remains visible. If the stop is on, **Resume repairs** clears it. **Turn off automatic recovery** returns to Monitor only. The recovery mode, pause and emergency state persist in the local database, so check them at the start and end of every demo.

## Check Ubuntu connectivity

At the logged-in Ubuntu client shell, run:

```bash
ping -c 3 10.77.20.1
ping -c 3 1.1.1.1
getent ahostsv4 example.com
```

These commands check the LAN gateway, outbound IP reachability and DNS resolution. They are independent evidence shown at the console. To put a result on the dashboard, run `& '.\scripts\run-client-probe.ps1'` in Windows PowerShell from the project folder while Ubuntu is at the shell prompt. Read the JSON in the ignored `lab-assets\client-diagnostic.png` screenshot, then expand **Import a client report** under Diagnostics and paste it. The fixed probe checks the Ubuntu address, route, gateway ping, external IP ping and DNS. The dashboard rejects old or malformed reports. A fresh report measured after a repair can be attached once to that repaired incident through **Link a report to a repaired incident**; the dashboard requires it within ten minutes of the repair. This import is an operator step, not continuous guest telemetry.

## Viva demonstration

1. Show the healthy Overview and point out approved baseline #2 and the independent health results.
2. With the operator's approval for that demonstration, enable Automatic recovery with the explicit phrase. In WinBox, change **one** approved client-side setting using the exact command and rollback in [DEMO_GUIDE.md](DEMO_GUIDE.md). All four settings passed separate live automatic tests on 2026-12-15.
3. Watch Overview show detection and repair, then show the new row under Incidents. Do not call a recovery verified until the incident shows the router readback result.
4. Run the Ubuntu commands above. If you need the dashboard to record client verification against that incident, run and import a fresh probe report after the repair and link it to that incident.
5. Restore **Monitor only**, confirm no active faults, check that management remains reachable, and leave emergency stop off unless a problem requires it.

The first four real-router demonstrations used **manual** recovery. Four later controlled demonstrations used the dashboard monitor's **automatic** recovery, with one new incident and verified router readback for each. The Ubuntu report attached to automatic incident #9 passed after the client LAN repair. Incidents #6–#8 have no incident-specific Ubuntu result. Leave Monitor only selected when the demo ends.

## If a result looks wrong

- **Router unavailable:** check that `NetRevive-Router` is running and host-only management `192.168.56.10` is reachable. NetRevive does not infer a configuration fault from a failed router read.
- **Configuration blocked:** inspect the reason on Overview. An unexpected router identity, resource or unrelated setting must be reviewed before repair.
- **Ubuntu stale/not measured:** rerun the client probe; an old report does not show current connectivity. A DHCP lease alone is not enough.
- **Repair blocked:** check the current mode, Pause recovery and Emergency stop. Open the incident details for a recorded error. Do not replace the approved baseline just to clear an alert.
