# Development log

## 2026-12-15 — Phase 1 initiation

- Inspected empty `D:\SNA LAB PROJECT`; created all ten requested documentation files. No existing project content was overwritten or deleted.
- Read-only Windows inspection confirmed OS build, CPU, RAM, disk space, Python/pip/SQLite, Git, VMware installation and active IPv4 routes. Initial sandbox denied WMI/network cmdlets, so read-only targeted elevation was used for hardware/storage; `ipconfig` and `route print` worked without changing settings.
- Found no conventional VirtualBox installation or host-only adapter. Did not infer anything about powered-off VMware VMs or portable WinBox. No system installation, VM change, physical network change, or application implementation occurred.
- Consulted official Oracle VirtualBox, MikroTik CHR/REST/WinBox, Ubuntu Server and Python documentation. Drafted reproducible setup steps and documented storage/approval gates.
- **Tests:** command-level inventory only. Python 3.12.10, pip 25.0.1, SQLite 3.49.1 and Git 2.52.0.windows.1 ran successfully by direct path; `vmrun list` showed zero running VMs; active route check showed no overlap with proposed subnets. No live RouterOS, Ubuntu, API, or application tests.
- **Remaining:** select sufficient VM storage; confirm existing relevant powered-off VMs; approve and install/verify VirtualBox; configure isolated lab in Phase 2.

## 2026-12-15 — Phase 2 preparation

- Read permanent documentation and student's new instructions. Student reaffirmed VirtualBox and required VMware/VMs to remain unchanged, with interactive stage-by-stage setup.
- Verified by read-only WMI: firmware virtualization enabled, Windows hypervisor present, six CPU cores, 4.84 GiB free RAM, C: 11.59 GiB and D: 16.43 GiB free; D: uses NTFS. Found Ubuntu 24.04.3 **Desktop** ISO in Downloads root, not a Server ISO. No conventional VirtualBox installation found.
- Consulted official Oracle 7.2.22 release/download and Hyper-V guidance, MikroTik CHR requirements/download, and Ubuntu Server 24.04 requirements/download. Replaced the unsupported 30 GiB free-space gate with a split-drive, dynamically allocated storage plan and required measurement checkpoints. No installer downloaded, system changes, VM changes, or application code.
- **Next:** obtain approval for the concrete VirtualBox 7.2.22 installation with host-only driver; install and verify one stage before proceeding.

## 2026-12-15 — VirtualBox installation

- Student approved VirtualBox system installation. Downloaded the official 7.2.22 Windows installer to Downloads; SHA-256 matched Oracle's published checksum and Windows Authenticode reported a valid Oracle America, Inc. signature.
- Launched elevated installer; student completed its wizard. Installer exited 0. Verified `VBoxManage --version` = `7.2.22r175245`, `list vms` empty, host-only adapter up at `192.168.56.1/24`, installed files 0.231 GiB. C: 11.13 GiB and D: 16.43 GiB free after installation.
- Found VirtualBox DHCP enabled on host-only management (`192.168.56.101-.254` pool). This must be resolved before attaching router management. No CHR/Ubuntu VMs, client DHCP, or application code yet. `VBoxManage list hostonlynets` returned unknown subcommand; `list hostonlyifs` and `list dhcpservers` provided the needed evidence.
- **Next:** CHR VDI preparation and approved isolated VM/network configuration; live boot and interface mapping still untested.

## 2026-12-15 — CHR image preparation

- Downloaded official MikroTik CHR long-term v7.24.8 x86-64 VDI ZIP into ignored `lab-assets` and extracted the VDI. The ZIP was 45,222,124 bytes; VDI 53,478,400 bytes. VirtualBox `showmediuminfo` recognized dynamic VDI, 128 MiB virtual capacity, 51 MiB actual disk. D: had 16.33 GiB free afterward.
- No VM created or booted. VirtualBox default DHCP on management remains enabled pending approval to change virtual networking.

## 2026-12-15 — Router VM created and booted

- Student approved the isolated VirtualBox network changes. Disabled VirtualBox host-only management DHCP (`Enabled: No`). Created `NetRevive-Router` in ignored `lab-vms`, 1 CPU, 512 MiB RAM, BIOS, SATA CHR disk. Verified NIC1 NAT, NIC2 internal `NetRevive-LAN`, NIC3 host-only, with MACs recorded in ENVIRONMENT.md.
- `VBoxManage startvm` succeeded. Console screenshot showed `MikroTik 7.24.8 (long-term)` and `CHR Login:`. Student is completing first login and setting a private password. In-guest interface mapping, license, management IP and WinBox access remain unverified.
- Downloaded and extracted official WinBox 4.5 Windows 64-bit ZIP; executable has valid MikroTik signature and reports file version 4.5. Started asynchronous official Ubuntu Server 24.04.5 ISO BITS transfer; no ISO checksum or VM installation yet.

