# Requirements Document

## Introduction

This feature is a Smart Environmental Monitoring and Control System that runs on a Raspberry Pi 5. It reads temperature and humidity from a keyestudio KE0066 (DHT22) sensor module, shows the readings on a web dashboard, and controls one LED from both a physical push button and the dashboard. Laptops and smartphones on the same local network can use the dashboard.

The code is written in Python, uses Flask and GPIO Zero, and is kept simple, modular and beginner-friendly.

Project constraints and assumptions:

- No testing is performed. The project includes no test code, and no tests are run.
- The dashboard has no login. Any device on the local network can control the LED, and the system is not intended to be exposed to the internet.
- Each press of the push button toggles the LED.
- GPIO Zero has no DHT22 driver, so GPIO Zero is used for the LED and push button, and the sensor is read through the Sensor_Driver.
- The KE0066 datasheet (`docs/KE0066_KEYES.pdf`) shows Arduino wiring at 5 V. The Raspberry Pi GPIO pins use 3.3 V, so the sensor module is powered from 3.3 V, which is within its 3.3 V to 5 V operating range.

## Glossary

- **Monitoring_System**: The Python application running on the Raspberry Pi 5, including the Flask web server and the hardware control code.
- **Dashboard**: The web page served by the Monitoring_System.
- **Client**: A web browser on a laptop or smartphone that has the Dashboard open.
- **Local_Network**: The home or lab network that the Raspberry Pi 5 and the Clients are connected to.
- **Sensor**: The keyestudio KE0066 DHT22 temperature and humidity sensor module.
- **Sensor_Driver**: The `dht11` driver built into the Linux kernel of Raspberry Pi OS, which also supports the DHT22 and is enabled by a line in the boot configuration file.
- **LED_Command**: A request from a Client to set the LED, sent as a JSON (JavaScript Object Notation) object with a `state` value.
- **Latest_Reading**: The most recent valid temperature and relative humidity values from the Sensor, together with the time they were read.
- **LED**: The light-emitting diode wired to a GPIO pin of the Raspberry Pi 5.
- **LED_State**: The current commanded state of the LED, either on or off.
- **Push_Button**: The physical momentary switch wired to a GPIO pin of the Raspberry Pi 5.
- **Button_Press**: One deliberate push and release of the Push_Button.
- **Wiring_Guide**: The document that describes the electrical connections.
- **Setup_Guide**: The document that describes how to install and start the Monitoring_System.

## Requirements

### Requirement 1: Read Temperature and Humidity

**User Story:** As a user, I want the system to read the sensor regularly, so that I can know the current conditions.

#### Acceptance Criteria

1. WHILE the Monitoring_System is running, THE Monitoring_System SHALL read the Sensor once every 3 seconds.
2. WHEN a Sensor read returns a temperature from -40 °C to 80 °C and a relative humidity from 0% to 100%, THE Monitoring_System SHALL store the values and the read time as the Latest_Reading.

### Requirement 2: Display Sensor Readings

**User Story:** As a user, I want to see temperature and humidity on a web page, so that I can monitor the environment.

#### Acceptance Criteria

1. THE Dashboard SHALL display the temperature of the Latest_Reading in degrees Celsius with one decimal place.
2. THE Dashboard SHALL display the relative humidity of the Latest_Reading as a percentage with one decimal place.
3. WHILE no Latest_Reading exists, THE Dashboard SHALL display a "waiting for sensor" message in place of the temperature and humidity values.

### Requirement 3: Automatic Updates

**User Story:** As a user, I want readings to update by themselves, so that I do not have to refresh the page.

#### Acceptance Criteria

1. WHEN the Monitoring_System stores a new Latest_Reading, THE Dashboard SHALL display the new values within 2 seconds without a page reload.

### Requirement 4: Physical Push Button Control

**User Story:** As a user, I want to press a button to switch the LED, so that I can control it without a phone or laptop.

#### Acceptance Criteria

1. WHEN a Button_Press occurs, THE Monitoring_System SHALL toggle the LED_State.
2. WHILE the Push_Button is held down, THE Monitoring_System SHALL toggle the LED_State no more than once for that hold.
3. IF the Push_Button signal changes more than once within 50 milliseconds, THEN THE Monitoring_System SHALL register no more than one Button_Press for those changes.

### Requirement 5: Web Dashboard LED Control

**User Story:** As a user, I want to switch the LED from the dashboard, so that I can control it remotely on my network.

#### Acceptance Criteria

1. THE Dashboard SHALL provide an ON control and an OFF control for the LED.
2. WHEN a user selects the ON control, THE Monitoring_System SHALL set the LED_State to on.
3. WHEN a user selects the OFF control, THE Monitoring_System SHALL set the LED_State to off.
4. IF the Monitoring_System receives a request that is not an LED_Command with a `state` value of `on` or `off`, THEN THE Monitoring_System SHALL reject the request with an error message and keep the current LED_State.

