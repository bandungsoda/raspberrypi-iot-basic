"""Reads the KE0066 (DHT22) sensor in a background thread.

The Linux kernel driver (the dht11 overlay, which also handles the DHT22)
talks to the sensor. This module only reads the two files that the driver
provides.
"""

import logging
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import config

logger = logging.getLogger(__name__)

# The kernel lists sensors as folders named iio:device0, iio:device1, ...
IIO_DEVICES = Path("/sys/bus/iio/devices")
TEMPERATURE_FILE = "in_temp_input"
HUMIDITY_FILE = "in_humidityrelative_input"


@dataclass(frozen=True)
class Reading:
    """One valid sensor reading."""

    temperature_c: float
    humidity: float
    read_at: float  # time.monotonic() when read


class SensorReader:
    """Reads the sensor regularly and keeps the latest valid reading."""

    def __init__(self):
        self._latest: Reading | None = None
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Start reading in a background thread."""
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Ask the background thread to finish and wait for it."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=config.SENSOR_INTERVAL_SECONDS)

    def latest(self) -> Reading | None:
        """Return the latest valid reading, or None if there is none yet."""
        # A Reading cannot be changed, so it is safe to share between threads
        with self._lock:
            return self._latest

    def _run(self) -> None:
        next_read = time.monotonic()
        while not self._stop_event.is_set():
            self._read_once()

            next_read += config.SENSOR_INTERVAL_SECONDS
            if next_read < time.monotonic():
                # A slow read missed its turn. Do not read twice in a row,
                # because the sensor needs time between reads.
                next_read = time.monotonic() + config.SENSOR_INTERVAL_SECONDS

            # Sleeps until the next read, but wakes at once on stop()
            self._stop_event.wait(next_read - time.monotonic())

    def _read_once(self) -> None:
        """Read the sensor once. On any problem, keep the previous reading."""
        device = self._find_device()
        if device is None:
            logger.error(
                "Sensor driver not found. Add the line "
                "'dtoverlay=dht11,gpiopin=4' to /boot/firmware/config.txt "
                "and reboot."
            )
            return

        try:
            # Both files report thousandths
            temperature = int((device / TEMPERATURE_FILE).read_text()) / 1000
            humidity = int((device / HUMIDITY_FILE).read_text()) / 1000
        except (OSError, ValueError) as error:
            logger.error("Sensor read failed: %s", error)
            return

        min_temperature, max_temperature = config.TEMPERATURE_RANGE
        min_humidity, max_humidity = config.HUMIDITY_RANGE
        if not (
            min_temperature <= temperature <= max_temperature
            and min_humidity <= humidity <= max_humidity
        ):
            logger.error(
                "Sensor value out of range: %.1f C, %.1f %%",
                temperature,
                humidity,
            )
            return

        reading = Reading(temperature, humidity, time.monotonic())
        with self._lock:
            self._latest = reading

    def _find_device(self) -> Path | None:
        """Return the folder of the humidity sensor, or None if not present."""
        for device in IIO_DEVICES.glob("iio:device*"):
            if (device / HUMIDITY_FILE).exists():
                return device
        return None
