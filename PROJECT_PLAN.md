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
- [x] Add monitor-only default, opt-in auto mode, pause/resume, emergency stop, bounded retries, cooldown and incident deduplication. All four faults passed one-at-a-time live automatic repair; broader failure/control boundaries remain in Phase 9.

Read-only comparisons, SQLite observation incidents, four fixed-property repair operations, control persistence, cooldown, attempt limits, and readback verification are implemented; the current suite has 41 tests. `netrevive.monitor` compares against approved baseline #2. Student specifically approved the separate source-restricted repair account and one-at-a-time live tests. NAT, DHCP, DNS offer, and client LAN faults each produced a real incident and verified repair in manual mode; later each also passed automatic recovery through the running monitor. Baseline configuration was restored after every test and the running mode is Monitor only. Pause, emergency stop and retry boundaries have constructed-response coverage but need further live failure/control testing in Phase 9.
The live dashboard control endpoint previously set manual mode, pause and emergency stop, then restored monitor-only, unpaused and emergency stop off. Repair blocking under those controls remains covered by constructed-response tests.

**Gate/tests:** mocked edge cases and real controlled configuration faults; WAN/management untouched.

## Phase 7 — verification and incidents

- [x] Read back corrected properties, run separate client diagnostics, record duration/results/errors. Live incidents #5 and #9 have separate post-repair Ubuntu verification.
- [x] Keep configuration evidence separate from actual Ubuntu traffic when leases, DNS caches or NAT sessions persist. Validate simultaneous faults and router outage. The live paired-fault and outage checks are in PROJECT_STATUS.md.

**Gate/tests:** real success and failure incident records accurately represent outcomes.

Independent console diagnostics after all four repairs passed: the client lease and default route were present, gateway and external IP pings each received 3/3 replies, and `example.com` resolved. These checks are separate from the incident records because they were not run immediately after each repair. Integrating repeatable client verification and failure cases remains open.
The fixed client probe produces a timestamped report from the Ubuntu console. The localhost dashboard imports the operator-provided report, stores its fixed fields, and expires the current health label after two minutes. A real report passed gateway, external IP and DNS checks; the dashboard showed healthy client status, then showed stale when the first report aged out. Fresh reports were later linked to repaired incidents #5 and #9.
An explicit incident verification action now requires a fresh client report measured after the repair and within ten minutes. A fifth controlled NAT incident was repaired and read back on CHR, then the fresh Ubuntu report passed all client checks; incident #5 records both configuration and client verification. Historical incidents #1–#4 remain client-unmeasured. Failure-path validation is still needed.

## Phase 8 — dashboard

- [x] Build restrained localhost Flask UI with real status, incidents, topology, snapshots, diagnostics and automation controls.
- [x] Protect state-changing endpoints appropriately with local binding, CSRF checks and fixed repair targets.

Flask dashboard is running on `127.0.0.1:5000`. Live router status, topology, resource metrics, managed settings, incident history, snapshots, controls, and manually imported Ubuntu client diagnostics render in four sections. CSRF-protected POST endpoints, localhost Host restriction, fixed fault allowlist, and strict diagnostic schema are tested. Client report import was live verified; the form is operator driven and has no continuous guest agent. Desktop and 500px browser renders were visually inspected. A full interactive browser control walkthrough and failure-state validation remain in Phase 9.

**Gate/tests:** displayed values trace to live reads or database; unavailable data shown as unavailable.

## Phase 9 — validation

- [x] Run Pytest and documented live fault demonstrations for all four faults in manual and automatic modes. Incidents #6–#9 are genuine one-at-a-time automatic repairs; #9 also has fresh post-repair Ubuntu verification.
- [x] Test disconnections, multiple faults, retries, control modes and security boundaries. Outage, paired recovery and control blocking passed on the lab. Retry limits and missing readback have constructed-response coverage.
- [ ] Complete the WinBox operator rehearsal and interactive dashboard walkthrough.

**Gate/tests:** repeatable results and known limitations recorded.

## Phase 10 — final academic package

- [x] Align the README, setup and architecture with the current application. The repo includes a live demo sequence, topology and data-flow diagram, and viva questions.
- [x] Reproduce the application installation from a tracked-source export with a new Python environment and empty database. Verify localhost startup, the live read-only CHR probe and the baseline approval gate.
- [ ] Provision and verify separate CHR and Ubuntu VMs to confirm the topology and identity setup can be repeated from scratch.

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

## Live automatic four-fault gate - 2026-12-15

With explicit student approval, all four fixed faults passed separate real CHR **automatic** tests. The running dashboard monitor, not a manual repair call, produced incidents #6–#9 with one attempt and verified router readback each; #9 also has a fresh Ubuntu result linked after repair. The test harness restored `monitor_only` and exact baseline #2 after each case; host-only management stayed reachable around the client LAN test. This closes the one-at-a-time automatic happy-path gate. Phase 9 remains open for live outage, failed readback, simultaneous-fault and control-blocking boundaries. The specific WinBox operator path and full interactive dashboard control walkthrough remain rehearsal tasks.

## Restart and safety coverage - 2026-12-16

- [x] Restart the existing lab after a Windows shutdown. Verified both VMs, localhost dashboard HTTP 200, healthy baseline #2 and fresh Ubuntu gateway, internet and DNS results.
- [x] Verify ambiguous write rollback and the attempt cap with constructed RouterOS responses. The demo harness restores the baseline after a timeout following an applied change. A fourth repair attempt is blocked after three failed readbacks on the same incident.
- [ ] Rehearse the WinBox operator path and record its new incident and independent Ubuntu results.
- [x] Validate live outage, simultaneous faults and control blocking. Incidents #11 and #12 show separate automatic repairs with zero attempts while each safety control was active.

The repeat NAT demonstration on 2026-12-16 exercised the dashboard's automatic-mode confirmation and the live background monitor. Fault injection used the existing lab REST path because Windows automation could not control WinBox. The dashboard rejected a subsequent automatic-mode request without the exact confirmation (HTTP 400) and stayed in Monitor only.

The follow-up live tests covered a paused router VM and simultaneous DNS/NAT faults. The dashboard distinguished the outage from a fault. Emergency Stop and Pause held both live faults at zero attempts. Once recovery resumed, the monitor repaired them on separate polls and returned to the approved baseline. Independent Ubuntu checks passed after both repairs. The unit and local integration suite passed 46 tests.

- [x] Verify the student's end-to-end NAT rehearsal outcome. Incident #13 proves automatic recovery with verified router readback, and the student's post-fault Ubuntu screenshot proves gateway, internet and DNS checks passed. The incident evidence does not identify the fault injection interface.

## Recovery activity on Overview - 2026-12-19

- [x] Surface observed faults, recorded repair attempts and verified results on Overview during the viva. Fast repairs retain their final result between polls.

## Incident details during refresh - 2026-12-19

- [x] Verify incident details remain open across unchanged polls and incident updates, and stay closed after an operator closes them.

## Private source backup - 2026-12-19
- [x] Prepare the viva source for private version control, with a README explaining the lab topology, supported faults, measured example, and fresh-clone requirements.
