# NetRevive — Automatic Network Fault Detection & Recovery

NetRevive is a fifth-semester System and Network Administration project at Air University, Islamabad. It monitors a MikroTik CHR virtual router, compares four settings with a saved healthy configuration, and can automatically repair an unexpected change. An Ubuntu client on the router's LAN provides an independent way to check whether the network works for a user.

**Example from the viva lab.** An operator disables the managed NAT rule in WinBox. NetRevive records the change. With Automatic recovery enabled, Python confirms the fault, restores that rule through RouterOS REST, and reads it back. The dashboard shows the result from SQLite. Incident #14 recorded a verified NAT repair in 197 ms, measured from the write through readback. Ubuntu gateway, internet and DNS checks are separate evidence.

| Managed setting | Approved repair |
| --- | --- |
| DHCP server | Re-enable the lab DHCP server so clients can obtain leases. |
| DNS offered by DHCP | Restore the approved resolver offered to clients. |
| Source NAT | Re-enable the designated rule for outbound client traffic. |
| Client LAN interface | Re-enable the client-facing port using the independent management connection. |

**What a clone gives you.** This repository contains the Python application, frontend, SQLite schema, tests, client scripts, and lab guides. Credentials, local incident history, the approved baseline database, and VirtualBox guest disks stay on the lab machine. On a new computer, follow the [setup guide](SETUP_GUIDE.md) to build the isolated lab, configure credentials, and approve a healthy baseline. A fresh database starts in Monitor only mode.

## Verified lab

| Component | Address or role |
| --- | --- |
| Windows host | VirtualBox host-only management `192.168.56.1/24` |
| MikroTik CHR 7.24.8 | ether1 NAT WAN; ether2 `NetRevive-LAN` at `10.77.20.1/24`; ether3 management `192.168.56.10/24` |
| Ubuntu Server 24.04.5 | Internal `NetRevive-LAN` only; DHCP lease `10.77.20.200/24` at last test |
| RouterOS REST | HTTP temporarily confined to host-only management, with a dedicated read-only account in local `.env` |

The Ubuntu client obtained a CHR DHCP lease, pinged its gateway and `1.1.1.1` through a source-scoped NAT rule, and resolved `example.com`. The Windows host retained independent management access. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for exact checks and limits.

## Run the dashboard

From **Windows PowerShell** in this project directory, after both VirtualBox VMs are running:

```powershell
& '.\.venv\Scripts\python.exe' -m netrevive.dashboard
```

Open `http://127.0.0.1:5000/`. Overview reports router reachability, configuration health, and Ubuntu connectivity separately. Incidents shows detection, repairs and verification. Configurations shows the approved baseline and snapshots. Diagnostics shows router metrics and accepts Ubuntu console reports, which become stale after two minutes. See [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md).

Run the tests from a separate PowerShell window with `& '.\.venv\Scripts\python.exe' -m pytest -q tests`. The tests use constructed router responses and temporary SQLite databases. The live tests and operator rehearsal steps are documented in [DEMO_GUIDE.md](DEMO_GUIDE.md).

To recreate the Python environment, run `python -m venv .venv` and `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. The local credentials belong in the ignored `.env` described by `.env.example`. A newly created router needs its interface identities, approved restore targets and baseline verified before recovery can be used. See [SETUP_GUIDE.md](SETUP_GUIDE.md).

## How it works

NetRevive compares four managed properties with the approved baseline: DHCP server enabled state, client DNS offer, designated NAT rule enabled state, and client LAN interface enabled state. Recovery restricts writes to these four properties, rechecks before PATCH, verifies readback, and records attempts in SQLite. A separate source-restricted RouterOS write identity was specifically approved and installed for the project; all four manual and automatic repairs passed separate live tests. The Flask dashboard presents real router and incident data on localhost. No cloud database or simulated operational data is used.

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
