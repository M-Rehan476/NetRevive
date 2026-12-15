# Technical decisions

| Decision | Status | Reason and limits |
| --- | --- | --- |
| VirtualBox, CHR RouterOS v7 and Ubuntu Server on one Windows host | Approved and verified, 2026-12-15 | Real two-VM isolated lab consistent with coursework. VMware and its VMs remain unchanged. |
| RouterOS REST via Python Requests | Approved and read-only probe verified | Direct live router API. HTTP Basic is temporary on isolated host-only management; certificate-validated HTTPS is needed before broader access. |
| SQLite via built-in `sqlite3` | Implemented for snapshots and observation incidents | Local, simple and portable; no cloud database or ORM. Existing Phase 5 databases migrate incident observation timestamps in place. |
| Flask with HTML/CSS/vanilla JavaScript | Approved, pending implementation | Manageable for viva. Bind to localhost and protect state-changing endpoints. |
| Four named configuration faults | Read-only detection implemented, baseline pending | Disabled designated DHCP, incorrect client DNS offer, disabled managed NAT rule, disabled client LAN interface. No universal fault claim. Missing resources and unrelated changes block repair classification. |
| Read-only incident lifecycle | Implemented, live fault test pending | One open observation per named fault and resource ID; repeated reads refresh it, and only a complete pass can resolve it. Blocked reads and RouterOS errors leave incidents unchanged. Recovery fields remain empty until actual repair work exists. |
| NAT WAN, internal client LAN, separate host-only management | Configured and verified | Interface roles were matched by MAC before changes. Management remained reachable after LAN activation. |
| Monitor-only default; automatic recovery opt-in | Approved, pending implementation | Define emergency stop, cooldown, retry bounds and persistence before enabling any repair. |
| Lean Ubuntu Server client on a dynamic VDI | Verified | The former 30 GiB free-space target was withdrawn. VDI has 12 GiB virtual capacity and occupied 2.991 GiB on D: after installation; D: retained 13.27 GiB free. |
| Ubuntu client uses 1 vCPU | Verified lab adjustment | Installer stalled at driver loading with 2 vCPUs under the active Windows hypervisor. One vCPU booted, installed and ran client tests. Host security settings stayed intact. |
| Isolated client LAN `10.77.20.0/24` | Configured and verified | CHR ether2 is `.1`; DHCP pool `.100-.200`, Ubuntu lease `.200`, DNS offer `1.1.1.1`; source-scoped NAT exits ether1 only. |
| Client DNS baseline candidate | Working value, not approved baseline | DHCP offers `1.1.1.1` directly; RouterOS DNS relay is not enabled. The DHCP network DNS option is the meaningful configuration fault target. Existing leases/caches can delay client evidence. |
| Read-only REST account | Implemented for isolated development | `netrevive-monitor` has only `read,api,rest-api` policies, source limited to `192.168.56.1/32`. CHR `www` is host-only restricted, with only plain REST enabled. Write-scoped recovery account deferred. |
| SQLite snapshot and baseline approval | Candidate implemented, approval pending | Store only whitelisted nonsecret managed fields and guardrail identities. Capture can record history without making it authoritative; the approved baseline pointer stays empty until the student unambiguously approves the exact healthy candidate. Automatic approval review rejected promotion based on “ok continue” as ambiguous. Automation stays monitor only. |
| Optional physical client or Tailscale | Approved optional scope | Core works on one laptop. A routed VPN cannot prove DHCP on a physical LAN. |
