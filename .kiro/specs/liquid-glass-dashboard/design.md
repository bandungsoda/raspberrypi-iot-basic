# Design Document: Liquid Glass Dashboard

## Overview

The redesign replaces the contents of three files: `templates/dashboard.html`, `static/style.css` and `static/dashboard.js`. The Python modules and the two API endpoints stay unchanged (Requirement 1).

Key decisions:

- **CSS only for the glass effect.** `backdrop-filter`, gradients and box shadows give the blur and reflections. There are no images, web fonts, libraries or canvas/WebGL effects (Requirement 7).
- **A static background.** The gradient never moves, so the browser does not have to keep recalculating the blur. This keeps the load low on a Raspberry Pi 5.
- **A native `button` as the switch.** With `role="switch"`, it gets keyboard support for Space and Enter from the browser (Requirement 6).
- **Server-confirmed state.** The switch moves only after the Monitoring_System replies, as the current page does with its status text.
- **Solid first, translucent as an enhancement.** Panels are at least 85% opaque by default. They become translucent only when the browser supports background blur.

## Architecture

```mermaid
flowchart LR
  subgraph Browser
    T[dashboard.html] --> S[style.css]
    T --> J[dashboard.js]
  end
  J -- "GET /api/status, 1 s after the last reply" --> F[Flask web.py, unchanged]
  J -- "POST /api/led" --> F
  F --> L[LedController]
  F --> R[SensorReader]
```

## Components and Interfaces

### Template (`templates/dashboard.html`)

Flask still renders it with `render_template`, and assets are linked with `url_for` (Requirements 1.3, 7.1).

```
body
└── main
    ├── h1  "Environmental Monitor"
    ├── div#messages                       (always present)
    │   ├── p#connection-message  role="alert"  hidden
    │   └── p#command-error       role="alert"  hidden
    ├── div#sensor-status  role="status"   (always present)
    │   ├── p#waiting-message.glass        "Waiting for sensor"
    │   └── p#stale-announcement           screen-reader only, "Out of date", hidden
    ├── div#readings                       hidden until the first reading
    │   ├── section.glass.reading-card     icon, h2 "Temperature", value, °C, .stale-badge
    │   └── section.glass.reading-card     icon, h2 "Humidity", value, %, .stale-badge
    └── section.glass.led-panel
        ├── h2#led-heading  "LED"
        ├── strong#led-status  aria-live="polite"   "--" / "ON" / "OFF"
        └── button#led-toggle  role="switch"  aria-checked  aria-labelledby="led-heading"  disabled
            └── span.thumb  aria-hidden="true"
```

The `#sensor-status` container stays in the page so that screen readers announce text that appears inside it (Requirement 6.5). Each card shows its own visible "Out of date" badge. The badges are `aria-hidden`, so the message is announced once. Icons are small inline SVGs with `aria-hidden="true"`.

### Stylesheet (`static/style.css`)

**Theme tokens.** Colours are CSS custom properties on `:root`, overridden inside `@media (prefers-color-scheme: dark)`. `<meta name="color-scheme" content="light dark">` matches the browser controls to the theme (Requirements 2.5, 2.6).

| Token | Light | Dark |
|---|---|---|
| Text | `#0f172a` | `#f8fafc` |
| Muted text (labels, stale values) | `#334155` | `#cbd5e1` |
| Panel fill, solid | `rgba(255,255,255,0.90)` | `rgba(24,28,44,0.90)` |
| Panel fill, with blur | `rgba(255,255,255,0.62)` | `rgba(24,28,44,0.58)` |
| Background gradient | pale blue, lilac, peach | navy, indigo, plum |

Text and fill pairs must reach 4.5 to 1 against both the lightest and darkest background colour behind them (Requirement 6.1). Values are adjusted if a pair falls short.

**Background.** Layered radial gradients on a `body::before` pseudo-element with `position: fixed`. This avoids `background-attachment: fixed`, which repaints on every scroll and behaves poorly on iOS (Requirement 2.2).

**Glass panel (`.glass`).**

- `border-radius: 1.5rem`, a 1 px semi-transparent border and a soft outer shadow
- An inset highlight along the top edge, plus a diagonal gradient on `::before` with `pointer-events: none`, for the reflection
- Inside `@supports (backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))`: the translucent fill and `blur(18px) saturate(160%)`, with the `-webkit-` prefix for Safari (Requirements 2.1, 2.3)
- Inside `@media (prefers-reduced-transparency: reduce)`: an opaque fill and no blur (Requirement 2.4). Browsers that do not report this preference keep the translucent style.

