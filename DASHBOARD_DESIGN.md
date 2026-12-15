# Dashboard design notes

The dashboard uses the student's original `NetRevive Network Logo.png` (copied without editing to `netrevive/static/netrevive-logo.png`). Its off-white, dark navy, and burgundy colors anchor the interface. The app remains local HTML, CSS, and vanilla JavaScript; this visual change does not alter REST polling, repair rules, controls, or the router.

## Research applied

- [Cloudflare's navigation redesign](https://developers.cloudflare.com/changelog/post/new-cloudflare-one-navigation-and-product-experience/) groups work around common tasks. NetRevive groups Overview, Network map, Managed services, and Incidents as the main workspace, with Diagnostics, Snapshots, and Recovery controls in operations.
- [Stripe's dashboard update](https://stripe.com/blog/dashboard-updates-oct-2020) emphasizes contextual information and shorter paths to recurring actions. NetRevive puts current health and the refresh action first, then presents topology, exact managed settings, evidence, and controls in reading order.
- [IBM Carbon status guidance](https://carbondesignsystem.com/building-blocks/core/patterns/status-indicators/) pairs color with labels. Reachability, configuration, client connectivity, incident verification, and mode always have text; the green, amber, and red treatments reinforce those labels.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) requires sufficient text and component contrast and says color alone cannot carry meaning. The design uses visible labels, focus outlines, and a reduced-motion option.

## Palette

| Role | Value | Use |
| --- | --- | --- |
| Logo navy / primary text | `#172135` | Headings, controls, main status surface |
| Logo burgundy | `#95142C` | Primary actions, active navigation, section labels |
| Warm sidebar | `#FEFBF9` | Fits the logo's background |
| Main canvas | `#F7F8FA` | Quiet background behind white cards |
| Success | `#166548` | Verified healthy state |
| Warning | `#865810` | Stale or pending state |
| Error | `#981C36` | Fault, unavailable, or failed state |

Calculated contrast against white or the corresponding pale status background: primary text 16.09:1, burgundy action text 8.48:1, muted text 5.76:1, success 6.28:1, warning 5.54:1. These exceed the WCAG 4.5:1 normal text threshold for those combinations. The design uses local system fonts and no external visual dependencies.

## Information hierarchy

1. The hero summarizes only selected router configuration health. Separate cards show router reachability, configuration, client connectivity, and open incidents so an old client report cannot look like a live pass.
2. The network map explains the independent host-only management path and internal client LAN.
3. Managed services show the four approved records. Incidents and snapshots show evidence and history.
4. Diagnostics and recovery controls are lower on the page because they need deliberate operator input.

The responsive layout collapses multi-column cards and turns navigation into horizontal links on narrow screens. Incident and snapshot tables scroll horizontally when needed. No chart or metric uses fabricated data.
