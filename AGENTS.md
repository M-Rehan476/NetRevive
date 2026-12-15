# NetRevive agent instructions

NetRevive is an undergraduate SNA project: a real, local, rule based network monitor and controlled self healing system for MikroTik CHR RouterOS v7. Follow [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for requirements and [DECISIONS.md](DECISIONS.md) for approved choices. Use VirtualBox, Ubuntu Server, Python, Flask, Requests, sqlite3, python-dotenv, HTML/CSS/vanilla JS, RouterOS REST, Pytest, and Git. Do not substitute a simulator or add major technology without the student's approval.

## Every session

1. Read this file, PROJECT_CONTEXT.md, PROJECT_STATUS.md, HANDOVER.md, and relevant PROJECT_PLAN.md sections. Consult ENVIRONMENT.md, SETUP_GUIDE.md, and DECISIONS.md as needed.
2. Inspect relevant source before editing. Verify important claims that may be stale. Continue from the documented next action and avoid repeating completed work.

## Development rules

- Keep changes incremental, readable, and suitable for a fifth semester viva. Preserve working behavior, test meaningful components, and explain important choices in plain English.
- Use real router responses for operational claims. Distinguish configuration health, router reachability, and client connectivity. Label mocked tests clearly. Never turn API failure into an inferred configuration fault.
- Keep credentials in local `.env`, never source control, logs, snapshots, or examples. Bind dashboard to localhost initially. Never expose RouterOS REST publicly. Prefer verified HTTPS; HTTP is allowed only temporarily on isolated host-only management networking.
- Change only named approved resources and properties. Never automatically change WAN or management interfaces, capture an unhealthy baseline, accept arbitrary router commands from the browser, or enable automatic recovery by default. Bound retries, deduplicate incidents, and apply cooldowns.
- Do not modify the physical network, firewall, unrelated VMs, or personal files without explaining the action and obtaining approval. Obtain approval before system installs, virtual network changes, or changes to existing VMs.
- VirtualBox is explicitly retained even though VMware is installed; leave VMware and its VMs untouched. Guide setup one verified stage at a time, automate safe checks, and distinguish virtual disk capacity from physical space consumed.
- Do not silently remove scope, report assumptions as facts, or change approved architecture without a justified proposal and approval.

## Handover

At the end of each meaningful session, update PROJECT_STATUS.md, PROJECT_PLAN.md, HANDOVER.md, and DEVELOPMENT_LOG.md. Update ENVIRONMENT.md, SETUP_GUIDE.md, and DECISIONS.md when their facts or instructions change. Record actual test commands and outcomes, blockers, and one exact next action. Documentation is a deliverable.
