# Dashboard design notes

The dashboard uses the student's original `NetRevive Network Logo.png`, copied without editing to `netrevive/static/netrevive-logo.png`. The app remains local HTML, CSS and vanilla JavaScript. This presentation update changed no RouterOS, recovery, database, API or security logic.

## Research applied

- [Nielsen Norman Group: progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/) supports showing core tasks first and revealing less common detail on demand. NetRevive keeps current health and safety controls on Overview, while raw incident IDs, manual recovery settings, client JSON import and technical addresses appear in expandable panels.
- [Nielsen Norman Group: visibility of system status](https://www.nngroup.com/articles/visibility-system-status/) supports clear, timely feedback. Router reachability, configuration health and Ubuntu connectivity have separate labels, and actions report outcomes in a visible status message.
- [IBM Carbon: status indicators](https://www.carbondesignsystem.com/building-blocks/core/patterns/status-indicators) reinforces using both text and color. Healthy, stale, fault, blocked and unavailable conditions are spelled out.
- [IBM Carbon: expandable data tables](https://v10.carbondesignsystem.com/components/data-table/usage/) informed compact incident rows with optional technical details.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) informed visible keyboard focus, text labels that do not rely on color, and a reduced-motion option.

## Palette

| Role | Value | Use |
| --- | --- | --- |
| Logo navy | `#172135` | Text, hero, secondary actions |
| Logo burgundy | `#95142C` | Primary action and small accents |
| Warm off-white | `#FEFBF9` | Sidebar |
| Canvas | `#F7F8FA` | Background |
| Healthy | `#166548` | Verified healthy status |
| Warning | `#865810` | Pending or stale status |
| Fault | `#981C36` | Fault, failed or unavailable status |

The previous palette's measured text combinations against white or their pale status backgrounds exceeded 4.5:1. The revised interface keeps those same color tokens. It uses system fonts and no external visual dependency. A full automated accessibility audit has not been run.

## Four-section structure

1. **Overview:** the 30-second summary, with recovery mode and emergency stop, distinct health states, network topology, four managed settings, active faults and latest recovery.
2. **Incidents:** a readable history and average verified configuration recovery time. Each row expands to show IDs, exact action and verification detail.
3. **Configurations:** approved baseline, current comparison based on the existing detector, snapshot history and expandable manual/advanced controls.
4. **Diagnostics:** Ubuntu result, live RouterOS metrics and expandable client import, incident linking and network detail.

The sidebar uses four anchors on one page rather than several application screens. At narrow widths it becomes a horizontal navigation row; cards stack and tables can scroll. The dynamic comparison reuses the existing detector's classification. No extra baseline writes or inferred router readings were introduced.

The Ubuntu shell commands are visible because they make the independent client check understandable during a viva. Saving that result to the dashboard still requires the existing fixed console probe and operator import. The operating steps are in [DASHBOARD_OPERATING_GUIDE.md](DASHBOARD_OPERATING_GUIDE.md).

## Validation limit

The live page was visually inspected in headless Chrome at desktop and 500px widths with real API data. Static assets and the page returned HTTP 200; the JavaScript's element IDs were checked against the template. Existing Python tests cover the Flask controls and recovery behavior. The interactive browser automation host was unavailable, so a full mouse-and-keyboard control walkthrough remains open. No live automatic recovery was performed for this design update.
