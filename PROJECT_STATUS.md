# Project status — 2026-12-16

**Current phase:** Four-fault manual and automatic recovery, a live router outage, paired DNS/NAT recovery and the recovery controls are verified. A clean application install also passed against the existing isolated CHR. Estimated completion is about 95% for the lab on this laptop. The WinBox operator rehearsal remains open. Provisioning a separate pair of VMs is an additional reproducibility check. Optional Phase 11 is excluded.

## Verified lab

- VirtualBox 7.2.22 installed from Oracle's signed installer. `NetRevive-Router` has 1 vCPU, 512 MiB RAM, NAT WAN (ether1), internal `NetRevive-LAN` (ether2), and host-only management (ether3). Interface roles were matched by MAC. VMware, physical networking, and Windows security settings were untouched.
- VirtualBox host-only adapter is `192.168.56.1/24` with its default DHCP disabled. CHR management is `192.168.56.10/24` on ether3; Windows ping succeeded 4/4 even after client LAN setup. WinBox 4.5 connected and the service readback shows `available-from=192.168.56.0/24`.
- CHR WAN received `10.0.2.15/24` from VirtualBox NAT and pinged `1.1.1.1` 3/3. CHR license is `free`, subject to MikroTik's 1 Mbit/s sent-traffic limit per interface.
- Ubuntu Server 24.04.5 ISO SHA-256 matched Ubuntu's published SHA256SUMS. `NetRevive-Client` has one internal NIC, 2 GiB RAM, 1 vCPU, and a dynamic 12 GiB VDI on D:. Installer boot stalled with 2 vCPUs, then succeeded with 1 vCPU. Ubuntu was installed on the new virtual disk with simple ext4 `/` and no LVM or extra packages. ISO ejected. Ubuntu console login succeeded as `netrevive` on `netrevive-client`; the welcome screen showed Ubuntu 24.04.5 LTS and kernel 6.8.0-139-generic. No password is stored in project files.
- CHR ether2 has `10.77.20.1/24`. DHCP pool `netrevive-pool` spans `10.77.20.100-200`; `netrevive-dhcp` runs only on ether2 with a 1-hour lease. DHCP network offers gateway `10.77.20.1` and DNS `1.1.1.1`. The only NAT rule is a `srcnat` masquerade restricted to source `10.77.20.0/24` exiting ether1, commented `netrevive-managed-nat`.
- Ubuntu persistent netplan file `/etc/netplan/01-netrevive.yaml` enables DHCP on `enp0s3`; `netplan generate` and `apply` succeeded. Ubuntu has `10.77.20.200/24` and default route via `10.77.20.1`; CHR lease table confirms the same IP, hostname, and client MAC. Ubuntu ping to gateway and `1.1.1.1` each received 3/3, 0% loss. `getent ahostsv4 example.com` returned IPv4 records.
- Ubuntu root filesystem is 11.71 GiB with 38.9% used at first login. The VDI file occupied 3,211,788,288 bytes (2.991 GiB) on D:. WMI reported C: 8,964,509,696 bytes free and D: 14,244,179,968 bytes free after installation.
- A later clean `sudo reboot` completed; Ubuntu returned to its 24.04.5 login prompt, systemd reached network online, and CHR still showed the bound `.200` DHCP lease. Ubuntu remains at its login screen.
- CHR `www` REST service was limited to `192.168.56.0/24`; other plain HTTP web components were disabled, leaving only REST. Created custom `netrevive-read` group with `read,api,rest-api` and no write/reboot/sensitive policies. Created `netrevive-monitor` restricted to source `192.168.56.1/32`; its random credential exists only in the ignored local `.env`. The account successfully read RouterOS identity, resources, interfaces, IP addresses, DHCP server/lease/network, DNS, NAT and routes over host-only HTTP. HTTP Basic is a temporary isolated-lab arrangement; certificate-validated HTTPS remains a security improvement before any broader access.
- Project-local Python 3.12 virtual environment contains Requests 2.34.2, python-dotenv 1.2.4, and Pytest 9.2.0. `python -m netrevive.probe` returned live RouterOS 7.24.8, uptime, CPU/memory and resource counts without a credential. Three focused Pytest checks passed. Git repository initialized; `.env`, `.venv`, `lab-assets` and `lab-vms` were verified ignored.
- Phase 5 schema has snapshots, a one-row approved baseline pointer, settings, incidents and verification tables. Initial settings are `monitor_only`, `paused=false`, `emergency_stop=false`. Live sanitized candidate **#1** was captured at 2026-12-15 14:20 UTC and passed all 12 configuration checks. Managed IDs and values are in [BASELINE_REVIEW.md](BASELINE_REVIEW.md). The database is ignored by Git; its original capture was scanned for the REST password with no match. This capture did not rerun Ubuntu connectivity tests.
- On 2026-12-15 a fresh read-only REST check again returned CHR 7.24.8 with 12/12 configuration checks passing. Every selected resource, router identity, and version matched candidate #1; there were no managed differences. Windows management ping succeeded 4/4. No new snapshot was saved.
- `netrevive/detection.py` classifies the four supported faults against the approved snapshot and blocks classification for changed identities, missing resources, unrelated settings, and WAN/management guardrail changes. `netrevive/monitor.py` makes a single read-only pass; a router outage is reported separately from a configuration fault. No repair action is implemented.
- `netrevive/incidents.py` stores read-only fault observations in SQLite, deduplicates repeated detections, and resolves incidents only after a complete detection pass. Blocked detection and router outages cannot close incidents. The local database migrated to include `last_seen_at` and `resolved_at`. Twenty-one focused/mock Pytest tests pass. No router fault was induced in this stage.
- The student explicitly approved the four settings in [BASELINE_REVIEW.md](BASELINE_REVIEW.md), including DHCP DNS offer `1.1.1.1`. A fresh live REST read again passed 12/12 checks and matched every selected resource, router identity and version from candidate #1. Windows management ping passed 4/4. Saved that read as **snapshot #2** and promoted it at 2026-12-15 14:48:38 UTC. Readback confirmed approved baseline #2, two total snapshots, zero incidents and `automation_mode=monitor_only`. A live `netrevive.monitor` pass reported router reachable and configuration healthy, with zero incidents; it did not measure Ubuntu client connectivity.
- Flask 3.1.3 is installed only in the project virtual environment. `netrevive.dashboard` runs on `127.0.0.1:5000` with a 10-second monitor loop. Its live API and page showed CHR reachable, selected configuration healthy, client connectivity `not_measured`, and four incident records after the live tests; headless Chrome rendered the page. The dashboard has topology, router metrics, managed services, incidents, snapshots, average verified recovery time, and CSRF-protected mode/pause/emergency/manual repair controls.
- Recovery code enforces a separate credential, four fixed RouterOS PATCH paths/record IDs/properties, live pre-write identity/property checks, monitor-only default, pause/emergency stop, a 60-second cooldown, at most three attempts per incident, and readback configuration verification. The suite passes 36 constructed-response/temporary-database tests. A live read-only REST check confirmed `/interface/ethernet` uses approved ether2 ID `*3` and MAC.
- After the student's specific approval, created custom `netrevive-repair` group with `read,write,api,rest-api` only and `netrevive-recovery` user limited to `192.168.56.1/32` on the CHR. A first PowerShell password-generation attempt failed and entered RouterOS's interactive password prompt; the new user was promptly disabled, verified with the `X` flag, assigned a cryptographically random 32-character password, then re-enabled. Host-only REST login and readback confirmed the final source restriction, enabled state, and group policies; no credential was printed or saved in project source. The random password is only in ignored `.env`.
- Ran four isolated one-at-a-time live fault demos with `netrevive.live_demo`: managed NAT disabled, DHCP server disabled, DNS offer changed, and client LAN ether2 disabled. Each produced one real incident and one successful readback configuration verification. Incidents #1–#4 are resolved with one attempt each, durations 27, 30, 33, and 145 ms; `client_verified` is null. The script rechecked exact baseline/IDs before injection, restored approved values, and returned mode to `monitor_only` each time. Final live monitor showed reachable, configuration healthy, four resolved incidents, and zero open incidents. Management ping around the LAN test passed 2/2 before and 2/2 after. No independent current Ubuntu client diagnostic was run.
- RouterOS configured `www` and WinBox services still show `available-from=192.168.56.0/24`; duplicate dynamic service rows reflected active host-only sessions, not extra unrestricted configuration. Both monitor and recovery password byte strings were absent from ignored SQLite. The dashboard now displays four incidents and an average verified configuration recovery time of 58.75 ms. Automatic recovery was never enabled.
- Exercised the live dashboard's session-token protected control endpoint: selected manual mode, enabled pause and emergency stop, then restored emergency stop off, pause off and `monitor_only`. A scan of 27 Git-tracked files found neither REST password; `.env`, SQLite, and dashboard screenshots remain ignored.
- With student approval, reset only the Ubuntu `netrevive` login through the Ubuntu Server ISO recovery shell. Mounted the installed `/dev/sda2` root, changed the account password in a chroot, unmounted, ejected the ISO, and booted the installed disk. Login with the new password succeeded. The password was given to the student in chat and is not stored in project files, screenshots, or logs.
- **Independent post-repair client check:** `ip -br address show enp0s3` showed `10.77.20.200/24` UP; `ip route` showed default via `10.77.20.1`. `ping -c 3 10.77.20.1` and `ping -c 3 1.1.1.1` each returned 3/3 with 0% loss. `getent ahostsv4 example.com` returned IPv4 addresses. These were measured after the four repairs and prove the current end-to-end path works; they do not retroactively set per-incident `client_verified`, which remains null.
- Added a fixed Ubuntu probe for interface IPv4, default route, gateway ping, external IP ping, and DNS resolution. `scripts/run-client-probe.ps1` runs it transiently in an already authenticated Ubuntu console and saves an ignored screenshot; it does not install a guest agent or change VM networking. A local CSRF-protected dashboard form imports only this report schema into `client_checks` SQLite history. The dashboard computes `healthy` only when the client address/gateway and all three traffic tests pass, and marks a report `stale` after two minutes. Importing a report never marks older incidents client-verified.
- The repeatable script produced a real Ubuntu report at 2026-12-15 15:56:16 UTC: `10.77.20.200`, gateway `10.77.20.1`, gateway ping=true, internet ping=true, DNS=true. The localhost dashboard accepted the operator-imported report and showed client `healthy`, router available, configuration healthy, and `monitor_only`. A preceding report was observed turning `stale` after two minutes while router status remained healthy. No credential was in the report or screenshot.
- Added an explicit incident-client verification action. It accepts only a fresh report measured after a configuration-verified repair and within ten minutes; an old or pre-repair report cannot be attached, and one report can verify only one incident. Repeated the approved isolated NAT fault as incident **#5**. The live demo detected it, repaired it, read back approved baseline #2, and restored `monitor_only`. A new Ubuntu report at 2026-12-15 16:02:53 UTC again passed address, gateway, external IP ping and DNS. The dashboard imported it and recorded incident #5 with `config_verified=1`, `client_verified=1`, plus a client verification row. Incidents #1–#4 remain client-unmeasured.
- Final checks: 41 constructed-response/temporary-database Pytest cases passed. A live read-only monitor pass showed CHR available, configuration healthy, zero open incidents, client report stale after its two-minute window, and no repair attempted. Dashboard HTTP returned 200 and its API still showed incident #5 verified on configuration and client sides with `monitor_only`. Source/docs scan found no known Ubuntu/admin password fragment.

