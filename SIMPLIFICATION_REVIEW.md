# NetRevive simplification review

**Historical audit (before the approved redesign and automatic live tests).** The four-section dashboard was implemented later, and one-at-a-time automatic repairs now have real CHR evidence in [PROJECT_STATUS.md](PROJECT_STATUS.md). The findings below record what was true when this review was written.

## Scope and evidence

This document proposes changes; it applies none. I read the permanent project records, including instructions, context, plan, status, handover, decisions, environment, setup, architecture, baseline, demo/viva guides, development log, README, and design notes. I inspected the current HTML, CSS, JavaScript, Python modules, scripts, and tests. Git was clean at commit 79ddee9 before this document. The existing Pytest suite passed 41/41. A read-only GET of the running dashboard API reported router available, configuration healthy, client report stale, baseline #2, five historical incidents, mode monitor_only, pause false, and emergency stop false. Pytest uses constructed router responses and temporary databases; it is not a live automatic-recovery test.

## Verdict

The real two-VM lab and four-fault detection/recovery engine are a good undergraduate SNA project. **The dashboard is overbuilt for the viva.** It gives similar prominence to essential fault/recovery facts and optional CPU statistics, snapshot history, raw record IDs, several controls, a JSON paste form, manual incident linking, and average milliseconds. The main story is harder to see than it should be.

There is a more important gap: the desired WinBox fault -> automatic repair -> Ubuntu verification demo has **not** been proven live. Current mode is monitor_only. All four live CHR fault tests used manual recovery. Incident #5 also had an operator-imported Ubuntu report. Automatic behavior has constructed-response tests but still needs bounded live validation. No visual simplification should be presented as completion of that requirement.

## Classification key

Essential = required by the original four-fault goal. Useful = adds teaching or operator value but is not core. Internal = required for safety or evidence but unnecessary on the main page. Overcomplicated = current presentation/workflow costs more than it contributes. Optional = removable from the final UI or, after approval and regression checks, from code. **Hide** means preserve implementation and stored data while removing it from the primary screen. **Remove** is only a future proposal, not a change made here.

## Feature audit

