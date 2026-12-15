# NetRevive

Automated Network Fault Detection and Self-Healing System for a fifth semester System and Network Administration project at Air University, Islamabad.

**Current state:** the isolated two-VM lab is running and tested. A Windows Python read-only RouterOS REST probe works against the real CHR. SQLite stores a sanitized live snapshot candidate, but no baseline has been approved. Read-only fault detection and incident tracking are coded and tested with constructed responses; the live monitor stops until baseline approval. Automatic recovery and the dashboard are future phases; the current tools do not repair anything.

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
& '.\.venv\Scripts\python.exe' -m pytest -q
```

The probe reads identity, resource usage, interfaces, addresses, DHCP, DNS, NAT and routes from RouterOS REST. It prints a compact summary without credentials. The capture saves only named, nonsecret configuration fields into an ignored local `netrevive.sqlite3` database and prints configuration checks. It does not test client connectivity or approve a baseline. The monitor command refuses detection while the baseline is unapproved; after approval it will make one read-only comparison and record deduplicated observation incidents, without repairs or client tests. See [BASELINE_REVIEW.md](BASELINE_REVIEW.md) for the current candidate. `.env` contains the local dedicated account and is ignored by Git; `.env.example` describes the required fields. The Python environment uses the pinned [requirements.txt](requirements.txt). Recreate it on another Windows machine with `python -m venv .venv` and `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` after following [SETUP_GUIDE.md](SETUP_GUIDE.md).

## Planned application

NetRevive will compare four managed properties with an explicitly approved healthy baseline: DHCP server enabled state, client DNS offer, designated NAT rule enabled state, and client LAN interface enabled state. Recovery will be narrow, verified, logged in SQLite, and off by default. Flask with HTML/CSS/vanilla JavaScript will present real router and incident data on localhost. No cloud database or simulated operational data is required.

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