## Pending

- Ubuntu client diagnostics reach the dashboard through an operator-imported console report. They are not collected continuously; a report can verify one named recent repair when the operator selects its incident ID. Incidents #5 and #9 have this proof; incidents #1–#4 and #6–#8 remain client-unmeasured. Reports expire from the current health label after two minutes and stay in history.
- The live router outage, paired DNS/NAT recovery, Pause and Emergency Stop were verified. Losing the connection during a write was covered with constructed responses. Keep the running mode `monitor_only` outside an authorized demo.
- RouterOS DNS relay is not enabled; the approved DNS baseline is the DHCP network offer `1.1.1.1`.
- Improve REST transport to certificate-validated HTTPS before any access beyond the isolated host-only link.

## Limits

- Router WAN, host management, and Ubuntu client LAN were tested separately. Automatic mode also passed four one-at-a-time live recovery tests; the dedicated recovery account and four manual repairs were previously verified.
- Ubuntu's VMSVGA boot log reported an unsupported vmwgfx hypervisor warning; the installed Server console and tested networking work. Do not change host security settings to address the warning.
- Python and Git work by direct path but are absent from this tool shell's PATH.

## Exact next action

Test live failure and control boundaries, including router outage and a failed repair readback, before relying on automatic recovery for an unattended deployment. Keep `monitor_only` as the running mode outside an authorized demo, and do not retroactively verify incidents #1–#4 or #6–#8.