| Feature and current purpose | Class | Recommendation | Dependency and effect if removed | Viva effect |
| --- | --- | --- | --- | --- |
| Real MikroTik CHR and Ubuntu client provide genuine router and end-to-end evidence. | Essential | **Keep** | Removing either defeats the original project. | Strong SNA demonstration. |
| Independent host-only management ether3 survives an ether2 client-LAN fault. | Essential | **Keep** | Recovery of a disabled LAN might otherwise lose access. | Simple topology explanation. |
| Separate read and repair REST accounts, restricted host-only source, fixed paths. | Essential | **Keep** | Combining privileges weakens security. | Relevant, defensible security question. |
| Localhost Flask binding, Host check, CSRF, ignored credentials. | Essential | **Keep** | Removal exposes controls or secrets. | Explain briefly, not as a main UI section. |
| Ten-second router polling. | Essential | **Keep** | Polling drives detection and automatic recovery. | Easy to explain. |
| Five-second browser status refresh. | Useful | **Keep unobtrusively** | It displays current state; removing it would require manual refresh but not stop monitoring. | No special explanation needed. |
| Four fixed rules for DHCP, DHCP DNS offer, NAT, and client LAN. | Essential | **Keep** | Removing a rule breaks requested scope. | Main viva material. |
| Approved healthy baseline pointer in SQLite. | Essential | **Keep** | Detection and recovery need trusted expected values. | Explain as known-good settings. |
| Snapshot capture and historical snapshot list. | Internal | **Hide history; keep baseline storage and approval** | Deleting snapshots or approval pointer risks core behavior; hiding list is presentation-only. | Fewer questions about every capture. |
| Core live comparison in detect_faults. | Essential | **Keep** | Required for four-fault detection and recovery. | Focus on four exact properties. |
| capture.py comparison helper. | Useful | **Keep outside dashboard** | compare_snapshots is used by capture.py and tests, not live monitoring. | Explain only if asked about baseline review. |
| Twelve selected checks and WAN/management/identity guardrails. | Internal | **Keep; show only concise blocked reason** | Removing them can cause a write to the wrong router/resource. | Good safety answer; no need to memorize all checks. |
| Router outage separate from configuration fault. | Essential | **Keep** | An API failure must not be guessed as DHCP/NAT failure. | Clear, valuable distinction. |
| Incident deduplication and open/resolve lifecycle. | Essential | **Keep** | Without it history becomes noisy or misleading. | Easy to explain. |
| Fresh pre-write check and exact one-property PATCH allowlist. | Essential | **Keep** | Removing either weakens controlled recovery. | Central self-healing proof. |
| Separate post-write router readback and stored pass/fail. | Essential | **Keep** | A successful command alone does not prove repair. | Central viva point. |
| Cooldown, attempt cap, and concurrent repair reservation. | Internal | **Keep; hide numeric details on main page** | Removal risks repeated or overlapping writes. | Moderate but meaningful safety answer. |
| Automatic mode in dashboard.py monitor loop. | Essential | **Keep; test before claiming the final workflow** | Removing it violates self-healing goal. It is not live validated. | Core demo and main remaining risk. |
| Monitor-only default. | Internal | **Keep; show current mode once** | Prevents unexpected writes at startup. | Easy safety explanation. |
| Separate manual mode and per-fault Repair buttons. | Useful | **Hide as advanced fallback; preserve code** | live_demo.py, controls.py, recovery route, and tests rely on manual path. Automatic mode does not need these buttons. | Removes “why click repair in a self-healing demo?” |
| Pause and emergency stop displayed as two similar switches plus save buttons. | Overcomplicated | **Keep both backend guards; show one clear stop control, place the other in advanced controls** | Both block recovery in controls.py. A hidden active guard must still produce a visible “recovery blocked” message. | Easier than explaining two near-identical switches. |
| Exact confirmation phrase before enabling automatic mode. | Essential | **Keep, show only during activation** | Removal makes accidental writes easier. | One-sentence explanation. |
| Router reachability, configuration health, and client result. | Essential | **Keep as three distinct states** | Merging them would make an old client result or router outage look healthy. | Helps the audience understand the project quickly. |
| Hero, four summary cards, open count, and mode repeated in multiple locations. | Overcomplicated | **Simplify to one status strip and active-fault summary** | Presentation-only; engine unaffected. | Faster 30-second scan. |
| Four managed-service cards. | Useful | **Simplify to four plain setting/state rows** | Hiding them entirely weakens the fault demonstration. | Directly maps to the four rules. |
| Raw RouterOS IDs, property names, comments, and exact record details in cards/history. | Internal | **Hide from main UI; retain in baseline and writer** | Internal IDs are essential to safe PATCH but not to the audience. | Fewer implementation distractions. |
| Network map plus separate hard-coded address context card. | Useful | **Keep one compact topology diagram; remove the extra context card** | No monitoring dependency. | Shows management isolation with less space. |
| Router identity and version. | Internal | **Show small device detail only** | system/resource version and identity checks must stay internally. | Brief technical context. |
| CPU, memory, uptime. | Optional | **Remove from dashboard only** | service.py obtains them from system/resource, which also supplies version guardrail. Do not remove that REST read. No alert or recovery uses these numbers. | Avoids unrelated capacity questions. |
| Bound DHCP lease count. | Useful | **Hide from main dashboard** | service.py/probe.py use it only as a count. A retained lease is not proof of client connectivity. | Prevents a likely false claim. |
| Route count. | Optional | **Remove from dashboard; review REST read separately** | service.py/probe.py use the count. Removing ip/route polling needs coordinated changes. | Avoids irrelevant routing-statistic questions. |
| Router /ip/dns REST read. | Optional | **Candidate for complete removal after approval/tests** | routeros.py fetches it, but the actual DNS fault uses /ip/dhcp-server/network. No current consumer uses returned /ip/dns data. Do not remove the DHCP network read. | Clarifies what “DNS fault” means. |
| Average verified recovery milliseconds. | Optional | **Remove from main UI** | dashboard.py computes SQL AVG; individual incident durations stay stored. Milliseconds do not prove client recovery. | Removes a weak statistic. |
| Incident history itself. | Essential | **Keep** | Without history, the audience cannot see detection and recovery evidence. | Main demo proof. |
| Eight-column table with raw ID/action details. | Overcomplicated | **Simplify to time, fault, repair result, verification** | Keep full SQLite records and errors internally. | Makes the live outcome obvious. |
| Verification table, previous/expected JSON, attempts, timestamps, errors. | Internal | **Keep stored evidence; hide raw data** | Removing schema/data loses audit trail and complicates migrations. | Explain the result, not every column. |
| Raw Ubuntu diagnostic JSON paste form. | Overcomplicated | **Hide from primary page; preserve as optional evidence workflow** | Hiding it means new client status remains stale until a report is imported. Full deletion also affects endpoint, client status, tests, and incident linking. | Major reduction in demo friction. |
| Two-minute client freshness rule. | Internal | **Keep; show “last tested” and “outdated” plainly** | Without expiry, old success can appear current. | Easy honesty point. |
| Manual incident-ID client-verification workflow. | Overcomplicated | **Hide as advanced; preserve historical evidence** | Without using it, new incidents have configuration readback but no stored client-verification flag. A terminal test must not be labeled database-verified. | Removes hardest operator step. |
| Fixed Ubuntu probe and console-injection PowerShell scripts. | Useful | **Keep as separate test tools, not a main UI concept** | Removal requires another credible independent check. Simple Ubuntu terminal commands may be easier in the viva. | Demonstrates actual client behavior. |
| Seven sidebar anchors on one long page. | Overcomplicated | **Simplify to one focused page** | They are anchors, not seven real pages; no backend dependency. | Less searching while presenting. |
| Refresh button and last-checked time. | Useful | **Keep discreetly** | Scheduled polling works without the button, but manual refresh helps demos. | Easy. |
| live_demo.py fault injector and probe/capture CLI tools. | Useful | **Keep outside dashboard** | Injector gives reproducible test/rollback; capture supports reviewed baselines. WinBox is better for the intended audience demo. | Avoids explaining development tools unless asked. |
| Supplied logo and semantic status colors. | Useful | **Keep with less ornament and repetition** | Presentation only. | Professional appearance without feature sprawl. |

