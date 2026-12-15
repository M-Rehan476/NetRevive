# NetRevive viva guide

## A two-minute explanation

“NetRevive is a rule-based network monitor and controlled self-healing project. It runs on Windows and reads a real MikroTik CHR virtual router through RouterOS REST. The router has three separate links: VirtualBox NAT for WAN, an internal LAN for the Ubuntu client, and a host-only management link for NetRevive. We first tested the healthy lab, reviewed four exact settings, and approved them as baseline snapshot #2 in SQLite. The monitor compares current live values with that baseline, creates deduplicated incidents, and shows the result in a localhost Flask dashboard. Repair is limited to one approved property at a time, requires a separate account and safety checks, and is verified by reading the router again. Automatic repair is off by default.”

## Questions you may be asked

**Is this an AI system?** No. The running system uses fixed rules and an approved baseline. AI assisted development, but no AI API decides or performs repairs.

**Why use CHR instead of a simulator?** CHR is a real RouterOS v7 guest, so the project reads actual REST responses and changes actual virtual router configuration. Ubuntu is a separate client on the isolated LAN.

**Why three router network adapters?** Ether1 is WAN through VirtualBox NAT, ether2 is the client LAN, and ether3 is host-only management. This lets us reach and repair the router even if ether2 is disabled. We confirmed roles by matching MAC addresses.

**What is the baseline?** Snapshot #2 in SQLite is the approved healthy selection of named DHCP, DNS offer, NAT, and LAN records. The first snapshot was only a candidate; it became authoritative only after explicit review and a fresh matching capture.

**What are the four supported faults?** The designated DHCP server disabled, the client DNS offer changed, the designated NAT rule disabled, or the client LAN interface disabled. Missing records, changed identities, and unrelated settings are blockers rather than automatic repair targets.

**What happens if the router is unreachable?** The dashboard says reachability unavailable and configuration unknown. It does not guess that DHCP or NAT is broken, and it does not close incidents from a failed read.

**Why is a DHCP lease not proof that the client works?** A lease can remain after DHCP is disabled. DNS caches and existing NAT connections can also survive a configuration fault. End-to-end client diagnostics must be measured separately from router configuration.

**How do you prevent a repair loop?** Recovery checks current settings and guardrails again, requires the right mode, obeys pause and emergency stop, permits at most three attempts per incident, and applies a 60-second cooldown. It then reads back the property and records the result.

**How do you protect credentials and the dashboard?** Credentials are only in ignored `.env`, not source, snapshots, screenshots, or logs. REST is restricted to the host-only management link. The Flask dashboard binds to `127.0.0.1`, uses a request token for control POSTs, and does not accept arbitrary router commands.

**What is verified live right now?** The two-VM network, REST probe, approved baseline #2, and the Flask dashboard's healthy live CHR status. Each of the four faults was induced separately on the real CHR, detected, repaired and verified by a new router read; incidents #1–#4 show that evidence. Independent Ubuntu checks after all repairs confirmed a DHCP address and route, gateway and external-IP replies, and DNS resolution. The dashboard does not ingest those client checks, so it still labels client connectivity `not_measured`; each incident's client-verification field remains unknown. Automatic recovery has not been live tested.