## Dashboard visual redesign - 2026-12-15

The student supplied NetRevive Network Logo.png and requested a researched UI/UX redesign with no logic changes. The original logo remains at the project root; an unchanged copy is served from netrevive/static/netrevive-logo.png. The HTML template, CSS, and client-side rendering now use a warm white, navy, and burgundy palette, grouped navigation, separate health cards, a network map, service cards, and readable evidence tables. The research and rationale are in DASHBOARD_DESIGN.md.

Only the local Flask dashboard was restarted. The live page, CSS, JS, and logo returned HTTP 200. Desktop (1440px) and narrow (500px) headless Chrome screenshots were visually checked and stay ignored under lab-assets. A 390px command produced a cropped render because of Chrome's minimum window width, so it is not evidence of a true 390px viewport. All 41 Pytest cases passed, every JavaScript element ID exists, and the live API reported router available, configuration healthy, five incidents, and monitor_only. The prior client report is correctly stale. No router, VM, backend, or recovery setting changed. Overall project completion remains approximately 80%.

**Exact next action:** test live failure/control boundaries including router outage and failed readback, preserving approved baseline #2 and monitor_only; then complete final academic packaging.

## Simplification audit - 2026-12-15

The student requested a critical, code-based audit before any removal or redesign. SIMPLIFICATION_REVIEW.md classifies current features, maps code dependencies, and proposes a smaller final dashboard. No application, database, router, VM, control, or network change was made. The main finding is that the dashboard exposes too many supporting details for a fifth-semester viva, while the desired automatic recovery sequence remains unverified live. The current safe mode stays monitor_only. Read-only API: router available, configuration healthy, client report stale, baseline #2, five historical incidents, pause/emergency false. Existing Pytest suite passed 41/41.