## 2026-12-15 — Management and client VM shell

- RouterOS output matched ether1/2/3 to VirtualBox NAT/internal/host-only adapters by MAC. Student set `192.168.56.10/24` on ether3; Windows ping 4/4 and ARP matched ether3 MAC.
- Signed WinBox 4.5 connected privately to CHR. Used authenticated VirtualBox console to set MikroTik-documented WinBox source restriction; readback `available-from=192.168.56.0/24` and host-only TCP 8291 still reachable. RouterOS warned legacy `address` keyword is deprecated, but setting succeeded. No password recorded.
- Created `NetRevive-Client` shell with one internal NIC, 2 CPUs, 2 GiB RAM, BIOS, 12 GiB dynamic VDI (2 MiB initial physical size) and empty DVD. Ubuntu OS has not booted; ISO transfer still in progress.
- Read-only `/system license print` showed CHR `level: free`; did not record system ID. Official MikroTik documentation confirms 1 Mbit/s sent-traffic limit per interface, suitable for functional tests but not throughput benchmarking.
- RouterOS `/ip address print` readback showed ether1 dynamic `10.0.2.15/24` and ether3 static `192.168.56.10/24`. Three-packet CHR ping to `1.1.1.1` received 3/3, 0% loss. This verifies router WAN access only.

## 2026-12-15 — Ubuntu Server installer

- Completed official Ubuntu Server 24.04.5 ISO BITS transfer to Downloads and matched its SHA-256 against Ubuntu's published SHA256SUMS. Attached the ISO to the existing `NetRevive-Client` DVD and booted it.
- Initial boot with 2 vCPUs stalled at `Loading essential drivers`; pause/resume exposed a kernel error. Changed only the new client VM to 1 vCPU and rebooted. The installer reached its language screen without changing Windows Hyper-V, Memory Integrity, VMware, or the physical network.
- Selected English and US keyboard, standard Server, no network lease until CHR LAN DHCP is configured, blank proxy, default mirror, no online update, and only the new 12 GB VDI. Disabled LVM; reviewed installer plan showing 1 MB BIOS boot partition plus 11.997 GB ext4 `/`, then confirmed installation on that empty VDI.
- Created local username `netrevive` and hostname `netrevive-client`; a unique password was generated and shared with the student only in chat. Skipped Ubuntu Pro and optional SSH server. The installer reached `Installing system`; first boot and disk usage are pending.

## 2026-12-15 — Ubuntu first boot and client LAN

- Installer reported completion. Ejected the ISO from the running VM's existing virtual DVD (`storageattach ... --medium emptydrive`); then rebooted. Ubuntu 24.04.5 LTS and kernel 6.8.0-139-generic reached a login prompt; local `netrevive` login succeeded. Root filesystem was 11.71 GiB with 38.9% used. Initial boot waited for a lease because the installer had left `enp0s3` down.
- Rechecked that no host route used `10.77.20.0/24` and VirtualBox host-only DHCP remained off. RouterOS readbacks showed no pre-existing ether2 address, DHCP server, pool, or NAT rule. Assigned `10.77.20.1/24` to ether2; created `netrevive-pool` (`10.77.20.100-200`), DHCP network with gateway `10.77.20.1`/DNS `1.1.1.1`, and enabled `netrevive-dhcp` only on ether2. Readbacks confirmed every setting.
- Added one managed masquerade rule: `chain=srcnat src-address=10.77.20.0/24 out-interface=ether1 action=masquerade comment=netrevive-managed-nat`. Readback confirmed scope; no existing NAT rules were modified.
- In Ubuntu, wrote `/etc/netplan/01-netrevive.yaml` for DHCP on its only NIC `enp0s3`, set mode 600, and ran `netplan generate`/`apply`. Ubuntu received `10.77.20.200/24`, route via `10.77.20.1`; CHR lease readback matched Ubuntu MAC `08:00:27:68:90:3E` and hostname `netrevive-client`.
- Ubuntu `ping -c 3 10.77.20.1` and `ping -c 3 1.1.1.1` each got 3/3, 0% loss. `getent ahostsv4 example.com` returned IPv4 records. Windows `ping -n 4 192.168.56.10` still got 4/4. Client VDI file was 3,211,788,288 bytes (2.991 GiB); WMI free space C: 8,964,509,696 bytes, D: 14,244,179,968 bytes.

## 2026-12-15 — Read-only RouterOS REST integration

