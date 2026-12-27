# Smart Environmental Monitoring

A Python program for the Raspberry Pi 5 that shows temperature and humidity from a keyestudio KE0066 (DHT22) sensor on a web dashboard. You can switch one LED on and off from a push button or from the dashboard.

> **The dashboard has no login.** Anyone who can reach it can control the LED. Use it on your home or lab network only. Do not expose it to the internet, for example with port forwarding on your router.

This project has not been tested or run on real hardware.

## Architecture

![Architecture diagram: the sensor and push button connect to the Raspberry Pi 5, where a Python process runs the sensor reader, LED controller and Flask web server, which serves the browser dashboard](docs/architecture.png)

The Linux kernel reads the sensor, and `sensor.py` polls the kernel files every 3 seconds. `hardware.py` controls the LED and toggles it on each button press. `web.py` serves the dashboard and its API, and the browser polls that API every second. The editable source is [docs/architecture.excalidraw](docs/architecture.excalidraw).

## What you need

- A Raspberry Pi 5 with Raspberry Pi OS Bookworm or newer
- A keyestudio KE0066 (DHT22) sensor module
- One LED, one 330 Ω resistor, one push button, a breadboard and jumper wires
- An internet connection on the Pi to install the packages
- This project folder, copied to the Pi

## 1. Wire the components

Shut down and unplug the Pi, then follow the [Wiring Guide](docs/wiring.md).

## 2. Install the packages

Power on the Pi, open a terminal and run:

```bash
sudo apt update
sudo apt install python3-flask python3-gpiozero python3-lgpio
```

These are Flask (the web server), GPIO Zero (LED and push button control) and lgpio (the library GPIO Zero uses to reach the pins on a Pi 5). You do not need `pip` or a virtual environment.

## 3. Enable the sensor driver

The Linux kernel reads the sensor. Open the boot configuration file:

```bash
sudo nano /boot/firmware/config.txt
```

Add these lines at the end of the file. The `[all]` line makes sure the setting is not caught by a model-specific section above it.

```
[all]
dtoverlay=dht11,gpiopin=4
```

The overlay is called `dht11`, and it also handles the DHT22. `gpiopin=4` matches the sensor wiring on GPIO4 (physical pin 7).

Save with Ctrl+O and Enter, then exit with Ctrl+X.

## 4. Reboot

The driver loads only after a reboot:

```bash
sudo reboot
```

## 5. Start the program

In a terminal, go to the project folder and run:

```bash
python3 app.py
```

Keep the terminal open. The program logs sensor problems there. Flask also prints a warning that this is a development server, which is expected for use on a local network.

Press Ctrl+C to stop. The LED turns off. The program does not start by itself after a reboot.

## 6. Open the dashboard

Find the Pi's IP address by running this in a second terminal on the Pi:

```bash
hostname -I
```

On a laptop or phone connected to the same network, open this address in a browser:

```
http://<Pi IP address>:5000
```

For example, if the first address shown is `192.168.1.50`, open `http://192.168.1.50:5000`.

## Troubleshooting

### The log says "Sensor driver not found"

Check the line in `/boot/firmware/config.txt` (step 3) and reboot.

### The log says "Sensor read failed"

The program keeps the last good reading and tries again 3 seconds later, so an occasional failure needs no action.

If every read fails:

1. Check the sensor wiring against the [Wiring Guide](docs/wiring.md).
2. Try the [pull-up resistor step](docs/wiring.md#if-every-sensor-read-fails) in the Wiring Guide.
3. The kernel driver may not work on your board. There is [a report of DHT11 read errors with this overlay on a Raspberry Pi 5](https://raspberrypi.stackexchange.com/questions/152370/how-to-read-from-dht11-on-rapberry-pi-5). In that case, `sensor.py` and these setup steps need to change to use another method, such as the Adafruit CircuitPython DHT library. The push button and LED control keep working in the meantime.

### The program stops with "failed to initialise"

The message names the LED or the push button. Make sure no other program is using GPIO17 or GPIO27, including a second copy of `app.py`.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Starts and stops the program |
| `config.py` | LED and button pins, read interval, value limits and web port |
| `sensor.py` | Reads the sensor |
| `hardware.py` | Controls the LED and push button |
| `web.py` | Web routes |
| `templates/`, `static/` | Dashboard page, script and style |
| `docs/wiring.md` | Wiring Guide |

The sensor pin is set in `/boot/firmware/config.txt`, not in `config.py`.
