# Approved NetRevive baseline

Originally captured from the live CHR REST API on 2026-12-15 at 14:20 UTC as candidate **#1**. After the student's explicit approval, a fresh live read at 14:48 UTC matched all selected values and passed all 12 configuration checks. That read is local SQLite snapshot **#2**, the approved baseline. The local database is ignored by Git; this document contains no credentials.

| Managed fault | Selected RouterOS record | Expected healthy setting |
| --- | --- | --- |
| DHCP disabled | `netrevive-dhcp`, `.id=*1`, on `ether2` | `disabled=false`, pool `netrevive-pool` |
| Client DNS changed | DHCP network `10.77.20.0/24`, `.id=*1` | `dns-server=1.1.1.1`, gateway `10.77.20.1` |
| NAT disabled | Rule comment `netrevive-managed-nat`, `.id=*1` | `disabled=false`, `srcnat` masquerade for `10.77.20.0/24` out `ether1` |
| Client LAN disabled | `ether2`, `.id=*3`, MAC `08:00:27:7F:E7:DF` | `disabled=false`, address `10.77.20.1/24` |

Guardrails recorded for identity checks: WAN `ether1` MAC `08:00:27:AE:B8:98`; management `ether3` MAC `08:00:27:F8:E5:55` and address `192.168.56.10/24`. Automatic recovery must never change WAN or management. IDs are observations from this CHR instance and should be rechecked before any later repair.

**What the checks prove:** the captured configuration matches the verified lab layout. Earlier live Ubuntu tests confirmed DHCP lease, gateway ping, external IP ping and DNS resolution. This capture itself did not run client tests, and leases or DNS caches can outlast a configuration change.

**Approval and limits:** The student explicitly approved the reviewed settings, including the DNS offer `1.1.1.1`, by replying “ok i approve” after the baseline approval request. A fresh live read matched candidate #1 and was promoted as approved snapshot #2 at 2026-12-15 14:48:38 UTC. Windows management ping passed 4/4. A subsequent live monitor pass reported router reachability and healthy selected configuration with zero incidents. It did not test current Ubuntu client connectivity. Automation mode remains `monitor_only`; recovery credentials and automatic repair are separate later work. Any replacement baseline still requires fresh explicit approval.