- Consulted the current MikroTik REST/user/webserver manuals. Confirmed `www` service was enabled without a source limit, then set `available-from=192.168.56.0/24`. Disabled the plain HTTP index, WebFig, graphs, CRL, SCEP and ACME components, leaving REST on the isolated host-only service. A read-only admin REST identity probe returned `CHR`.
- Created custom `netrevive-read` group with only `read,api,rest-api` policies, per MikroTik REST requirements. Created dedicated `netrevive-monitor` account limited to `192.168.56.1/32`. Generated a random credential and saved it only in ignored `.env`; did not print it or add it to docs/source. Verified this account could read RouterOS identity, resources, interfaces, addresses, DHCP servers/leases, DNS, NAT and routes. HTTP Basic is temporary and confined to host-only management.
- Created `.venv` with already-installed Python 3.12.10 and installed only the relevant approved packages: Requests 2.34.2, python-dotenv 1.2.4, Pytest 9.2.0. Added a fixed-endpoint read-only REST client, safe configuration validation/error handling, a compact CLI probe, pinned requirements, `.env.example`, and three focused tests. Live probe returned CHR 7.24.8, uptime, CPU/memory and resource counts. `pytest -q` passed 3/3.
- Initialized Git under the student's Windows account. A first sandbox-owned empty `.git` folder caused Git's dubious-ownership protection; verified it had no refs, replaced only that empty folder, and reinitialized successfully as the student. `git check-ignore` verified `.env`, `.venv`, `lab-assets`, and `lab-vms` excluded. Created local initial commit `a633a1f`; nothing was pushed.
- Cleanly rebooted only the Ubuntu VM as a persistence check. It returned to the Ubuntu 24.04.5 login prompt; systemd reported network online and CHR still showed the same bound `10.77.20.200` lease. No new login after this reboot was needed for the lease check.

## 2026-12-15 — Phase 5 baseline candidate

- Read permanent project records and existing REST code. Live read-only REST probe still reached CHR 7.24.8. Inspected only nonsecret RouterOS fields and observed ether2 `.id=*3`, `netrevive-dhcp` `.id=*1`, DHCP network `10.77.20.0/24` `.id=*1` offering `1.1.1.1`, and NAT rule `netrevive-managed-nat` `.id=*1`.
- Added a whitelist-only snapshot builder with WAN/management identity guardrails and 12 checks, plus a managed configuration diff function. RouterOS omits `disabled=false` from an enabled NAT rule; normalized that behavior in the snapshot. No raw REST response is stored.
- Added SQLite tables for snapshots, a single approved baseline pointer, settings, incidents and verifications. Initial settings are monitor-only, unpaused, emergency stop false. Baseline promotion function requires a healthy latest snapshot and a nonempty approval note; no promotion was invoked.
- Captured live sanitized snapshot #1 at 2026-12-15 14:20 UTC. All 12 configuration checks passed, with no approved baseline. Local ignored database is 28,672 bytes, zero incidents, and a direct scan found no REST account password. Seven focused Pytest tests passed. No client diagnostic was run during this capture, so its health statement applies only to selected configuration.

## 2026-12-15 — Live candidate recheck and read-only detection

- Read project instructions, context, status, handover, plan, decisions, and relevant source. Local Git has no remote; no GitHub repository is configured.
- Read-only REST recheck returned CHR 7.24.8 with all 12 configuration checks passing. Router identity/version and every selected resource matched snapshot #1; `compare_snapshots` returned no managed differences. `ping -n 4 192.168.56.10` succeeded 4/4. This did not retest Ubuntu client connectivity.
- An attempted command to store a fresh snapshot and approve it was rejected by automatic approval review before it ran. The reviewer judged “ok continue” ambiguous under AGENTS.md's explicit approval requirement. No baseline was promoted or new snapshot saved; no router setting changed.
- Added pure read-only classification for the four supported faults plus blockers for missing/ambiguous records, unrelated properties, changed router identity/version, and WAN/management guardrails. The one-pass monitor refuses operation without an approved baseline. No incidents, recovery account, or repair calls were added.
- **Tests:** `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 18/18; new fault tests use constructed RouterOS responses, and monitor tests cover absent baseline and simulated router outage. `& '.\.venv\Scripts\python.exe' -m netrevive.monitor` reported `Detection unavailable: no approved baseline` as expected. Live induced fault tests were not performed.
- **Next:** obtain unambiguous approval or correction of candidate #1 and DNS offer `1.1.1.1`; after approval, recheck and store/promote a matching fresh healthy snapshot. Continue monitor-only mode.

## 2026-12-15 — Read-only incident observations

- The student's “do whatever is better” did not identify or explicitly approve the reviewed baseline, so no promotion was attempted. Continued with code that can be tested without an authoritative baseline or router changes.
- Added SQLite incident observation timestamps (`last_seen_at`, `resolved_at`) with migration for the existing Phase 5 database and a partial unique index allowing one open incident per fault/resource. Added parameterized, transactional recording that opens, refreshes, and resolves observed faults. Blocked detection performs no incident updates; router connection failure is handled before recording.
- Connected the one-pass monitor to incident recording only after an approved baseline and successful RouterOS read. No automatic recovery, client verification, or router writes were added.
- **Tests:** `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 21/21. New tests used constructed router responses and temporary SQLite databases for simultaneous faults, deduplication, blocked reads, resolution, recurrence, and schema migration. `& '.\.venv\Scripts\python.exe' -m netrevive.monitor` reported `Detection unavailable: no approved baseline`. Readback of local database: one snapshot, no approved baseline, zero incidents, and both new incident timestamp columns. No live fault was induced.
- **Next:** obtain clear approval or correction of candidate #1 and DNS offer `1.1.1.1`; then perform a fresh live check and promote only a matching healthy snapshot. Automatic recovery remains off.