### Requirement 6: LED Status and Synchronisation

**User Story:** As a user, I want the dashboard and the button to agree on the LED status, so that I can trust what I see.

#### Acceptance Criteria

1. THE Monitoring_System SHALL drive the LED from a single LED_State shared by the Push_Button and the Dashboard.
2. WHEN the Monitoring_System starts, THE Monitoring_System SHALL set the LED_State to off.
3. THE Dashboard SHALL display the LED_State as ON or OFF.
4. WHEN the LED_State changes, THE Dashboard SHALL display the new LED_State on every connected Client within 2 seconds without a page reload.

### Requirement 7: Local Network Access

**User Story:** As a user, I want to open the dashboard on my laptop or smartphone, so that I can use it from elsewhere in the room or building.

#### Acceptance Criteria

1. THE Monitoring_System SHALL serve the Dashboard to Clients on the Local_Network at port 5000 of the Raspberry Pi 5 IP address.
2. THE Dashboard SHALL fit screen widths from 320 pixels to 1920 pixels without horizontal scrolling.
3. THE Dashboard SHALL load all page resources from the Monitoring_System.

### Requirement 8: Error Handling

**User Story:** As a user, I want problems to be handled and shown clearly, so that I am not misled by old or missing data.

#### Acceptance Criteria

1. IF a Sensor read fails or returns a value outside the ranges in Requirement 1, THEN THE Monitoring_System SHALL keep the previous Latest_Reading and try again at the next scheduled read.
2. IF a Sensor read fails or returns a value outside the ranges in Requirement 1, THEN THE Monitoring_System SHALL write an error message to the application log.
3. WHILE the Latest_Reading is older than 10 seconds, THE Dashboard SHALL mark the displayed values as out of date.
4. WHILE Sensor reads are failing, THE Monitoring_System SHALL continue to process Button_Press events and Dashboard LED commands.
5. IF the Dashboard cannot reach the Monitoring_System, THEN THE Dashboard SHALL display a "connection lost" message.
6. WHEN the connection to the Monitoring_System is restored, THE Dashboard SHALL remove the "connection lost" message and display the current Latest_Reading and LED_State.
7. IF an LED command sent by the Dashboard fails, THEN THE Dashboard SHALL display an error message.
8. IF the LED or Push_Button GPIO pin cannot be initialised at startup, THEN THE Monitoring_System SHALL stop with an error message that describes the failure.
9. WHEN the Monitoring_System shuts down normally, THE Monitoring_System SHALL turn off the LED and release the GPIO pins.
10. IF the Sensor_Driver is not available, THEN THE Monitoring_System SHALL write a log message that states the boot configuration line required to enable the Sensor_Driver.

### Requirement 9: Safe Electrical Connections

**User Story:** As a beginner, I want clear and safe wiring instructions, so that I do not damage the Raspberry Pi or the components.

#### Acceptance Criteria

1. THE Wiring_Guide SHALL connect the Sensor power pin to a 3.3 V pin of the Raspberry Pi 5.
2. THE Wiring_Guide SHALL place a resistor of at least 330 ohms in series with the LED.
3. THE Wiring_Guide SHALL connect the Push_Button between a GPIO pin and ground, using the internal pull-up resistor of the Raspberry Pi 5.
4. THE Wiring_Guide SHALL identify each Sensor pin by the label printed on the Sensor module.
5. THE Wiring_Guide SHALL list the physical header pin number for every connection to the Raspberry Pi 5.
6. THE Wiring_Guide SHALL list the BCM GPIO number for every signal connection.
7. THE Wiring_Guide SHALL instruct the user to shut down and unplug the Raspberry Pi 5 before changing any connection.
8. THE Wiring_Guide SHALL describe adding a 10 kilohm resistor between the Sensor power and data pins for the case where every Sensor read fails.
9. THE Wiring_Guide SHALL include a diagram of the breadboard connections.

### Requirement 10: Technology and Maintainability

**User Story:** As a beginner, I want a simple and well-organised project, so that I can understand, run and change it.

#### Acceptance Criteria

1. THE Monitoring_System SHALL run in Python on Raspberry Pi OS on a Raspberry Pi 5.
2. THE Monitoring_System SHALL use Flask as the web framework.
3. THE Monitoring_System SHALL use GPIO Zero to control the LED and read the Push_Button.
4. THE Monitoring_System SHALL keep sensor reading, LED and button control, and web serving in separate Python modules.
5. THE Setup_Guide SHALL describe the steps to install dependencies, start the Monitoring_System and open the Dashboard from a Client.
6. THE Setup_Guide SHALL describe how to enable the Sensor_Driver in the boot configuration file and restart the Raspberry Pi 5.
