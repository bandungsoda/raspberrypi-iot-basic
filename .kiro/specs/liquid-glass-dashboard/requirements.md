# Requirements Document

## Introduction

This feature redesigns the frontend of the existing Smart Environmental Monitoring web dashboard in an Apple-inspired Liquid Glass style. The work covers the Jinja2 template, the stylesheet and the browser script. Temperature and humidity appear on separate glass cards, and a single animated switch replaces the current ON and OFF buttons.

Constraints and assumptions:

- The Flask backend, GPIO logic, API endpoints and sensor code stay as they are.
- The frontend uses HTML, CSS and vanilla JavaScript, with no framework and no build step.
- The colour theme follows the light or dark setting of the viewing device.
- As in the `smart-environmental-monitoring` spec, the project includes no test code. Checks are done by looking at the Dashboard in a browser.
- The LED_Toggle replaces Requirement 5, criterion 1 of the `smart-environmental-monitoring` spec, which asks for separate ON and OFF controls.

## Glossary

- **Monitoring_System**: The existing Python application on the Raspberry Pi 5, including the Flask web server, the sensor code and the GPIO code.
- **Dashboard**: The redesigned web page served by the Monitoring_System.
- **Client**: A web browser on a desktop, laptop or smartphone that has the Dashboard open.
- **Glass_Panel**: A Dashboard surface with a translucent fill, a blur of the background behind it, a light reflection and rounded corners.
- **Reading_Card**: A Glass_Panel that shows one sensor value, either temperature or relative humidity.
- **LED_Panel**: The Glass_Panel that holds the LED_Toggle and the LED status text.
- **LED_Toggle**: The single on/off switch control for the LED.
- **LED_State**: The state of the LED reported by the Monitoring_System, either on or off.
- **LED_Command**: A request from the Client to set the LED_State.
- **Status_Message**: One of the Dashboard messages "Waiting for sensor", "Out of date", "Connection lost" or an LED command error.
- **API_Endpoints**: The existing `GET /api/status` and `POST /api/led` web routes.

## Requirements

### Requirement 1: Keep the Existing Backend

**User Story:** As a project owner, I want only the frontend to change, so that the working hardware and server logic stay as they are.

#### Acceptance Criteria

1. THE Monitoring_System SHALL keep the contents of `app.py`, `config.py`, `hardware.py`, `sensor.py` and `web.py` unchanged.
2. THE Dashboard SHALL exchange sensor data and LED_Commands with the Monitoring_System only through the API_Endpoints.
3. THE Dashboard SHALL be rendered from a Jinja2 template and built with HTML, CSS and vanilla JavaScript.

### Requirement 2: Liquid Glass Appearance

**User Story:** As a user, I want a modern glass-style dashboard, so that it is pleasant to look at.

#### Acceptance Criteria

1. THE Dashboard SHALL present each Reading_Card and the LED_Panel as a Glass_Panel.
2. THE Dashboard SHALL display a colour gradient background behind the Glass_Panels.
3. WHERE the Client does not support background blur, THE Dashboard SHALL display each Glass_Panel with a fill that is at least 85% opaque.
4. WHERE the Client requests reduced transparency, THE Dashboard SHALL display each Glass_Panel with an opaque fill and no blur.
5. WHERE the Client is set to a dark colour theme, THE Dashboard SHALL use a dark colour scheme.
6. WHERE the Client is set to a light colour theme, THE Dashboard SHALL use a light colour scheme.

### Requirement 3: Sensor Reading Cards

**User Story:** As a user, I want temperature and humidity on their own cards, so that I can read each value at a glance.

#### Acceptance Criteria

1. THE Dashboard SHALL display the temperature on one Reading_Card in degrees Celsius with one decimal place.
2. THE Dashboard SHALL display the relative humidity on a second Reading_Card as a percentage with one decimal place.
3. WHILE the Monitoring_System reports no sensor reading, THE Dashboard SHALL display the "Waiting for sensor" Status_Message in place of the sensor values.
4. WHILE the displayed sensor reading is older than 10 seconds, THE Dashboard SHALL mark both Reading_Cards with the "Out of date" Status_Message and a visual change to the values.

