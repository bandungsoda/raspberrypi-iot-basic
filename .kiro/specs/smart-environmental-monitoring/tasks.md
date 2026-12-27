# Implementation Plan: Smart Environmental Monitoring

## Overview

The tasks build the Python program described in `design.md`, from configuration and hardware modules up to the web server, dashboard and guides. All paths are relative to the repository root. The project constraints exclude testing, so the plan has no test or verification tasks.

## Tasks

- [x] 1. Create the configuration module
  - Create `config.py` with the pin numbers, bounce time, sensor interval, temperature and humidity ranges, host and port listed in the design
  - _Requirements: 1.1, 1.2, 4.3, 7.1, 10.4_

- [x] 2. Implement the sensor reader
  - Create `sensor.py` with the frozen `Reading` dataclass and `SensorReader` (`start`, `stop`, `latest`)
  - Read `in_temp_input` and `in_humidityrelative_input` from the IIO device folder and divide each value by 1000
  - Schedule reads every 3 seconds with the monotonic clock in a daemon thread, and protect the latest reading with a lock
  - Keep the previous reading and log an error when a read fails, returns unreadable data or is out of range
  - When the driver is missing, log a message that names the `dtoverlay=dht11,gpiopin=4` line
  - _Requirements: 1.1, 1.2, 8.1, 8.2, 8.10, 10.4_

- [x] 3. Implement LED and push button control
  - Create `hardware.py` with `LedController` (`set`, `toggle`, `is_on`, `close`)
  - Start with the LED off, and protect the LED state with a lock
  - Configure the button with the internal pull-up and 50 ms bounce time, and toggle on `when_pressed`
  - Report which component (LED or button) failed to initialise, with the cause
  - `close` turns the LED off and releases both pins
  - _Requirements: 4.1, 4.2, 4.3, 6.1, 6.2, 8.8, 8.9, 10.3, 10.4_

- [x] 4. Implement the web routes and application entry point
  - [x] 4.1 Create the Flask routes
    - Create `web.py` with `create_app(leds, sensor)` serving `GET /`, `GET /api/status` and `POST /api/led`
    - Return the status object from the design, with `reading` set to `null` before the first valid read and `age_seconds` computed by the server
    - Accept only a JSON object whose `state` is `"on"` or `"off"`, and return `400` otherwise without changing the LED
    - _Requirements: 5.2, 5.3, 5.4, 6.1, 10.2, 10.4_

  - [x] 4.2 Create the entry point
    - Create `app.py` that builds `LedController` and `SensorReader`, starts the sensor thread and runs Flask on `0.0.0.0:5000` with `debug=False` and `use_reloader=False`
    - Exit with a non-zero code when a GPIO pin cannot be initialised
    - Handle `SIGTERM` and Ctrl+C so that a `finally` block stops the sensor thread, turns the LED off and releases the pins
    - _Requirements: 7.1, 8.4, 8.8, 8.9, 10.1_

- [x] 5. Build the dashboard
  - [x] 5.1 Create the page and styles
    - Create `templates/dashboard.html` with temperature, humidity, LED status, ON and OFF buttons and a message area
    - Create `static/style.css` with a single-column layout that fits 320 to 1920 pixels
    - Use no external libraries or internet resources
    - _Requirements: 2.1, 2.2, 5.1, 6.3, 7.2, 7.3_

  - [x] 5.2 Add the dashboard script
    - Create `static/dashboard.js` that requests `/api/status` 1 second after the previous request finishes, with a 2 second timeout
    - Show values with one decimal place, the LED status as ON or OFF, and "waiting for sensor" while `reading` is `null`
    - Mark values as out of date after 10 seconds, including while disconnected
    - Show "connection lost" on a failed request and remove it after the next success
    - Send LED commands as JSON and show an error message when one fails
    - _Requirements: 2.1, 2.2, 2.3, 3.1, 5.2, 5.3, 6.3, 6.4, 8.3, 8.5, 8.6, 8.7_

- [x] 6. Write the guides
  - [x] 6.1 Write the wiring guide
    - Create `docs/wiring.md` with the wiring table and safety notes from the design
    - Embed the breadboard image from `.kiro/specs/smart-environmental-monitoring/assets/fritzing/raspberry-pi-wiring_breadboard.png`
    - Identify sensor pins by their printed labels, and tell the user to shut down and unplug the Pi before changing connections
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7, 9.8, 9.9_

  - [x] 6.2 Write the setup guide
    - Create `README.md` covering the `apt` packages (Flask, GPIO Zero and lgpio), the overlay line in `/boot/firmware/config.txt`, the reboot, starting `app.py` and opening `http://<Pi IP address>:5000`
    - Link to `docs/wiring.md`, and state that the dashboard has no login and belongs on a local network only
    - _Requirements: 10.1, 10.5, 10.6_

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1", "6.1"] },
    { "id": 1, "tasks": ["2", "3"] },
    { "id": 2, "tasks": ["4.1", "5.1"] },
    { "id": 3, "tasks": ["4.2", "5.2"] },
    { "id": 4, "tasks": ["6.2"] }
  ]
}
```

## Notes

- The behaviour stays unverified on real hardware, as `design.md` states.
- The sensor driver is the main risk. If the kernel overlay does not work on your board, only `sensor.py` and the setup steps need to change.
