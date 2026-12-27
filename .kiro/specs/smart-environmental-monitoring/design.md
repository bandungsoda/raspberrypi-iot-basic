# Design Document

## Overview

One Python program runs on the Raspberry Pi 5. It reads the KE0066 (DHT22) sensor in a background thread, controls the LED and push button through GPIO Zero, and serves a web dashboard with Flask. The browser asks the program for the current status once per second.

### Key decisions

| Decision | Choice | Reason | Trade-off |
|---|---|---|---|
| Sensor driver | Linux kernel `dht11` overlay, which also covers the DHT22 ([overlay README](https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/arch/arm/boot/dts/overlays/README)) | The kernel handles the signal timing, and Python only reads two files. No `pip` or virtual environment is needed. | The data pin is set in `config.txt`, and a reboot is needed to change it. |
| Dashboard updates | Browser polls every 1 second | Uses plain HTTP and a few lines of JavaScript. | Sends requests even when nothing changed, which is negligible for a few devices. |
| Web server | Flask's built-in server | One command starts the whole system, and one process owns the GPIO pins. | Suitable for a home or lab network only. |
| Dependencies | Raspberry Pi OS `apt` packages | Simplest install for a beginner. | Package versions follow the OS release. |

**Sensor driver risk:** I found [a report of DHT11 read errors with this overlay on a Raspberry Pi 5](https://raspberrypi.stackexchange.com/questions/152370/how-to-read-from-dht11-on-rapberry-pi-5), and this project does no testing. All sensor access is therefore kept in `sensor.py`. If the driver does not work on your board, only that file and the setup steps need to change, for example to the Adafruit CircuitPython DHT library.

## Architecture

```mermaid
flowchart LR
    subgraph Hardware
        S[KE0066 DHT22]
        B[Push button]
        L[LED]
    end
    subgraph Pi["Raspberry Pi 5"]
        K[Kernel dht11 driver]
        SR[sensor.py<br/>SensorReader thread]
        HW[hardware.py<br/>LedController]
        W[web.py<br/>Flask routes]
    end
    C[Browser on laptop or phone]

    S -- GPIO4 --> K
    K -- IIO files --> SR
    B -- GPIO27 --> HW
    HW -- GPIO17 --> L
    SR -- latest reading --> W
    W <-- LED state and commands --> HW
    C <-- HTTP port 5000 --> W
```

The `LedController` is the only owner of the LED state. The button callback and the web routes both change the LED through it, so the two can never disagree. A lock protects it, because GPIO Zero callbacks and Flask requests run in separate threads.

## Wiring

Shut down and unplug the Raspberry Pi before changing any connection.

![Fritzing breadboard render of the Raspberry Pi wiring, including the KE0066 DHT22 sensor, LED, push button, and shared ground connections](assets/fritzing/raspberry-pi-wiring_breadboard.png)

*This image was rendered from the Fritzing source sketch at [raspberry-pi-wiring.fzz](assets/fritzing/raspberry-pi-wiring.fzz), using the supplied [DHT22 module part](assets/fritzing/DHT22-gnd-vcc-dta-module.fzpz) and [6 mm two-pin momentary switch part](assets/fritzing/Momentary-Switch-6mm-2pin.fzpz). It uses the Fritzing Raspberry Pi 4B reference part because the 40-pin header layout matches the Raspberry Pi 5. The drawn sensor has its pins in the order GND, VCC, DAT, and your module may differ. Use the physical pin numbers and module labels in the table below when wiring the hardware.*

| From | Raspberry Pi physical pin | BCM GPIO | Notes |
|---|---|---|---|
| Sensor VCC (may be marked `+` or `V`) | 1 (3.3 V) | none | Never use the 5 V pins. |
| Sensor DAT (may be marked `OUT` or `S`) | 7 | GPIO4 | |
| Sensor GND (may be marked `-` or `G`) | 6, through the breadboard ground rail | none | |
| LED anode (long leg), through a 330 Ω resistor | 11 | GPIO17 | |
| LED cathode (short leg) | ground rail | none | |
| Push button, one side | 13 | GPIO27 | Internal pull-up, no external resistor. |
| Push button, other side | ground rail | none | |

- Follow the labels printed on the sensor module, not the wire positions in the datasheet picture.
- Connect the breadboard ground rail to physical pin 6.
- On a four-leg push button, use two diagonally opposite legs.
- With 330 Ω, a red LED draws about 4 mA: (3.3 V − 2.0 V) / 330 Ω.
- Three-pin DHT22 modules usually include a pull-up resistor. The KE0066 sheet does not state this. If every read fails, add a 10 kΩ resistor between VCC and DAT.

## Components and Interfaces

### Project layout

```
app.py                  # entry point: builds the parts, starts and stops them
config.py               # pin numbers, intervals, limits, port
sensor.py               # SensorReader
hardware.py             # LedController and push button
web.py                  # Flask routes
templates/dashboard.html
static/dashboard.js
static/style.css
README.md               # Setup_Guide
docs/wiring.md          # Wiring_Guide
```

### config.py

```python
LED_PIN = 17
BUTTON_PIN = 27
BUTTON_BOUNCE_SECONDS = 0.05
SENSOR_INTERVAL_SECONDS = 3
TEMPERATURE_RANGE = (-40.0, 80.0)
HUMIDITY_RANGE = (0.0, 100.0)
HOST = "0.0.0.0"
PORT = 5000
```

The sensor data pin (GPIO4) is set in `/boot/firmware/config.txt`, not here:

```
dtoverlay=dht11,gpiopin=4
```

### sensor.py

```python
class SensorReader:
    def start(self) -> None: ...                      # starts a daemon thread
    def stop(self) -> None: ...
    def latest(self) -> Reading | None: ...           # thread-safe copy
```

Each cycle, the thread finds the IIO device folder containing `in_humidityrelative_input`, then reads `in_temp_input` and `in_humidityrelative_input`. Both files report thousandths, so each value is divided by 1000. A valid pair replaces the latest reading. The thread schedules reads 3 seconds apart using the monotonic clock, which also respects the sensor's 2 second minimum.

### hardware.py

```python
class LedController:
    def __init__(self, led_pin: int, button_pin: int, bounce_time: float): ...
    def set(self, on: bool) -> bool: ...   # returns the new state
    def toggle(self) -> bool: ...
    def is_on(self) -> bool: ...
    def close(self) -> None: ...           # LED off, release pins
```

The constructor creates `LED(led_pin, initial_value=False)` and `Button(button_pin, pull_up=True, bounce_time=bounce_time)`, then assigns `toggle` to `button.when_pressed`. That event fires once per press, so holding the button does not repeat.

### web.py

```python
def create_app(leds: LedController, sensor: SensorReader) -> Flask: ...
```

| Method and path | Request | Response |
|---|---|---|
| `GET /` | | Dashboard page |
| `GET /api/status` | | `200` status object |
| `POST /api/led` | `{"state": "on"}` or `{"state": "off"}` | `200 {"led": "on"}` or `400 {"error": "..."}` |

`POST /api/led` accepts only a JSON body with the exact values `"on"` or `"off"`. Requiring JSON also stops other websites from sending commands through a visitor's browser with a simple form post.

### app.py

Creates the `LedController` and `SensorReader`, starts the sensor thread, and runs Flask with `debug=False` and `use_reloader=False`. The reloader would start a second process that competes for the GPIO pins. A `SIGTERM` handler and a `finally` block turn the LED off and release the pins on shutdown.

### Dashboard

The page shows temperature, humidity, the LED status, ON and OFF buttons, and a message area. `dashboard.js`:

- requests `/api/status` 1 second after the previous request finishes, with a 2 second timeout;
- shows "waiting for sensor" while the reading is `null`;
- remembers when the reading was taken and marks it out of date after 10 seconds, even while disconnected;
- shows "connection lost" when a request fails and removes it after the next success;
- sends LED commands and shows an error if one fails.

The layout is a single column on narrow screens and uses no external libraries or internet resources.

## Data Models

```python
@dataclass(frozen=True)
class Reading:
    temperature_c: float
    humidity: float
    read_at: float          # time.monotonic() when read
```

Status object:

```json
{
  "led": "off",
  "reading": { "temperature_c": 28.4, "humidity": 65.3, "age_seconds": 1.2 }
}
```

`reading` is `null` until the first valid read. Values are sent unrounded, and the dashboard formats them to one decimal place. The server sends an age instead of a clock time, so the phone's clock does not matter. State is kept in memory only, so the LED starts off after every restart.

## Error Handling

| Situation | Behaviour | Requirement |
|---|---|---|
| Sensor read fails (`OSError`) or returns unreadable data | Log it, keep the previous reading, retry in 3 seconds | 8.1, 8.2, 8.4 |
| Sensor driver not found | Log a message naming the `config.txt` line; button and dashboard LED control keep working | 8.4, 8.10 |
| Value out of range | Log it and discard it | 8.1, 8.2 |
| LED or button pin cannot be initialised | Log which component failed and the cause, then exit with a non-zero code | 8.8 |
| Invalid LED command | Return `400`; LED unchanged | 5.4 |
| Dashboard cannot reach the server | Show "connection lost" | 8.5, 8.6 |
| LED command fails | Show an error on the dashboard | 8.7 |
| Ctrl+C or `SIGTERM` | LED off, pins released | 8.9 |

A sudden power cut or `kill -9` skips the shutdown code.

## Correctness Properties

These are rules the code must follow. They guide implementation and code reading only. No tests are written for them.

### Property 1: One shared LED state

*For any* sequence of button presses and valid dashboard commands, the LED output and the reported LED state are equal. A press inverts the state, and a command sets it to the requested value.

**Validates: Requirements 4.1, 5.2, 5.3, 6.1**

### Property 2: Invalid commands change nothing

*For any* request body other than a JSON object with `state` equal to `"on"` or `"off"`, the server returns an error and the LED state stays the same.

**Validates: Requirements 5.4**

### Property 3: Only valid readings are stored

*For any* sequence of sensor reads, the latest reading equals the most recent successful, in-range read, or is empty if there has been none.

**Validates: Requirements 1.2, 8.1**

## Testing Strategy

No testing is performed, as required by the project constraints. The implementation includes no unit, property-based or integration tests, and no test or verification runs. The behaviour is therefore unverified on real hardware.

## Requirements Coverage

| Requirement | Covered by |
|---|---|
| 1 Read sensor | `sensor.py`, `config.py` |
| 2 Display readings | Dashboard |
| 3 Automatic updates | Polling in `dashboard.js` |
| 4 Push button | `hardware.py` |
| 5 Web LED control | `web.py`, Dashboard |
| 6 Status and sync | `LedController`, polling |
| 7 Network access | `app.py` (`0.0.0.0:5000`), responsive CSS, local page resources only |
| 8 Error handling | See Error Handling |
| 9 Safe connections | Wiring section, `docs/wiring.md` |
| 10 Technology | Project layout, `README.md` |