## 2026-12-15 — Explicit baseline approval and live monitor

- Student explicitly replied “ok i approve” after a request to approve the four settings in `BASELINE_REVIEW.md`, including DNS offer `1.1.1.1`. This satisfied the AGENTS.md approval boundary that earlier “ok continue” and “do whatever is better” did not.
- Before the write, a fresh live RouterOS REST read showed CHR 7.24.8, 12/12 passing configuration checks, the same router identity/version and every selected resource as candidate #1, with no managed differences. `ping -n 4 192.168.56.10` succeeded 4/4 on the independent management link.
- Repeated the live read immediately before promotion, aborted on any unhealthy or changed value, saved fresh sanitized snapshot #2, and set the approved baseline pointer to #2 with a nonsecret approval note. Readback: approval time 2026-12-15 14:48:38 UTC, 12/12 passing checks, two snapshots, zero incidents, `automation_mode=monitor_only`, `paused=false`, `emergency_stop=false`.
- `& '.\.venv\Scripts\python.exe' -m netrevive.monitor` reported router reachable (CHR), configuration healthy, no incident changes, client connectivity not measured, recovery not attempted. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 21/21. No RouterOS or VM setting changed; no live fault was induced.
- Verified approved SQLite snapshot #2 remained healthy, incident count was zero, `automation_mode=monitor_only`, and the RouterOS REST password bytes were absent from the database. `git check-ignore -v netrevive.sqlite3 .env` confirmed both local state and credentials remained ignored; `git diff --check` found no whitespace errors.
- **Next:** implement narrow manual repair code with constructed responses and pre-write safety checks. Review the exact RouterOS write account and reversible live test before changing the VM. Keep automatic recovery off.

## 2026-12-15 — Guarded recovery and localhost dashboard

- Read session records and source, then consulted current MikroTik REST PATCH and RouterOS user-policy documentation plus Flask security/deployment guidance. Confirmed PATCH updates one record. Designed a separate recovery credential and fixed allowlist for the four approved resource IDs/properties. No browser-provided path or command reaches RouterOS.
- Added recovery controls and SQLite attempt count migration. Manual/automatic repair re-reads the router, checks baseline identities and unrelated settings, reserves the observed incident, enforces 60-second cooldown and three-attempt cap, PATCHes one property, then reads back and records configuration verification. Client verification stays unknown until independently measured. Automatic mode requires an explicit UI phrase and a recovery account; the SQLite default remains monitor only.
- Installed Flask 3.1.3 in the project `.venv` and pinned it. Added a localhost-only dashboard with a ten-second live monitor loop, separate reachability/configuration/client labels, real router metrics and topology, managed service state, snapshots, incidents, average verified recovery duration, and CSRF-protected controls. `http://127.0.0.1:5000/` returned HTTP 200; live API reported CHR reachable, selected configuration healthy, client not measured, zero incidents, monitor-only mode, listener `127.0.0.1`. Headless Chrome rendered the page; screenshot is ignored in `lab-assets`.
- Read-only REST `GET /interface/ethernet` returned ether2 `.id=*3` and approved MAC, matching the writer's exact target. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 34 tests including constructed-response repairs, safety blocks, dashboard CSRF/local-host tests and monitoring outage behavior. No live repair or induced fault was run.
- Automatic approval review rejected a proposed `netrevive-repair` group with `read,write,api,rest-api` on CHR: “finish it” did not specifically authorize persistent write privileges. The command did not run. A more concrete plain-English approval request is pending. VMware, physical network, and other VMs were not changed.
- Added architecture, demo and viva notes. **Next:** on specific approval, create only the scoped recovery account and run one-at-a-time reversible fault tests with readback. Otherwise report live repair as unverified; keep automatic recovery off.

## 2026-12-15 — Source-restricted recovery account and four live repairs

