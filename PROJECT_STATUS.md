# Project status — 2026-12-15

**Current phase:** Phase 5 baseline approval pending, with Phase 6 read-only detection and incident tracking started. The isolated VirtualBox lab runs CHR 7.24.8 and Ubuntu Server 24.04.5. No baseline is approved; recovery and dashboard work have not started.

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
- Phase 5 schema now has snapshots, a one-row approved baseline pointer, settings, incidents and verification tables. Initial settings are `monitor_only`, `paused=false`, `emergency_stop=false`. Live sanitized snapshot **#1** was captured at 2026-12-15 14:20 UTC and passed all 12 configuration checks. Managed IDs and values are in [BASELINE_REVIEW.md](BASELINE_REVIEW.md). SQLite has **zero** approved baseline rows and **zero** incidents. The database is 28,672 bytes and ignored by Git; a direct scan found no REST account password. Seven focused Pytest tests passed. This capture did not rerun Ubuntu connectivity tests.
- On 2026-12-15 a fresh read-only REST check again returned CHR 7.24.8 with 12/12 configuration checks passing. Every selected resource, router identity, and version matched candidate #1; there were no managed differences. Windows management ping succeeded 4/4. No new snapshot was saved.
- `netrevive/detection.py` classifies the four supported faults against an approved snapshot and blocks classification for changed identities, missing resources, unrelated settings, and WAN/management guardrail changes. `netrevive/monitor.py` is a single read-only pass; with no approved baseline it reports detection unavailable and makes no router call. A router outage is reported separately from a configuration fault. No repair action is implemented.
- `netrevive/incidents.py` now stores read-only fault observations in SQLite, deduplicates repeated detections, and resolves incidents only after a complete detection pass. Blocked detection and router outages cannot close incidents. Existing local Phase 5 database migrated to add `last_seen_at` and `resolved_at`; it still has snapshot #1, no baseline, zero incidents, and monitor-only settings. Twenty-one focused/mock Pytest tests pass. No router fault was induced in this stage.

## Pending

- Obtain unambiguous explicit approval for the exact healthy candidate and DNS offer `1.1.1.1` before baseline promotion. An attempted local SQLite promotion was blocked by automatic approval review because “ok continue” was ambiguous under AGENTS.md. The rejected command did not run; baseline remains empty. Recheck the live router immediately before any authorized promotion. RouterOS DNS relay is not enabled.
- Continue with controlled recovery, dashboard, and live fault tests in the planned stages after their prerequisites. Flask is not installed yet because dashboard work has not begun.
- Improve REST transport to certificate-validated HTTPS before any access beyond the isolated host-only link.

## Limits

- Router WAN, host management, and Ubuntu client LAN were tested separately. No automatic fault recovery exists yet. The current REST account cannot write; a separate scoped recovery account and explicit healthy baseline will be needed later.
- Ubuntu's VMSVGA boot log reported an unsupported vmwgfx hypervisor warning; the installed Server console and tested networking work. Do not change host security settings to address the warning.
- Python and Git work by direct path but are absent from this tool shell's PATH.

## Exact next action

Ask the student to explicitly approve or correct the four settings and DNS offer in [BASELINE_REVIEW.md](BASELINE_REVIEW.md). On approval, recapture live settings, verify they remain healthy and match candidate #1 and the WAN/management guardrails, then promote only that latest snapshot. Do not enable automatic recovery.
