# Baseline candidate for review

Captured from the live CHR REST API on 2026-12-15 at 14:20 UTC. Local SQLite snapshot **#1**; all 12 configuration checks passed. This is a **candidate**, not the approved baseline. The local database is ignored by Git; this document contains no credentials.

| Managed fault | Selected RouterOS record | Expected healthy setting |
| --- | --- | --- |
| DHCP disabled | `netrevive-dhcp`, `.id=*1`, on `ether2` | `disabled=false`, pool `netrevive-pool` |
| Client DNS changed | DHCP network `10.77.20.0/24`, `.id=*1` | `dns-server=1.1.1.1`, gateway `10.77.20.1` |
| NAT disabled | Rule comment `netrevive-managed-nat`, `.id=*1` | `disabled=false`, `srcnat` masquerade for `10.77.20.0/24` out `ether1` |
| Client LAN disabled | `ether2`, `.id=*3`, MAC `08:00:27:7F:E7:DF` | `disabled=false`, address `10.77.20.1/24` |

Guardrails recorded for identity checks: WAN `ether1` MAC `08:00:27:AE:B8:98`; management `ether3` MAC `08:00:27:F8:E5:55` and address `192.168.56.10/24`. Automatic recovery must never change WAN or management. IDs are observations from this CHR instance and should be rechecked before any later repair.

**What the checks prove:** the captured configuration matches the verified lab layout. Earlier live Ubuntu tests confirmed DHCP lease, gateway ping, external IP ping and DNS resolution. This capture itself did not run client tests, and leases or DNS caches can outlast a configuration change.

**Approval boundary:** [AGENTS.md](AGENTS.md) and the project plan require explicit student approval before promoting a healthy snapshot to the baseline. A subsequent live REST check matched every selected value in this candidate (12/12 checks), and independent Windows management ping passed 4/4. The phrase “ok continue” was judged ambiguous by automatic approval review, so a proposed promotion command was rejected before execution. No baseline row exists yet; automation mode is `monitor_only`, and emergency stop is available as a stored setting. A clear approval should be followed by another live recapture, comparison with this review, and promotion of only that latest healthy snapshot. Recovery credentials and automatic repair remain separate later work.