- Student specifically approved a repair login on only NetRevive-Router and one-at-a-time reversible tests for the four project settings. Created custom `netrevive-repair` group with `read,write,api,rest-api`; all other policies including reboot, policy, sensitive and WinBox are disabled. Created `netrevive-recovery` user restricted to `192.168.56.1/32`.
- The first PowerShell RNG approach used a method unavailable in this PowerShell runtime. It appended a blank recovery password line and triggered RouterOS's interactive password prompt. A first disable command was consumed by that prompt; a second disable reached the RouterOS prompt and readback showed the `X` disabled flag. Generated a 32-character password with Python `secrets`, saved it only in ignored `.env`, set it on the disabled user, and then enabled the user. Final host-only REST login and selected user/group readbacks verified enabled state, source restriction and policy list. No password was printed or added to project files.
- Created `netrevive.live_demo`, which refuses a router not matching approved baseline #2, targets only the fixed four records, sets manual mode temporarily, injects one fault, calls the real monitor and recovery path, and uses a `finally` rollback/readback before restoring monitor-only mode. With student approval, ran `nat_disabled`, `dhcp_disabled`, `client_dns_changed`, and `client_lan_disabled` separately. Each yielded one fault incident and configuration-verified repair. Final RouterOS selected resources matched baseline #2 after each case.
- Database readback: incidents #1–#4 all resolved, one attempt each, `config_verified=1`, `client_verified=NULL`, durations 27, 30, 33, and 145 ms; four passing configuration verification rows. Final live reachability available, configuration healthy, automation `monitor_only`, pause/emergency stop false. Both REST passwords absent from SQLite bytes. Management ping before and after the ether2 fault passed 2/2 each. Configured `www` and WinBox service rows still restricted to `192.168.56.0/24`; extra rows were dynamic active host-only sessions.
- Dashboard `http://127.0.0.1:5000/api/status` showed healthy configuration, four incidents, average verified configuration recovery 58.75 ms, and monitor-only mode. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 34/34. Ubuntu client is at its login prompt, so no current independent client diagnostic was run; do not report end-to-end recovery from these tests. Automatic recovery was never enabled.
- Exercised the live Flask POST controls with its session request token: manual mode, pause true, emergency stop true, then restored emergency false, pause false, mode monitor only. Did not trigger a repair while these controls were set. Scanned 27 Git-tracked files and ignored SQLite for both REST passwords; zero matches. `git check-ignore` confirmed `.env`, SQLite and dashboard screenshots are excluded.
- **Next:** obtain a private Ubuntu client console login and run independent lease/gateway/internet-IP/DNS diagnostics, then record results and complete remaining safety/failure testing before considering automatic mode.

## 2026-12-15 — Ubuntu account recovery and post-repair client checks

- Student explicitly approved resetting the Ubuntu `netrevive` password and asked to receive the new password in chat. Booted only NetRevive-Client from the checksum-verified Ubuntu Server ISO, opened the live installer shell, confirmed `/dev/sda2` was the installed ext4 root with `/home/netrevive`, mounted it, and ran `sudo chroot /mnt passwd netrevive`. Console readback said `passwd: password updated successfully`. Unmounted, powered off at the media-removal prompt, confirmed ISO ejected, and booted from the installed VDI. Login with the new password succeeded. The password is absent from project files and screenshots.
- At the client shell, `ip -br address show enp0s3` reported UP `10.77.20.200/24`, and `ip route` showed default via `10.77.20.1`. `ping -c 3 10.77.20.1` and `ping -c 3 1.1.1.1` each passed 3/3 with 0% loss; `getent ahostsv4 example.com` returned IPv4 results. This separately verifies current client connectivity after the four configuration repairs. It does not change the existing incidents' null `client_verified` fields.
- `VBoxManage` could see the user's running VM only with targeted unsandboxed access; ordinary sandboxed CLI reported an empty registry or powered-off machine. VMware and physical network settings remained untouched.
- Final checks in the user's Windows session: `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 36/36; `& '.\.venv\Scripts\python.exe' -m netrevive.monitor` reported CHR available, configuration healthy, no open incident, client not measured by the app, and no repair attempted. Dashboard `/api/status` reported 12/12 configuration checks true, four resolved incidents and `monitor_only`. `git diff --check` found no whitespace errors.
- **Next:** add current independent client diagnostics to the app and verification records; then test failure/control boundaries before any automatic recovery decision. Keep mode `monitor_only`.

## 2026-12-15 — Time-limited Ubuntu client report in dashboard

