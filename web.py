"""Flask routes for the web dashboard.

The routes do not touch the hardware themselves. They change the LED through
LedController and get readings from SensorReader.
"""

import time

from flask import Flask, jsonify, render_template, request

from hardware import LedController
from sensor import SensorReader


def create_app(leds: LedController, sensor: SensorReader) -> Flask:
    """Create the web app that uses the given LED controller and sensor."""
    app = Flask(__name__)

    @app.get("/")
    def dashboard():
        return render_template("dashboard.html")

    @app.get("/api/status")
    def status():
        reading = sensor.latest()
        reading_data = None
        if reading is not None:
            reading_data = {
                "temperature_c": reading.temperature_c,
                "humidity": reading.humidity,
                # An age instead of a clock time, so the phone's clock
                # does not matter
                "age_seconds": time.monotonic() - reading.read_at,
            }

        return jsonify(led=_led_text(leds.is_on()), reading=reading_data)

    @app.post("/api/led")
    def set_led():
        # None if the request is not JSON. Requiring JSON also stops other
        # websites from sending commands with a simple form post.
        data = request.get_json(silent=True)
        state = data.get("state") if isinstance(data, dict) else None
        if state not in ("on", "off"):
            error = 'Send JSON with "state" set to "on" or "off".'
            return jsonify(error=error), 400

        return jsonify(led=_led_text(leds.set(state == "on")))

    return app


def _led_text(on: bool) -> str:
    """Return the LED state as the word used by the web API."""
    return "on" if on else "off"
