# NetRevive project context

## Student and purpose

Fifth semester BSIT group project for System and Network Administration at Air University, Islamabad. The teacher is technically knowledgeable. The project should be distinctive and professionally presented while remaining genuinely functional and explainable in a viva. AI helps development; the running application is rule based, not AI.

**Goal:** a Windows-hosted application continuously reads a real MikroTik CHR virtual router, detects four defined configuration faults against an approved known-good baseline, performs controlled repairs when authorized, verifies the result, and records incidents. It must never present fabricated router data.

## Approved stack

Oracle VirtualBox; MikroTik CHR with RouterOS v7; WinBox; Ubuntu Server virtual client; Python; Flask; Requests; sqlite3; python-dotenv; HTML, CSS, vanilla JavaScript; RouterOS REST API; Pytest; Git where available. Local operation with SQLite, no cloud dependency. No React, Node.js, Docker, Kubernetes, ML, paid APIs, or unnecessary frameworks.

## Single-laptop lab (configured and verified)

- Windows host: VS Code, NetRevive, Flask bound to localhost, SQLite, VirtualBox, WinBox.
- `NetRevive-Router` CHR: adapter 1 NAT for WAN, adapter 2 internal network `NetRevive-LAN`, adapter 3 host-only management.
- `NetRevive-Client` Ubuntu Server: attached only to `NetRevive-LAN`, receives DHCP from CHR and provides independent client tests.
- Verified management subnet `192.168.56.0/24`: host `192.168.56.1`, router `192.168.56.10`. Verified LAN `10.77.20.0/24`: router `10.77.20.1`, DHCP pool `10.77.20.100-200`, Ubuntu lease `.200` at last test. Adapter modes and MAC-to-interface mapping were verified before configuration.
- Management must remain reachable when the client LAN is disabled. Never attach the lab's DHCP broadcast domain to the physical or university shared network.

## Required application behavior

**Live monitoring:** router connection, identity, version, uptime, CPU, memory, interfaces, DHCP, DNS, managed NAT, relevant routes.

**Four supported faults:** disabled designated DHCP server; incorrect DNS settings; disabled designated managed NAT rule; disabled designated client LAN interface. Compare actual state with an explicitly approved baseline. An unreachable router is a separate connectivity problem.

**Recovery sequence:** read actual state; compare and confirm fault; create or update a deduplicated incident; save relevant pre-repair state; run the narrow approved correction; read back; verify configuration and, where possible, independent client connectivity; record timestamps, duration, action, result, error; continue monitoring with bounded retry and cooldown. Multiple concurrent faults need separate handling.

**Configuration:** known-good snapshots and history in SQLite, differences against approved baseline, supported property restore, explicit approval before baseline replacement. Never promote unhealthy state automatically.

**Controls:** monitor-only, manual recovery, automatic recovery (off by default), pause/resume, emergency stop. Define safe persistence and behavior for each before implementation.

**Incidents:** ID, fault type, resource, detection/recovery times, previous and expected configuration, action, duration, config verification, client verification, status, errors. Parameterized SQL; no credentials in records.

**Dashboard:** operational status and health, active faults, incidents and recovery averages, CPU/memory, managed services, topology, snapshots, diagnostics and controls. Every metric must come from router/API, verified client checks, or local database. Display config health separately from end-to-end connectivity.

## Security, reliability, and testing

Local `.env` credentials, excluded from Git; safe `.env.example`. Management REST restricted to host-only link, ideally HTTPS with certificate validation. Never expose admin endpoints publicly, accept arbitrary commands, automatically modify WAN/management, or weaken host/router security to work around setup. Handle timeouts and auth failures, duplicate incidents, recovery loops, cached DNS, DHCP leases, existing NAT connections, disconnections, and failed repairs. Distinguish mocked unit tests from live integration tests.

## Optional later demo

A second physical laptop may join an isolated Ethernet client LAN for the university demonstration. It is not needed for core development. Tailscale may assist remote collaboration but is not a core dependency; routed VPN is not equivalent to a physical broadcast LAN for DHCP tests. Keep this separate from the core plan.

## Current scope

Phase 1 inventory and documentation, Phase 2 isolated VM setup, Phase 3 client LAN networking, Phase 4 read-only RouterOS REST probe, and Phase 5 explicitly approved SQLite baseline are completed to the evidence in PROJECT_STATUS.md. Baseline snapshot #2 contains the four reviewed settings. Phase 6 has four separately verified live manual repairs and four later one-at-a-time live automatic repairs. Phase 8 has a four-section localhost dashboard showing real router data. The student specifically approved the source-restricted recovery account and controlled fault tests. A fixed Ubuntu client probe supplies operator-imported, time-limited dashboard diagnostics; automatic client collection, simultaneous-fault live tests and broader failure/control tests remain open. Automatic incident #9 has a fresh post-repair Ubuntu verification; #6–#8 do not. The student reaffirmed VirtualBox over installed VMware and directed us to leave VMware and its VMs unchanged. Keep automatic recovery off outside an authorized demo; do not build a dashboard with simulated information. See PROJECT_PLAN.md and PROJECT_STATUS.md for progress.