- Added fixed `netrevive.client_diagnostics` checks for Ubuntu `enp0s3` IPv4, default gateway, two gateway pings, two external IP pings, and IPv4 DNS lookup. Added bounded command timeouts and a strict report schema. The dashboard computes health from all checks, never a lease alone, and rejects stale or unexpected fields. A new `client_checks` SQLite table stores nonsecret reports; current status becomes stale after two minutes.
- Added a localhost CSRF-protected client report import endpoint and dashboard diagnostics section. This is operator import, not continuous guest telemetry or incident verification. No RouterOS command or property is accepted in a client report.
- Ran the probe transiently through the logged-in Ubuntu console; first live report at 15:51:25 UTC showed address `10.77.20.200`, gateway `10.77.20.1`, gateway ping=true, internet ping=true, DNS=true. Imported it through the live dashboard endpoint; API showed client healthy, CHR reachable/configuration healthy, `monitor_only`. Later API read showed client stale and router/configuration still healthy.
- Packaged repeatable `scripts/run-client-probe.ps1` and `scripts/send-console.ps1`. Re-ran it on the real Ubuntu VM; screenshot in ignored `lab-assets/client-diagnostic.png` showed a fresh report at 15:56:16 UTC with the same passing fields. Imported that report; dashboard API again showed client healthy. The script sent a compressed probe to the console without installing a file or changing guest networking. No password appeared in script, report or screenshot.
- `& '.\.venv\Scripts\python.exe' -m pytest -q` passed the new constructed-response validation and dashboard import cases before the final run. A Chrome headless visual attempt failed because its GPU process would not start; the dashboard HTTP/API path was tested directly. No router setting, VMware VM, or physical network was changed.
- **Next:** tie one new post-repair client report to that repair's incident, then validate additional failure/control paths. Automatic mode remains off.

## 2026-12-15 — First repair with client verification

- Added an explicit local dashboard action to link one fresh Ubuntu report to one configuration-verified incident. The guard rejects nonexistent/unresolved/already verified incidents, a stale report, a report measured before repair, and a report more than ten minutes after repair. A degraded report records client verification failure rather than changing router configuration success. Constructed-response tests passed these paths after correcting a test timestamp that had aged past the two-minute freshness limit.
- Repeated only the previously approved managed NAT fault with `& '.\.venv\Scripts\python.exe' -m netrevive.live_demo nat_disabled --confirm TEST-ISOLATED-CHR`. Live output: one new incident #5, repair configuration verified, final selected resources match baseline #2, mode restored to `monitor_only`.
- Ran `& '.\scripts\run-client-probe.ps1'` at the already authenticated Ubuntu shell. Ignored screenshot showed the fresh 2026-12-15 16:02:53 UTC report: address `10.77.20.200`, gateway `10.77.20.1`, gateway ping=true, internet ping=true, DNS=true. Imported it through localhost dashboard API and selected incident #5. API readback: `config_verified=1`, `client_verified=1`, client healthy, CHR reachable/configuration healthy, `monitor_only`. Incidents #1–#4 were not changed.
- Unified the dashboard service and command-line monitor with the same client freshness calculation. Final `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 41/41; final `-m netrevive.monitor` reported CHR available, configuration healthy, zero open incidents, client stale after its two-minute window, and no repair attempted. Dashboard HTTP returned 200 with the diagnostics form; API still showed incident #5 configuration/client verified and `monitor_only`. `git diff --check` found no whitespace errors. A scan of project source/docs for the known Ubuntu/admin password fragments found no matches.
- Added a one-report-per-incident reservation in SQLite so the same client result cannot verify multiple repairs. Existing live report #3 was backfilled to incident #5 by the schema migration; readback confirmed that link and incident #5's two verification flags. Repeated tests passed 41/41 and the live monitor remained healthy/stale-client/monitor-only.
- **Next:** live failure/control validation and final academic packaging. Do not enable automatic mode yet.


## 2026-12-15 - Logo-led dashboard redesign

- Inspected the student's 2172x724 PNG logo and used its near-white, navy, and burgundy palette. Reviewed Cloudflare's task grouping, Stripe's contextual dashboard guidance, IBM Carbon status indicators, and WCAG 2.2 contrast/color guidance; recorded sources and colors in DASHBOARD_DESIGN.md.
- Replaced the old dark template and CSS with a light responsive operations layout. Reworked only client-side rendering in app.js; preserved API URLs, CSRF token, five-second polling, recovery controls, and manual repair action. Copied the original logo into static assets without altering the root file.
- Restarted only netrevive.dashboard. The page, logo, CSS, and JS returned HTTP 200. The API reported router available, configuration healthy, five incidents, and monitor_only. Headless Chrome screenshots at 1440px and 500px were visually inspected and remain ignored in lab-assets.
- The existing Pytest suite passed 41/41. Every JavaScript element ID was found in the new template. No router or VM settings changed.
- **Next:** live failure/control validation and final academic packaging; keep automatic recovery off.

## 2026-12-15 - Critical simplification audit

- Read permanent documentation and inspected the current frontend, dashboard routes, REST client, detection, recovery, SQLite schema, client diagnostics, scripts, and tests.
- Classified the feature set and traced dependencies in SIMPLIFICATION_REVIEW.md. Found the core real-router engineering valuable but the dashboard and client report workflow too complex for the intended viva. Noted that automatic recovery is coded but has not been live demonstrated; all four real CHR fault tests used manual recovery.
- Ran the existing Pytest suite: 41/41 passed. Read-only dashboard API reported router available, configuration healthy, client stale, baseline #2, five incidents, monitor_only, pause false, emergency stop false.
- No functionality, router setting, VM, database, or dashboard control was changed.
- **Next:** wait for student approval of presentation simplification; validate automatic recovery safely before the final demo.

## 2026-12-15 - Approved dashboard simplification

- Reorganized only the frontend template, CSS and JavaScript into Overview, Incidents, Configurations and Diagnostics. Kept the original logo, live API endpoints, CSRF token, five-second display polling, four managed settings, topology, snapshots, router metrics, incident history/statistics, manual and automatic controls, emergency stop and Ubuntu report workflow. Moved detailed incident IDs, manual controls, JSON import and network addresses behind expandable UI.
- Applied progressive disclosure, clear status feedback, text-plus-color labels and expandable records using the sources recorded in DASHBOARD_DESIGN.md. Added DASHBOARD_OPERATING_GUIDE.md and updated README/DEMO_GUIDE for students.
- Ran `& '.\.venv\Scripts\python.exe' -m pytest -q`: 41 passed in 4.06 seconds. Ran `git diff --check`: no whitespace errors. Checked all 25 JavaScript `byId` references against HTML IDs: none missing. Read-only localhost checks: page HTTP 200, four sections and logo; API router available, configuration healthy, client stale, baseline #2, five incidents, mode `monitor_only`, pause false, emergency stop false.
- Visually inspected headless Chrome desktop and 500px screenshots with real status. Interactive browser automation was unavailable, so a full click-through is still open. No backend code, database schema, VM, router setting, physical network or recovery mode changed. No live automatic repair was performed.
- **Next:** obtain explicit student approval for controlled, isolated one-at-a-time automatic recovery fault tests with rollback; return to `monitor_only` and record real outcomes.

## 2026-12-15 - Four live automatic repairs

- After specific student approval, added `netrevive.auto_demo` with exact management URL, approved baseline #2, writer allowlist and safe-control preconditions; automatic-mode wait; and mode restoration, fallback rollback and baseline readback in `finally`. The running dashboard monitor was confirmed active by a changing poll timestamp. The harness did not call manual repair.
- Ran `& '.\.venv\Scripts\python.exe' -m netrevive.auto_demo <fault> --confirm TEST-ISOLATED-CHR-AUTO` separately for NAT, DHCP, DNS offer and client LAN. Real incidents #6–#9 each have `action` beginning `automatic:`, one attempt, `config_verified=1`, resolved status and durations 66/44/41/176 ms. Final exact baseline check passed after each; mode returned to `monitor_only` after each. Management ping before/after the LAN fault passed.
- Ran `& '.\scripts\run-client-probe.ps1'` at the already authenticated Ubuntu shell. The ignored screenshot showed fresh 2026-12-15 17:32:52 UTC result: address `10.77.20.200`, gateway `10.77.20.1`, gateway ping=true, internet ping=true, DNS=true. Imported it through the local CSRF-protected dashboard endpoint and linked only to incident #9; API and SQLite readback showed `client_verified=1` there, null for #6–#8.
- Final `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 41/41; `& '.\.venv\Scripts\python.exe' -m netrevive.monitor` reported router available, configuration healthy, zero open incidents, client healthy at that time and no repair attempted. API confirmed baseline #2, `monitor_only`, pause false and emergency stop false. No WAN, management, VMware or physical network change; no credential written to source/docs.
- **Next:** rehearse the user-facing WinBox path for one fault and validate remaining live failure/control boundaries. The four controlled injections used isolated REST, while the automatic monitor/recovery path was genuine.

