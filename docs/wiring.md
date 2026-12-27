# Wiring Guide

This guide connects a keyestudio KE0066 (DHT22) sensor module, one LED and one push button to a Raspberry Pi 5.

## Before you change any connection

**Shut down and unplug the Raspberry Pi 5 before you add, move or remove any wire or component.**

1. Run `sudo shutdown -h now`.
2. Wait until the Pi has finished shutting down.
3. Unplug the power cable.

Check every connection against the table below before you plug the power back in.

## Breadboard layout

![Breadboard wiring of the KE0066 DHT22 sensor, LED with series resistor and push button to the Raspberry Pi header, with a shared ground rail](../.kiro/specs/smart-environmental-monitoring/assets/fritzing/raspberry-pi-wiring_breadboard.png)

The picture shows a Raspberry Pi 4 Model B, which has the same 40-pin header layout as the Raspberry Pi 5. The drawn sensor has its pins in the order GND, VCC, DAT. Your module may use a different order, so match the printed labels and not the positions in the picture.

## Connections

"Physical pin" is the position on the 40-pin header. "BCM GPIO" is the number the software uses. Pin 1 is on the inner row, at the end of the header farthest from the USB ports. Odd-numbered pins are on the inner row and even-numbered pins are along the board edge.

| From | Raspberry Pi physical pin | BCM GPIO | Notes |
|---|---|---|---|
| Sensor VCC (may be marked `+` or `V`) | 1 (3.3 V) | none | Never use the 5 V pins. |
| Sensor DAT (may be marked `OUT` or `S`) | 7 | GPIO4 | |
| Sensor GND (may be marked `-` or `G`) | 6 (GND), through the breadboard ground rail | none | |
| LED anode (long leg), through a 330 Ω resistor | 11 | GPIO17 | The resistor is in series with the LED. |
| LED cathode (short leg) | 6 (GND), through the breadboard ground rail | none | |
| Push button, one side | 13 | GPIO27 | Uses the Pi's internal pull-up, so no external resistor. |
| Push button, other side | 6 (GND), through the breadboard ground rail | none | |

Connect the breadboard ground rail to physical pin 6.

## Safety notes

- **Sensor power:** connect the sensor to 3.3 V only. The datasheet shows Arduino wiring at 5 V, but the Raspberry Pi GPIO pins use 3.3 V.
- **Sensor labels:** follow the labels printed on the sensor module, not the wire positions in the datasheet picture.
- **LED resistor:** always keep a resistor of at least 330 Ω in series with the LED. With 330 Ω, a red LED draws about 4 mA: (3.3 V − 2.0 V) / 330 Ω.
- **Push button:** connect it only between GPIO27 and ground. On a four-leg button, use two diagonally opposite legs.

## If every sensor read fails

Three-pin DHT22 modules usually include a pull-up resistor, but the KE0066 datasheet does not say whether this one does. If every read fails, shut down and unplug the Pi, then add a 10 kΩ resistor between the sensor's VCC and DAT pins.
