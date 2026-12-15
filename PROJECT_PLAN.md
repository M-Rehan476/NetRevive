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

- [x] Implement four resource-specific comparisons and manual repair operations. All four produced real CHR incidents and verified configuration readbacks in one-at-a-time isolated tests.
- [ ] Add monitor-only default, opt-in auto mode, pause/resume, emergency stop, bounded retries, cooldown and incident deduplication.

Read-only comparisons, SQLite observation incidents, four fixed-property repair operations, control persistence, cooldown, attempt limits, and readback verification are implemented; 36 constructed-response tests pass. `netrevive.monitor` compares against approved baseline #2. Student specifically approved the separate source-restricted repair account and one-at-a-time live tests. NAT, DHCP, DNS offer, and client LAN faults each produced a real incident and verified repair; baseline configuration was restored after every test. Automatic mode remains off. Its opt-in, pause, emergency stop and retry boundaries have mocked coverage but need further live control testing before completing this phase.
The live dashboard control endpoint also successfully set manual mode, pause and emergency stop, then restored monitor-only, unpaused and emergency stop off. Repair blocking under those controls remains covered by constructed-response tests; automatic recovery was not enabled or live tested.

**Gate/tests:** mocked edge cases and real controlled configuration faults; WAN/management untouched.

## Phase 7 — verification and incidents

- [ ] Read back corrected properties, run separate client diagnostics, record duration/results/errors.
- [ ] Handle stale leases, DNS caches, existing NAT sessions, simultaneous faults, router outage.

**Gate/tests:** real success and failure incident records accurately represent outcomes.

Independent console diagnostics after all four repairs passed: the client lease and default route were present, gateway and external IP pings each received 3/3 replies, and `example.com` resolved. These checks are separate from the incident records because they were not run immediately after each repair. Integrating repeatable client verification and failure cases remains open.
The fixed client probe now produces a timestamped report from the Ubuntu console. The localhost dashboard imports the operator-provided report, stores its fixed fields, and expires the current health label after two minutes. A real report passed gateway, external IP and DNS checks; the dashboard showed healthy client status, then showed stale when the first report aged out. Associating a fresh report with a specific new repair incident remains open.
An explicit incident verification action now requires a fresh client report measured after the repair and within ten minutes. A fifth controlled NAT incident was repaired and read back on CHR, then the fresh Ubuntu report passed all client checks; incident #5 records both configuration and client verification. Historical incidents #1–#4 remain client-unmeasured. Failure-path validation is still needed.

## Phase 8 — dashboard

- [ ] Build restrained localhost Flask UI with real status, incidents, topology, snapshots, diagnostics and automation controls.
- [ ] Protect state-changing endpoints appropriately.

Flask dashboard is running on `127.0.0.1:5000`. Live router status, topology, resource metrics, managed settings, incident history, snapshots, controls, and manually imported Ubuntu client diagnostics render. CSRF-protected POST endpoints, localhost Host restriction, fixed fault allowlist, and strict diagnostic schema are tested. Client report import was live verified; the form is operator driven and has no continuous guest agent. Further failure-path and visual validation remain before marking this phase complete.

**Gate/tests:** displayed values trace to live reads or database; unavailable data shown as unavailable.

## Phase 9 — validation

- [x] Run Pytest and documented live failure demonstrations for all four faults. Four original incidents resolved with configuration verification; a fifth NAT demonstration also has fresh post-repair client verification.
- [ ] Test disconnections, multiple faults, retries, control modes and security boundaries.

**Gate/tests:** repeatable results and known limitations recorded.

## Phase 10 — final academic package

- [ ] Align README/setup/architecture with actual implementation; produce demo, diagrams and viva explanations.

**Gate:** reproducible from another computer and explainable by group members.

## Phase 11 — optional physical demo

- [ ] Only after core works, plan isolated Ethernet second-laptop client and optional remote collaboration.

## Pending decisions

Continuous client verification mechanism (current operator import is manual); HTTPS certificate approach; criteria for enabling automatic mode after further live safety tests. Student specifically approved the scoped recovery account and four reversible live fault demonstrations after the earlier broad request was rejected.


## Phase 8 visual update - 2026-12-15

The student's logo now anchors a redesigned light dashboard. Grouped navigation, separate health cards, topology, managed services, evidence tables, and responsive layouts were checked in live 1440px and 500px Chrome renders. All 41 existing tests passed; the router stayed healthy and automation stayed monitor_only. The visual work is complete; the Phase 8 checkbox remains open until failure-path validation at its gate.

## Simplification review gate - 2026-12-15

SIMPLIFICATION_REVIEW.md proposes reducing dashboard presentation while preserving the four fault rules, baseline, automatic recovery, independent Ubuntu evidence, incident history, and safety/security internals. This is a proposal, not an implementation. Phase 8 visual scope may change after student approval. The Phase 6/9 live automatic-recovery safety gate remains open; manual real-router repairs and constructed-response tests do not close it.

## Approved four-section dashboard - 2026-12-15

The student approved the UI-focused simplification. Overview, Incidents, Configurations and Diagnostics are implemented on one page. The four fault rules, baseline and snapshots, manual and automatic controls, router metrics, topology, incident verification/history and Ubuntu report workflow remain available. Detailed IDs, manual controls, raw client import and technical addresses are disclosed on request. The beginner [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md) is complete. The existing 41 tests pass, and live page/API readback plus desktop/500px headless Chrome visual checks pass. The Phase 8 gate remains open for interactive control walkthrough and failure-state validation. Phase 6/9 remain open for live automatic fault tests with separate student approval and safe rollback.
