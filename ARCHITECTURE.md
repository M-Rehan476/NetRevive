# NetRevive architecture

NetRevive runs on the Windows host and reads a real MikroTik CHR through RouterOS REST on the isolated VirtualBox host-only link. Ubuntu Server is the client on the separate internal LAN. The application is rule based; it does not use AI or simulated operational values.

```mermaid
flowchart LR
    UI[Local Flask dashboard<br/>127.0.0.1:5000] --> Service[10-second monitor loop]
    Service --> Read[Read-only RouterOS REST account]
    Read --> CHR[CHR 7.24.8<br/>ether1 WAN / ether2 LAN / ether3 management]
    Service --> Rules[Four fixed configuration rules]
    Rules --> DB[(Local SQLite<br/>approved baseline / incidents / controls)]
    Rules -->|Approved fault in Automatic mode| Recovery
    UI --> Controls[CSRF-protected controls]
    Controls --> Recovery[Guarded recovery function]
    Recovery --> Read
    Recovery --> Write[Separate source-restricted<br/>recovery REST account]
    Write --> CHR
    CHR --> Ubuntu[Ubuntu Server client<br/>internal LAN only]
    Ubuntu -->|Operator imports client test| UI
```

## Data and control flow

1. A monitor pass reads fixed REST menus. A connection or authentication failure becomes `reachability=unavailable` and `configuration=unknown`; it never becomes a guessed router fault.
2. The sanitized selected configuration is compared with explicitly approved SQLite snapshot #2. Four repairable differences are supported: designated DHCP disabled, DHCP DNS offer changed, designated NAT disabled, and client LAN ether2 disabled. WAN and management identities, missing records, and unrelated changes block repair.
3. A complete pass opens, refreshes, or resolves one observation incident per fault and resource ID. A blocked or failed pass leaves existing incidents open.
4. Manual or opt-in automatic recovery rechecks the live router, controls, incident cooldown and attempt count. The writer may PATCH only one approved property on one approved record ID. A separate read checks the result and records configuration verification. A separate Ubuntu console probe can provide an operator-imported client report. It can verify one named incident only when measured after that repair, within ten minutes; historical incidents are never verified retroactively.
5. The dashboard reads live monitor results and SQLite history. It never sends arbitrary RouterOS paths or commands from the browser. State changes use POST requests with a session request token; the server binds to localhost and rejects nonlocal Host headers.

The automatic monitor attempts at most one write per poll. If an individual incident is cooling down, has exhausted its attempt limit, or was already resolved, the monitor checks the next detected fault. Router-wide safety checks and recovery controls still block all writes.

## Safety model

`monitor_only` is the database default. Manual recovery requires selecting `manual` mode; automatic recovery requires an exact confirmation phrase and a separate recovery account. Pause and emergency stop block both repair sources. Each incident allows at most three attempts, with a 60-second cooldown. Configuration verification and client connectivity are separate fields. The recovery account is source-restricted to `192.168.56.1/32`; RouterOS group write permission is broad, so the application restricts exact paths, record IDs and properties. HTTP REST remains confined to the isolated host-only subnet pending certificate-validated HTTPS for any broader use.

## Current evidence and limits

CHR 7.24.8, Ubuntu Server 24.04.5, DHCP lease, gateway and internet pings, DNS resolution, and independent Windows management access were verified. Approved snapshot #2 passed 12/12 configuration checks. The four-section Flask page returned HTTP 200 and rendered live status in headless Chrome. All four named faults were induced separately on CHR in manual and automatic modes and repaired with verified configuration readback. Incidents #5 and #9 also have a fresh linked Ubuntu result. Existing client leases, DNS caches, and NAT sessions can hide a fault's effect on connectivity, so the dashboard relies on independent client measurements for client health.

A repeat automatic NAT demonstration on 2026-12-16 also verified both layers. Incident #10 records one automatic attempt, a verified router readback and a fresh Ubuntu report taken after repair.

The live outage test reported unavailable reachability and unknown configuration while the router VM was paused. Incidents #11 and #12 record separate automatic DNS and NAT restorations after both faults were enabled together. Emergency Stop and Pause prevented both repairs until cleared. Ubuntu connectivity passed after recovery. The final router state matches baseline #2 in Monitor only. The tests used the lab REST connection for fault injection. The WinBox operator path remains to be rehearsed.
