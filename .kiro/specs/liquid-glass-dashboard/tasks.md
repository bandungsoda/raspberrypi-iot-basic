# Implementation Plan: Liquid Glass Dashboard

## Overview

Redesign the frontend in three files: `templates/dashboard.html`, `static/style.css` and `static/dashboard.js`. No Python file changes, and no test code is added to the project.

## Tasks

- [x] 1. Rebuild the dashboard template
  - Restructure `templates/dashboard.html` with the message containers, waiting panel, two reading cards with icons and stale badges, and the LED panel
  - Add the switch button with `role="switch"`, `aria-checked`, `aria-labelledby` and the initial `disabled` state
  - Add the `color-scheme` and viewport meta tags, and link assets with `url_for`
  - _Requirements: 1.3, 3.1, 3.2, 3.3, 4.1, 4.2, 6.4, 6.5, 6.7, 7.1_

- [x] 2. Write the Liquid Glass stylesheet
  - [x] 2.1 Add theme tokens, background and glass panels
    - In `static/style.css`, define light and dark colour tokens and the static gradient background
    - Add the `.glass` class with rounded corners and reflections, the blur inside `@supports`, and the reduced-transparency rule
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 6.1_

  - [x] 2.2 Add the responsive layout, cards and messages
    - Style the reading cards, stale state and status messages
    - Use one column below 640 px and two columns from 640 px, with safe-area padding and no horizontal scrolling from 320 px
    - _Requirements: 3.4, 5.1, 5.2, 5.3, 6.7_

  - [x] 2.3 Style the LED toggle
    - Add the off, on, disabled, pending and focus states, with the 250 ms thumb and track transition
    - Add the reduced-motion and forced-colors rules
    - _Requirements: 4.4, 4.10, 5.4, 6.3, 6.6, 7.3_

- [x] 3. Update the dashboard script
  - In `static/dashboard.js`, drive the switch from the confirmed LED state and send the opposite state on activation
  - Set and clear the pending attributes, ignore activations while pending, and keep the last confirmed state on failure
  - Update the waiting panel, cards, stale badges and screen-reader text, keeping the polling and connection handling
  - _Requirements: 1.2, 3.3, 3.4, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 6.2, 8.1, 8.2, 8.3_

- [x] 4. Checkpoint: check the dashboard in a headless browser
  - Run the app from a temporary script outside the repository with stand-in LED and sensor objects
  - View screenshots at 320, 768 and 1920 px in both themes, and fix any layout or readability problems
  - Exercise the waiting, live, out-of-date, connection-lost and command-error states, and operate the switch by keyboard
  - Confirm contrast of at least 4.5 to 1, combined file size of 50 KB or less, and no change to any Python file
  - _Requirements: 1.1, 5.1, 6.1, 6.2, 7.2_

## Notes

- Performance and GPIO behaviour on a real Raspberry Pi 5 cannot be checked here.
- Run the tasks in the order of the waves below. Tasks 2.1 to 2.3 edit the same file.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1", "2.1"] },
    { "id": 1, "tasks": ["2.2", "3"] },
    { "id": 2, "tasks": ["2.3"] },
    { "id": 3, "tasks": ["4"] }
  ]
}
```