**Exact next action:** wait for student approval of a UI-only simplification and preference on whether optional client import/incident-linking tools should remain in an advanced area. Separately validate automatic recovery safely before using it in a viva demo.

## Approved dashboard simplification - 2026-12-15

The student approved a presentation-focused simplification that preserves existing capabilities. The running dashboard now has four sections: Overview, Incidents, Configurations and Diagnostics. The original logo and off-white/navy/burgundy palette remain. Overview shows separate router, configuration and Ubuntu health, the four managed settings, topology, active faults, latest recovery, automatic control and emergency stop. Incidents retain history, durations, verification and expandable technical records. Configurations retain comparison, approved baseline, snapshots and expandable manual/pause controls. Diagnostics retain router metrics and expandable Ubuntu report import and incident linking. Backend routes, recovery rules, SQLite schema and RouterOS settings were unchanged.

Verification: `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 41/41. `git diff --check` reported no whitespace errors. All 25 JavaScript element IDs were found in the template. Read-only localhost page returned HTTP 200 with four sections and the logo; `/api/status` reported router `available`, configuration `healthy`, Ubuntu `stale`, approved baseline #2, five incidents, `monitor_only`, pause false and emergency stop false. Desktop and 500px headless Chrome screenshots were visually inspected. Interactive browser automation was unavailable, so a full click-through of controls remains unverified in this session. [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md) explains operation and demo limits. No live fault or automatic repair was attempted.

**Exact next action:** obtain explicit approval for controlled, one-at-a-time live automatic recovery tests of the four approved CHR faults, then verify each incident and baseline restoration and return to `monitor_only`. Do not call automatic recovery live demonstrated before these tests pass.

## Live automatic recovery validation - 2026-12-15

The student explicitly approved four one-at-a-time live automatic fault tests on only the isolated `NetRevive-Router`. The new reproducible `netrevive.auto_demo` harness requires the exact CHR management URL, healthy approved baseline #2, a fixed writer allowlist target, Monitor only, pause off and emergency stop off before each injection. It temporarily chooses automatic mode, changes one approved property through the host-only REST link, then waits for the existing dashboard monitor to create and repair an incident **without a manual repair call**. In `finally`, it returns to `monitor_only`, rolls back a remaining fault if needed and verifies the full baseline. The running monitor's `checked_at` advanced over a 12-second preflight, proving the background loop was active.

| Incident | Fault | Automatic attempts | Router readback | Duration | Incident-specific Ubuntu check |
| --- | --- | ---: | --- | ---: | --- |
| #6 | Managed NAT disabled | 1 | Passed | 66 ms | Not measured |
| #7 | DHCP server disabled | 1 | Passed | 44 ms | Not measured |
| #8 | Client DNS offer changed | 1 | Passed | 41 ms | Not measured |
| #9 | Client LAN ether2 disabled | 1 | Passed | 176 ms | Passed after repair |

Every case ended with a live snapshot exactly matching approved baseline #2. Windows management ping returned true before and after the LAN test. At 2026-12-15 17:32:52 UTC the existing Ubuntu console probe reported `10.77.20.200`, gateway `10.77.20.1`, gateway ping=true, internet ping=true and DNS=true. The localhost dashboard accepted that fresh report and linked it to incident #9 (`client_verified=1`); the report cannot be reused for #6–#8. Final API and read-only monitor showed router available, configuration healthy, zero active faults, baseline #2, `monitor_only`, pause false and emergency stop false. The 41 existing Pytest cases passed. The displayed Ubuntu health will become stale after two minutes as designed.

These live faults were injected through the lab REST link, not by clicking WinBox. The automatic monitor and recovery path were genuine. A future viva rehearsal should exercise the WinBox operator steps. Simultaneous faults, a router outage during repair, failed readback and live control-blocking tests are still open; do not claim those boundaries have been demonstrated.

**Exact next action:** rehearse the WinBox → automatic detection → recovery → Ubuntu → incident path on one approved fault, then validate remaining failure/control boundaries and finish the academic package. Keep `monitor_only` outside the authorized rehearsal.

## Restart and demo reliability - 2026-12-16

Started NetRevive-Router from power off and resumed NetRevive-Client from its saved state. The restarted dashboard returned HTTP 200. Its live API reported router available, approved baseline #2, healthy configuration, zero faults and nine existing incidents. WinBox TCP port 8291 responded. Ubuntu console checks at 04:12:02 UTC showed `10.77.20.200/24`, the DHCP default route through `10.77.20.1`, two replies from each ping target (`10.77.20.1` and `1.1.1.1`), and IPv4 DNS results for `example.com`. The dashboard's previously imported client report was stale, as expected after restart.

The automatic demo harness now checks for rollback after a write timeout, because RouterOS can apply a change before the response is lost. A regression test with a simulated timeout verified that the approved NAT setting and Monitor only mode were restored. A second constructed-response test verified that three failed readbacks keep the incident open and block a fourth write. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 43 tests. Setup and demo guides now include the tested restart path and exact viva sequence.

The student signed in to WinBox. The Windows computer-use helper could not connect. The supervised three-minute rehearsal window expired without a new NAT incident, then restored Monitor only and verified healthy baseline #2 and nine existing incidents. A control POST without a valid token returned HTTP 403.

**Exact next action:** open a fresh rehearsal window once the student is ready at the WinBox Terminal. Verify the new NAT incident and run fresh Ubuntu checks after the repair.

## Repeat NAT demonstration with client verification - 2026-12-16

The student asked the assistant to introduce the fault. With native WinBox control unavailable, the assistant used the existing host-only RouterOS REST connection to disable only the approved managed NAT record on the isolated CHR. A supervised window enabled Automatic recovery through the dashboard control endpoint with the exact confirmation phrase. At 04:34:37 UTC the live monitor detected and repaired the change. Incident **#10** resolved after one automatic attempt with a verified configuration readback. The write and readback took 63 ms.

The fixed Ubuntu console script (`& '.\scripts\run-client-probe.ps1'`) produced an independent report at 04:36:29 UTC. It showed address `10.77.20.200`, gateway `10.77.20.1` and passing gateway ping, internet ping and DNS. The dashboard accepted the fresh report and linked it to #10. API readback confirmed `config_verified=1` and `client_verified=1`. The router ended healthy on baseline #2 with zero active faults and Monitor only enabled. A later automatic-mode request without the exact confirmation returned HTTP 400 and the mode remained Monitor only.

Updated README startup, the architecture diagram and separate-installation prerequisites. The WinBox click path, live failure cases and a second installation remain open. **Exact next action:** exercise the single managed NAT fault directly from WinBox during an authorized operator rehearsal. Use #10 as the verified REST fallback evidence.

## Live outage, paired failures and recovery controls - 2026-12-16

Fixed the automatic monitor's handling of multiple faults. Previously the first fault could prevent later faults from being tried while it was cooling down or after it reached its attempt limit. The monitor now skips ineligible incidents and attempts at most one write per poll. A router-wide safety failure still blocks all writes. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 46 tests, including a real loopback transport failure, a constructed missing readback after a write, and constructed paired-fault tests for cooldown and exhausted attempts.

The student approved briefly pausing and resuming only NetRevive-Router. During the pause the live dashboard reported router unavailable, configuration unknown, zero inferred faults and the same ten incidents. Resuming returned the dashboard to available and healthy on baseline #2.

The approved lab REST test then induced the client DNS offer and managed NAT faults together. The live monitor observed both. Emergency Stop and Pause each held both incidents at zero attempts. After both controls cleared, the automatic monitor restored the DNS offer as incident #11 at 04:43:20 UTC (45 ms) and the NAT rule as #12 at 04:43:30 UTC (60 ms). Both resolved with one attempt and a verified readback on separate polls. The final snapshot exactly matched baseline #2. Mode returned to Monitor only, with Pause and Emergency Stop cleared.

Independent Ubuntu console checks at 04:44:01 UTC showed address `10.77.20.200/24`, default gateway `10.77.20.1`, two gateway and two external-IP ping replies, and IPv4 DNS results for `example.com`. This check measured connectivity after both repairs. It was recorded separately from incident-specific client reports. Loss of readback during a live router write was simulated in the test suite.

**Exact next action:** rehearse the remaining WinBox Terminal step with the student acting as operator. Then check a fresh installation in a separate isolated lab.

## Clean application installation - 2026-12-16

Exported tracked files from commit `ff1228d` and created a new Python 3.12 virtual environment in an ignored test folder. The source export had no `.env`, SQLite database or virtual environment. Installation from `requirements.txt` succeeded. `python -m pip check` found no broken requirements and `python -m pytest -q` passed 46 tests in the clean environment.

Started a separate instance on a loopback test port. The dashboard and its JavaScript, stylesheet and logo returned HTTP 200. A blank database started in Monitor only with no incidents or approved baseline. The read-only probe against the existing CHR 7.24.8 succeeded. Snapshot #1 passed all 12 configuration checks and remained unapproved. Reused the previously approved snapshot #2 in the test database through a read-only connection to the main database. The fresh app then reported the existing router available and configuration healthy. The check used the read-only account in memory and closed its local server after testing.

The Windows computer-use native pipe was unavailable when checked for WinBox automation. **Exact next action:** perform the WinBox Terminal rehearsal with a hands-on operator. Separate CHR and Ubuntu provisioning remains untested.

## Student rehearsal result - 2026-12-16

During the student walkthrough, dashboard incident **#13** recorded a disabled managed NAT rule at 09:57:27 UTC and automatic recovery at 09:57:30 UTC. Router readback verified the restored configuration. The student reported running the Ubuntu checks after the fault. Their console screenshot shows three successful replies each from `10.77.20.1` and `1.1.1.1`, zero packet loss, and IPv4 answers for `example.com`. This manual evidence is separate from the dashboard's client-report field. The dashboard records what it detected and repaired. The fault injection interface is not part of that incident record.

Returned the live dashboard to Monitor only through its local control endpoint. Readback showed baseline #2, healthy configuration and zero active faults. **Exact next action:** use #13 and the Ubuntu console result as the rehearsal evidence. For the repeatable installation check, provision the two guests in a separate isolated lab.

## Recovery activity on Overview - 2026-12-19

Overview now displays live recovery activity. Headless Chrome showed automatic NAT incident #14 with verified router readback in 197 ms. During the check the router was healthy and automatic mode was enabled.

## Incident details during refresh - 2026-12-19

Incident details now stay open during dashboard polling and follow the same incident when new rows arrive.

## Private source backup - 2026-12-19
GitHub repository M-Rehan476/NetRevive was created with private visibility for the viva source and project history. All 46 project tests passed during backup preparation.