**Layout.** `main` has a maximum width of 44 rem and is centred. `#readings` is a one-column grid, and becomes two columns at `min-width: 640px` (Requirements 5.1 to 5.3). Padding includes `env(safe-area-inset-*)` for phones with notches. Spacing comes from element margins, so empty message containers take no space.

**LED toggle.** The track is 5.5 rem by 3 rem, which is above the 44 px minimum (Requirement 5.4). The thumb moves with `transform`, using a 250 ms spring-like `cubic-bezier`, and the track colour changes over the same time (Requirement 4.10).

| State | Selector | Look |
|---|---|---|
| Off | `[aria-checked="false"]` | Grey glass track, thumb left |
| On | `[aria-checked="true"]` | Green track with glow, thumb right |
| Unknown | `:disabled` | Dimmed, `not-allowed` cursor |
| Pending | `[aria-busy="true"]` | Thumb dimmed with a ring, `progress` cursor |
| Focus | `:focus-visible` | 3 px outline with 3 px offset (Requirement 6.3) |

The pending look is static, so nothing loops while values are unchanged (Requirement 7.3). A `forced-colors` rule gives the track and thumb borders so the switch stays visible in high-contrast modes.

**Reduced motion.** `@media (prefers-reduced-motion: reduce)` sets all transitions to none (Requirement 6.6).

### Script (`static/dashboard.js`)

The polling, timeout and stale logic stay as they are. The LED handling changes.

| Function | Behaviour |
|---|---|
| `requestJson(url, options)` | Unchanged. 2 s timeout, throws on error status. |
| `showReading(reading)` | Also hides or shows the waiting panel and the two cards. |
| `showStale()` | Toggles `.stale` on `#readings`, the badges and the screen-reader text. |
| `showLed(state)` | Sets the status text and `aria-checked`, and enables the switch. |
| `poll()` | Unchanged. It ignores an LED state that overlapped a command. |
| `sendCommand(state)` | Sets `aria-busy` and `aria-disabled`, sends the command, shows the confirmed state, then clears both. |

The click handler:

```js
toggle.addEventListener("click", () => {
  if (commandPending) return;
  sendCommand(toggle.getAttribute("aria-checked") === "true" ? "off" : "on");
});
```

A pending switch uses `aria-disabled` instead of `disabled`, because disabling a focused button can drop keyboard focus.

## Data Models

The API contract is unchanged.

```
GET /api/status  -> 200 {"led": "on"|"off",
                         "reading": null | {"temperature_c": number,
                                            "humidity": number,
                                            "age_seconds": number}}

POST /api/led    <- {"state": "on"|"off"}
                 -> 200 {"led": "on"|"off"}
                 -> 400 {"error": string}
```

Browser state:

| Variable | Meaning |
|---|---|
| `readingTakenAt` | Browser time when the shown reading was taken, or `null` |
| `commandsSent` | Counter used to discard polls that overlap a command |
| `commandPending` | `true` while an LED command waits for a reply |

## Error Handling

| Condition | Dashboard behaviour | Requirements |
|---|---|---|
| No reading yet | Waiting panel replaces the two cards | 3.3 |
| Reading older than 10 s | Muted values, a badge on each card, one announcement | 3.4 |
| Status request fails or times out | "Connection lost", polling continues | 8.2 |
| Next status request succeeds | Message removed, values and switch refreshed | 8.3 |
| LED command fails | "Could not turn the LED on/off. Try again.", switch keeps the last confirmed state | 4.8, 4.9 |
| LED state not yet known | Switch disabled | 4.2 |

## Testing Strategy

The work is UI rendering, so property-based tests do not fit and this document has no correctness properties. The project also adds no test code.

Checks are done by looking at the page in a headless browser:

- A temporary preview script outside the repository runs `create_app` with stand-in LED and sensor objects, so no GPIO hardware is needed.
- Screenshots at 320 px, 768 px and 1920 px widths, in light and dark themes.
- The waiting, live, out-of-date, connection-lost and command-error states.
- Keyboard operation of the switch and the switch attributes.
- Contrast ratios calculated for the theme tokens.
- File sizes against the 50 KB limit, and `git diff` to confirm that no Python file changed.

Performance on a real Raspberry Pi 5 and behaviour with real GPIO hardware cannot be checked this way.
