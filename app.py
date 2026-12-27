"""Entry point of the monitoring system.

Run it with:  python3 app.py
Stop it with Ctrl+C or SIGTERM.
"""

import logging
import signal
import sys

import config
from hardware import GpioInitError, LedController
from sensor import SensorReader
from web import create_app

logger = logging.getLogger(__name__)


def main() -> None:
    """Build the parts, run the web server and clean up on shutdown."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    # By default SIGTERM ends Python without running "finally" blocks
    signal.signal(signal.SIGINT, _exit_on_signal)  # Ctrl+C
    signal.signal(signal.SIGTERM, _exit_on_signal)

    try:
        leds = LedController(
            config.LED_PIN, config.BUTTON_PIN, config.BUTTON_BOUNCE_SECONDS
        )
    except GpioInitError as error:
        logger.error("%s", error)
        sys.exit(1)

    sensor = SensorReader()
    try:
        sensor.start()
        app = create_app(leds, sensor)
        # The reloader would start a second process that competes for the pins
        app.run(
            host=config.HOST,
            port=config.PORT,
            debug=False,
            use_reloader=False,
        )
    finally:
        # LED first, because stopping the sensor can take a few seconds
        leds.close()
        sensor.stop()


def _exit_on_signal(signal_number, frame) -> None:
    """Leave the program in a way that runs the "finally" block."""
    sys.exit(0)


if __name__ == "__main__":
    main()