## 2026-12-16 - Windows restart and timeout rollback

- Booted the router, resumed the saved Ubuntu session and restarted Flask on localhost. The initial hidden process exited in Flask's banner output when only stderr was redirected. Redirecting both stdout and stderr worked. The dashboard returned HTTP 200 and read back baseline #2, healthy router configuration, zero faults and nine existing incidents.
- Checked Ubuntu address and default route, ran two pings each to the gateway and external IP, and resolved `example.com`. Both pings returned two replies and DNS returned IPv4 records. WinBox TCP 8291 responded. The Windows computer-use helper could not connect to its native pipe, so the student signed in directly.
- Corrected the automatic demo harness to check rollback after a timed-out write. The new mocked test simulates a router applying the change before the response is lost. Another constructed-response test verified the cap stops a fourth attempt after three failed readbacks. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 43 tests. Added the restart procedure and refined the viva sequence in the setup and demo guides.
- Opened a three-minute supervised automatic-mode window for the student to introduce the single managed NAT fault in WinBox. It expired without a new incident. Baseline #2 remained healthy, and the final API check showed Monitor only, nine incidents and zero faults. A control POST without a request token was rejected with HTTP 403. Next, run a fresh supervised window when the student's WinBox Terminal is ready.

## 2026-12-16 - Repeat automatic NAT demonstration

