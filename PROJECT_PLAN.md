# NetRevive implementation roadmap

Checkboxes represent verified completion, not intent. Each phase depends on the preceding lab and evidence unless stated otherwise.

## Phase 1 — initialization and inventory

- [x] Inspect workspace without deleting existing content.
- [x] Record project requirements, workflow, security constraints, decisions, roadmap, status, and handover.
- [x] Perform safe host inventory and proposed IP route check; record limits and unknowns.
- [x] Provide prioritized setup guidance and exact next action.
- [x] Reassess storage with official CHR, Ubuntu and VirtualBox sizes; distinguish dynamic disk capacity from physical use.
- [x] Choose split storage: verified Ubuntu Server ISO on C: and dynamic VM disks on D:; continue measuring free space during and after installation.
- [ ] Confirm whether any existing relevant VM or WinBox copy can be reused.

**Completion gate:** documentation exists and setup blockers are explicit. Environment readiness is a separate Phase 2 gate.

## Phase 2 — isolated VirtualBox lab

- [x] With student approval, install/verify VirtualBox and host-only driver.
- [x] Verify host-only subnet and VM allocations; Ubuntu installer boot stalled with 2 vCPUs under the active Windows hypervisor and reached the installer with 1 vCPU.
- [x] Disable VirtualBox's default DHCP server on the management host-only network before attaching the router.
- [x] Create and boot the CHR router VM with approved adapter roles; verify RouterOS version at console.
- [x] Verify CHR receives a WAN NAT address and can reach an external IP; management remains independently reachable.
- [x] Verify RouterOS interface names against VirtualBox adapter MACs.
- [x] Assign management IP on verified ether3 and verify Windows ping/ARP across host-only link.
- [x] Establish WinBox access and restrict WinBox IP service to host-only management subnet.
- [x] Install Ubuntu Server 24.04.5 on the client VM, eject ISO, verify first boot and local login. Use 1 vCPU because 2 vCPUs stalled during installer boot.
- [x] Verify NAT WAN, named internal LAN, host-only management, and router adapter mappings using VirtualBox and RouterOS observations. Client lease and end-to-end traffic are Phase 3 checks.

**Gate/tests:** both VMs boot; isolated links and host-only access are demonstrated; no lab DHCP reaches physical LAN.

## Phase 3 — router networking

- [x] Configure and document interface identities, LAN IP, DHCP, DHCP supplied DNS, one managed NAT rule, WAN/default routes, and WinBox source restriction. REST account/service still belongs to Phase 4.
- [x] Verify Ubuntu lease, gateway ping, outbound IP ping, DNS resolution, and independent host management ping.

**Gate/tests:** real client traffic and independent management verified. Approve exact managed resource IDs and DNS baseline before auto recovery.

## Phase 4 — REST communication

- [x] Create small Python project, virtual environment, safe `.env.example`, ignored secrets, timeout/auth/error handling.
- [x] Read identity, version, and managed resources through RouterOS REST over restricted host-only management using a dedicated read-only account.

**Gate/tests:** live read-only API result confirmed; credentials absent from source/docs and ignored by Git. Transport is HTTP only on isolated host-only management; certificate-validated HTTPS is a future security improvement.

## Phase 5 — SQLite and baseline

- [x] Create parameterized SQLite schema for incidents, snapshots, approved baseline, settings, and verification. Default mode is monitor only.
- [x] Promote a live healthy snapshot only after explicit student review and approval. Candidate #1 was reviewed and explicitly approved; fresh matching live snapshot #2 is the approved baseline. Automatic recovery remains off.

**Gate/tests:** 21 focused/mock tests passed. Fresh live snapshot #2 matched the reviewed candidate and passed 12/12 configuration checks; independent Windows management ping passed 4/4. Database readback confirmed the approved pointer to #2 and monitor-only mode. The live monitor then reported reachable, configuration healthy and zero incidents. Client connectivity is a separate earlier test, not part of this capture or monitor pass.

## Phase 6 — detection and controlled recovery

- [ ] Implement four resource-specific comparisons and manual repair operations.
- [ ] Add monitor-only default, opt-in auto mode, pause/resume, emergency stop, bounded retries, cooldown and incident deduplication.

Read-only comparisons for the four supported faults and SQLite observation incidents are implemented; mocked tests pass. `netrevive.monitor` now compares against approved baseline #2. Repeated faults are deduplicated; incomplete or blocked reads do not resolve incidents. Manual repairs and safety controls remain open.

**Gate/tests:** mocked edge cases and real controlled configuration faults; WAN/management untouched.

## Phase 7 — verification and incidents

- [ ] Read back corrected properties, run separate client diagnostics, record duration/results/errors.
- [ ] Handle stale leases, DNS caches, existing NAT sessions, simultaneous faults, router outage.

**Gate/tests:** real success and failure incident records accurately represent outcomes.

## Phase 8 — dashboard

- [ ] Build restrained localhost Flask UI with real status, incidents, topology, snapshots, diagnostics and automation controls.
- [ ] Protect state-changing endpoints appropriately.

**Gate/tests:** displayed values trace to live reads or database; unavailable data shown as unavailable.

## Phase 9 — validation

- [ ] Run Pytest and documented live failure demonstrations for all four faults.
- [ ] Test disconnections, multiple faults, retries, control modes and security boundaries.

**Gate/tests:** repeatable results and known limitations recorded.

## Phase 10 — final academic package

- [ ] Align README/setup/architecture with actual implementation; produce demo, diagrams and viva explanations.

**Gate:** reproducible from another computer and explainable by group members.

## Phase 11 — optional physical demo

- [ ] Only after core works, plan isolated Ethernet second-laptop client and optional remote collaboration.

## Pending decisions

Independent client verification mechanism for recovery; HTTPS certificate approach; dashboard authorization design. Any new write-scoped RouterOS account or live fault injection requires a separate reviewed step.
