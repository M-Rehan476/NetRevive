# NetRevive

Automated Network Fault Detection and Self-Healing System for a fifth semester System and Network Administration project at Air University, Islamabad.

**Current state:** the isolated two-VM lab is running. SQLite snapshot #2 is the explicitly approved healthy baseline. The localhost Flask dashboard continuously reads the real CHR and displays live status, managed services, snapshots, and incidents. Each of the four named faults was separately induced on the real CHR, detected, repaired and verified by readback. A fifth NAT repair also has a fresh Ubuntu client check recorded against its incident. Automatic recovery remains off.

## Verified lab

| Component | Address or role |
| --- | --- |
| Windows host | VirtualBox host-only management `192.168.56.1/24` |
| MikroTik CHR 7.24.8 | ether1 NAT WAN; ether2 `NetRevive-LAN` at `10.77.20.1/24`; ether3 management `192.168.56.10/24` |
| Ubuntu Server 24.04.5 | Internal `NetRevive-LAN` only; DHCP lease `10.77.20.200/24` at last test |
| RouterOS REST | HTTP temporarily confined to host-only management, with a dedicated read-only account in local `.env` |

The Ubuntu client obtained a CHR DHCP lease, pinged its gateway and `1.1.1.1` through a source-scoped NAT rule, and resolved `example.com`. The Windows host retained independent management access. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for exact checks and limits.

## Run the current probe

From **Windows PowerShell** in this project directory, after both VirtualBox VMs are running:

```powershell
& '.\.venv\Scripts\python.exe' -m netrevive.probe
& '.\.venv\Scripts\python.exe' -m netrevive.capture
& '.\.venv\Scripts\python.exe' -m netrevive.monitor
& '.\.venv\Scripts\python.exe' -m netrevive.dashboard
& '.\.venv\Scripts\python.exe' -m pytest -q
```

Open `http://127.0.0.1:5000/` after starting the dashboard. Its four sections are Overview, Incidents, Configurations and Diagnostics; [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md) explains each section and control. The probe reads fixed REST menus and prints a compact summary without credentials. The capture saves only named, nonsecret configuration fields into ignored `netrevive.sqlite3`; capture alone never approves a baseline. The monitor compares against approved snapshot #2 and records deduplicated observation incidents. The dashboard reports router reachability, selected configuration health, and client connectivity separately. A fixed Ubuntu console probe produces a report that can be imported into the local dashboard; the label turns stale after two minutes. A DHCP lease alone is never proof of working connectivity. See [ARCHITECTURE.md](ARCHITECTURE.md), [DEMO_GUIDE.md](DEMO_GUIDE.md), and [BASELINE_REVIEW.md](BASELINE_REVIEW.md). `.env` contains local credentials and is ignored by Git; `.env.example` describes the fields. Recreate the Python environment with `python -m venv .venv` and `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` after following [SETUP_GUIDE.md](SETUP_GUIDE.md).

## Planned application

NetRevive compares four managed properties with the approved baseline: DHCP server enabled state, client DNS offer, designated NAT rule enabled state, and client LAN interface enabled state. Recovery restricts writes to these four properties, rechecks before PATCH, verifies readback, and records attempts in SQLite. A separate source-restricted RouterOS write identity was specifically approved and installed for the project; all four manual repairs passed live tests. The Flask dashboard presents real router and incident data on localhost. No cloud database or simulated operational data is used.

## Project records

- [AGENTS.md](AGENTS.md): permanent agent instructions
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md): requirements and security boundaries
- [PROJECT_PLAN.md](PROJECT_PLAN.md): phases and completion gates
- [PROJECT_STATUS.md](PROJECT_STATUS.md): verified progress and next task
- [ENVIRONMENT.md](ENVIRONMENT.md): host and VM inventory
- [SETUP_GUIDE.md](SETUP_GUIDE.md): installation and lab reproduction
- [DECISIONS.md](DECISIONS.md): technical choices
- [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md): chronological actions and tests
- [HANDOVER.md](HANDOVER.md): resumption guide
- [ARCHITECTURE.md](ARCHITECTURE.md): system and safety design
- [DEMO_GUIDE.md](DEMO_GUIDE.md): live demonstration sequence and rollback plan
- [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md): beginner guide to the four dashboard sections and controls
- [VIVA_GUIDE.md](VIVA_GUIDE.md): short explanation and likely teacher questions


## Dashboard design

The dashboard uses the student's NetRevive logo and a light, responsive operations layout. See DASHBOARD_DESIGN.md for palette, research sources, and interface rationale.