- Opened a supervised automatic-mode window using the local dashboard and its confirmation phrase. The student asked the assistant to introduce the fault. Because WinBox native control was unavailable, verified the healthy lab baseline and used the fixed allowlisted NAT record over the host-only REST connection. The monitor automatically repaired it in one attempt. #10 resolved with router readback verified and 63 ms recorded for write plus readback.
- Ran `& '.\scripts\run-client-probe.ps1'`. The fresh Ubuntu report at 04:36:29 UTC passed expected address, gateway, gateway ping, external IP ping and DNS. Imported it through the local dashboard and linked it to incident #10. Live API confirmed #10 configuration and client verification, router healthy on baseline #2, zero faults and Monitor only. A request without the automatic confirmation returned HTTP 400.
- Updated README startup, architecture flow and setup notes for a separate installation. **Next:** perform the WinBox operator path in an authorized rehearsal and complete remaining live failure tests.

## 2026-12-16 - Outage, independent recovery and blocked writes

- Fixed the scheduler so cooldown, attempt exhaustion and already-resolved faults do not stop it from considering the next fault. Each automatic poll still attempts at most one write. Restarted only the local Flask dashboard. Authenticated manual recovery calls returned HTTP 409 in Emergency Stop, Pause and Monitor only. The healthy lab recorded no new incident during those checks.
- With explicit approval used `VBoxManage controlvm NetRevive-Router pause` and `resume`. The dashboard showed router unavailable and configuration unknown with no inferred fault or new incident, then returned to available and healthy on baseline #2.
- Induced the approved DNS and NAT faults together on the lab router. Both were observed with zero attempts while Emergency Stop was active and again while Pause was active. After clearing the controls, the live monitor repaired #11 DNS (45 ms) and #12 NAT (60 ms) on different polls, with one attempt and verified readback each. Restored Monitor only and verified the full baseline.
- From Ubuntu at 04:44:01 UTC, observed the expected address and default route, two successful gateway and external-IP pings each, and IPv4 results for `example.com`. This was a shared post-repair check. `& '.\.venv\Scripts\python.exe' -m pytest -q` passed 46 tests including a simulated missing readback during a repair. Browser host unavailable for the interactive dashboard walkthrough.
- **Next:** rehearse the exact WinBox operator path and verify the setup on a separate installation.

## 2026-12-16 - Clean source and dependency check

- Exported tracked source at `ff1228d` with `git archive`. Confirmed the export excluded local credentials, the SQLite database and the existing virtual environment. Created a fresh Python 3.12 virtual environment, installed the pinned requirements, ran `python -m pip check`, and ran `python -m pytest -q`. No broken requirements and 46 tests passed.
- Served the clean dashboard over a separate loopback port and verified HTTP 200 for the dashboard, JS, CSS and logo. Fresh SQLite state defaulted to Monitor only and no approved baseline. Against the current CHR, the read-only probe worked and candidate #1 passed all 12 checks without being approved. Reusing the existing approval for snapshot #2 in the test database enabled a live healthy monitor read. The production database was opened read-only for that copy. The local test listener was then closed.
- Updated the setup guide with the exact baseline approval command and the limits of the check. The computer-use native pipe returned an error. **Next:** complete the WinBox operator rehearsal. The current app was reinstalled successfully, while independent VM provisioning remains untested.

## 2026-12-16 - Student rehearses automatic NAT recovery

- Read the live dashboard API and verified incident #13 was resolved automatically with verified configuration readback. The student confirmed their Ubuntu checks followed the fault. Their screenshot showed 3/3 gateway and external-IP replies, zero packet loss and successful IPv4 DNS resolution. This was console evidence rather than an imported report.
- Switched the dashboard back to Monitor only via its local control endpoint and verified healthy baseline #2 with zero active faults.

## Recovery activity on Overview - 2026-12-19

Promoted the existing activity panel to the top of Overview using the static JavaScript and CSS. Chrome confirmed incident #14 on the running localhost dashboard. Seven constructed UI cases passed, node --check passed, and python -m pytest -q tests passed all 46 tests. Unscoped pytest collected duplicate tests from the old fresh-install export. Validation used read-only dashboard requests and existing incident evidence.

## Incident details during refresh - 2026-12-19

Fixed the incident table redraw that closed open rows each poll. node --check netrevive/static/app.js and git diff --check passed. A headless Chrome fixture with constructed status responses passed scheduled refresh, insertion, verified-result update, keyboard focus and manual-close checks. The running localhost server served the revised script.

## Private source backup - 2026-12-19
Prepared the private GitHub backup and updated README.md. Verified the authenticated repository visibility before upload, checked 51 working files and 200 historical blobs against local RouterOS passwords and common secret signatures, and ran python -m pytest -q tests (46 passed).