## Code dependency findings

1. **The first simplification should be UI-only.** Hiding metrics, snapshot rows, raw IDs, average duration, and advanced forms can leave the Python API, SQLite history, and safety code intact. Code cleanup should be a separate reviewed step.
2. **Do not remove system/resource REST polling** merely because CPU/memory leave the page. snapshot.py uses RouterOS version from that endpoint as an identity guardrail.
3. **Do not remove the snapshots table or approved_baseline pointer.** Only the history display is optional. compare_snapshots is used by capture.py/tests, not by the live dashboard.
4. **Do not delete controls behind a simpler UI.** dashboard.py, controls.py, recovery.py, live_demo.py, SQLite settings, and tests share mode, pause, and emergency-stop behavior. An active hidden guard must still be visible as a blocked state.
5. **Client verification is interdependent.** The import and incident-ID actions connect client_diagnostics.py, two Flask endpoints, app.js, client_checks/verifications tables, and tests. Removing the forms without a replacement means the terminal can prove Ubuntu connectivity to the audience, but the new incident will remain client-unverified in SQLite. Preserve incident #5 and never retroactively change #1-#4.
6. **The /ip/dns read is genuinely unused by current consumers.** DNS fault detection uses the DHCP network DNS offer. Removing the unused read later could save one REST call per monitor pass, subject to regression tests and documentation changes.
7. **Route and lease reads support only displayed/probe counts.** Their UI can go first; changing RouterOSClient.PATHS also affects service.py and probe.py.

### Additional implementation cautions

- The automatic loop in dashboard.py selects the first current fault for one recovery attempt per cycle. detection.py can classify multiple faults, but the test for simultaneous faults covers classification, not a live multi-fault automatic sequence. Do not claim simultaneous automatic repair is verified.
- The page initializes its mode/pause/emergency input values once in app.js. Status badges continue to refresh, but the form itself could be stale if controls change in another session or process. A simpler final control should be checked against persisted state before use.
- The Ubuntu report is accepted for up to ten minutes after measurement, while its current-health display expires after two minutes. This is defensible internally but adds two time windows to the viva; the main page should simply show when the client was last tested and whether that result is current.

## Proposed minimum dashboard

A stranger should understand it in 30 seconds. Use one page with:

1. **Header:** NetRevive logo, one-line purpose, last router check, and one clear automation state: Off / Watching and repairing / Paused or blocked.
2. **Current network state:** separate Router reachable?, Configuration healthy?, Ubuntu last tested? labels. Never present a stale client check as current.
3. **Four monitored settings:** DHCP, DNS offer, NAT, and client LAN, each with plain Healthy / Fault / Unknown wording. Show one active fault prominently.
4. **Latest recovery:** Detected -> Repair attempted -> Router readback passed/failed. If the readback fails, say “not verified.”
5. **Simple incident history:** recent time, friendly fault name, repair outcome, and verification result.
6. **Small Ubuntu verification area:** last measured result/time and a brief instruction to run gateway ping, external-IP ping, and DNS lookup in the Ubuntu VM. Keep raw report import and incident linking as advanced material if retained.

Keep a deliberate automatic-mode activation control and an accessible emergency stop. Manual repair, raw JSON, snapshot history, technical IDs, CPU/memory, lease/route counts, and average milliseconds should not compete with the main story.

## Intended demo and proof standard

1. Before class, verify baseline #2, router/Ubuntu reachability, guardrails, and a healthy read. Automatic mode can be enabled for the demo only after controlled live safety testing and an explicit decision.
2. In WinBox, change **one** approved property. Do not touch WAN or management.
3. Show the monitor detect the fault, perform one allowlisted correction, and read RouterOS again. If readback fails, show failure rather than claiming success.
4. Run fresh Ubuntu gateway, external-IP, and DNS tests. DHCP leases, caches, and existing NAT connections can hide a symptom. If this result is not imported and linked, describe it as a separate live terminal check, not a stored incident verification.
5. Show the concise incident history. Repeat another fault only if time permits.

**Critical gate:** the exact automatic sequence has not been demonstrated live. The current mode is monitor_only. A cleaner page cannot substitute for that proof.

## Approval boundary

Nothing has been removed or redesigned. If this proposal is approved, first simplify presentation while keeping APIs, database, safety guards, and stored evidence. Test healthy, fault, unavailable, blocked, and stale states plus controls. Review optional backend cleanup (/ip/dns, route/lease counts, average statistic) separately. Update demo and viva documents to match the final UI.

**Exact next action:** obtain approval for the UI-only simplification and decide whether the optional raw client import/incident-linking tools should remain available in an advanced area. Keep automatic recovery off until its live safety gate passes.
