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

## Safety model

`monitor_only` is the database default. Manual recovery requires selecting `manual` mode; automatic recovery requires an exact confirmation phrase and a separate recovery account. Pause and emergency stop block both repair sources. Each incident allows at most three attempts, with a 60-second cooldown. Configuration verification and client connectivity are separate fields. The recovery account is source-restricted to `192.168.56.1/32`; RouterOS group write permission is broad, so the application restricts exact paths, record IDs and properties. HTTP REST remains confined to the isolated host-only subnet pending certificate-validated HTTPS for any broader use.

## Current evidence and limits

CHR 7.24.8, Ubuntu Server 24.04.5, DHCP lease, gateway/internet ping, DNS resolution, and independent Windows management ping were verified. Approved snapshot #2 passed 12/12 configuration checks. The four-section Flask page returned HTTP 200 and rendered live status in headless Chrome. All four named faults were separately induced on the real CHR in manual and automatic modes, detected, repaired and verified by a fresh router read. Incidents #6–#9 are resolved automatic repairs with one attempt and `config_verified=1`; #9 also has a fresh post-repair Ubuntu probe and `client_verified=1`. Earlier manual incident #5 also has both verification fields. Other incidents remain client-unmeasured. Final live router configuration is healthy and the running mode is monitor only. The live automatic tests used isolated REST injection; the WinBox operator path and broader failure/control boundaries remain to be rehearsed. Existing client leases, DNS caches, and NAT sessions can hide an end-to-end symptom after a configuration change; the dashboard does not infer client health from them.

A repeat automatic NAT demonstration on 2026-12-16 also verified both layers. Incident #10 records one automatic attempt, a verified router readback and a fresh Ubuntu report taken after repair.