### Requirement 4: Interactive LED Toggle

**User Story:** As a user, I want one animated switch for the LED, so that I can turn it on and off with a single tap or click.

#### Acceptance Criteria

1. THE LED_Panel SHALL contain one LED_Toggle and the text "ON" or "OFF" that states the LED_State.
2. WHILE the Dashboard has not yet received the LED_State, THE LED_Toggle SHALL be disabled.
3. WHEN a user activates the LED_Toggle, THE Dashboard SHALL send an LED_Command for the opposite of the displayed LED_State.
4. WHILE an LED_Command is pending, THE LED_Toggle SHALL show a busy indication.
5. WHILE an LED_Command is pending, THE LED_Toggle SHALL ignore further activations.
6. WHEN the Monitoring_System confirms an LED_Command, THE LED_Toggle SHALL move to the confirmed LED_State.
7. WHEN the LED_State changes through the physical push button or another Client, THE LED_Toggle SHALL show the new LED_State within 2 seconds.
8. IF an LED_Command fails, THEN THE Dashboard SHALL display an LED command error Status_Message.
9. IF an LED_Command fails, THEN THE LED_Toggle SHALL keep the last confirmed LED_State.
10. WHEN the LED_Toggle changes position, THE Dashboard SHALL animate the change over 150 to 400 milliseconds.

### Requirement 5: Responsive Layout

**User Story:** As a user, I want the dashboard to work on my computer and my phone, so that I can use whichever is at hand.

#### Acceptance Criteria

1. THE Dashboard SHALL fit screen widths from 320 pixels to 1920 pixels without horizontal scrolling.
2. WHILE the viewport is 640 pixels wide or wider, THE Dashboard SHALL place the two Reading_Cards side by side.
3. WHILE the viewport is narrower than 640 pixels, THE Dashboard SHALL stack the two Reading_Cards vertically.
4. THE LED_Toggle SHALL have a touch target of at least 44 by 44 CSS pixels.

### Requirement 6: Readability and Accessibility

**User Story:** As a user with any level of vision or input ability, I want the dashboard to be readable and operable, so that I can use it reliably.

#### Acceptance Criteria

1. THE Dashboard SHALL display text with a contrast ratio of at least 4.5 to 1 against its background in both colour schemes.
2. THE LED_Toggle SHALL be operable with a keyboard using the Space and Enter keys.
3. WHILE the LED_Toggle has keyboard focus, THE Dashboard SHALL display a visible focus outline around the LED_Toggle.
4. THE LED_Toggle SHALL expose a switch role, an accessible name and the LED_State to screen readers.
5. WHEN a Status_Message appears, THE Dashboard SHALL announce the Status_Message to screen readers.
6. WHERE the Client requests reduced motion, THE Dashboard SHALL change states without animation.
7. THE Dashboard SHALL convey the LED_State and each Status_Message with text in addition to colour.

### Requirement 7: Lightweight Performance

**User Story:** As a user viewing the dashboard on a Raspberry Pi 5, I want the page to stay light, so that it stays responsive.

#### Acceptance Criteria

1. THE Dashboard SHALL load all page resources from the Monitoring_System.
2. THE Dashboard SHALL keep the combined uncompressed size of its template, stylesheet and script at 50 kilobytes or less.
3. WHILE the LED_State and the sensor values are unchanged, THE Dashboard SHALL run no continuous animation.

### Requirement 8: Preserve Status Behaviour

**User Story:** As a user, I want problems to be shown as clearly as before, so that the new design does not mislead me.

#### Acceptance Criteria

1. WHILE the Dashboard is open, THE Dashboard SHALL request the current status once every second after the previous request finishes.
2. IF a status request fails or takes longer than 2 seconds, THEN THE Dashboard SHALL display the "Connection lost" Status_Message.
3. WHEN a status request succeeds after a failure, THE Dashboard SHALL remove the "Connection lost" Status_Message and display the current values and LED_State.
