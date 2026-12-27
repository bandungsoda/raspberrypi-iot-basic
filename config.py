"""Settings for the monitoring system.

Pin numbers use BCM GPIO numbering.

The sensor data pin (GPIO4) is not set here. It is set in
/boot/firmware/config.txt with this line:

    dtoverlay=dht11,gpiopin=4
"""

# GPIO pins
LED_PIN = 17
BUTTON_PIN = 27

# Button changes within this time count as one press
BUTTON_BOUNCE_SECONDS = 0.05

# Time between sensor reads
SENSOR_INTERVAL_SECONDS = 3

# Readings outside these (minimum, maximum) limits are discarded
TEMPERATURE_RANGE = (-40.0, 80.0)  # degrees Celsius
HUMIDITY_RANGE = (0.0, 100.0)  # percent relative humidity

# Web server: 0.0.0.0 accepts connections from the local network
HOST = "0.0.0.0"
PORT = 5000
