"""Controls the LED and the push button with GPIO Zero.

LedController is the only owner of the LED state. The push button and the web
dashboard both change the LED through it, so they always agree.
"""

import threading

from gpiozero import LED, Button


class GpioInitError(RuntimeError):
    """The LED or push button pin could not be initialised."""


class LedController:
    """Switches the LED and toggles it when the push button is pressed."""

    def __init__(self, led_pin: int, button_pin: int, bounce_time: float):
        # Button callbacks and web requests run in separate threads
        self._lock = threading.Lock()

        try:
            self._led = LED(led_pin, initial_value=False)
        except Exception as error:
            raise GpioInitError(
                f"LED on GPIO{led_pin} failed to initialise: {error}"
            ) from error

        try:
            self._button = Button(
                button_pin, pull_up=True, bounce_time=bounce_time
            )
        except Exception as error:
            self._led.close()
            raise GpioInitError(
                f"Push button on GPIO{button_pin} failed to initialise: {error}"
            ) from error

        # Fires once per press, so holding the button does not repeat
        self._button.when_pressed = self.toggle

    def set(self, on: bool) -> bool:
        """Turn the LED on or off and return the new state."""
        with self._lock:
            self._led.value = on
            return self._led.is_lit

    def toggle(self) -> bool:
        """Switch the LED to the other state and return the new state."""
        with self._lock:
            self._led.toggle()
            return self._led.is_lit

    def is_on(self) -> bool:
        """Return True if the LED is on."""
        with self._lock:
            return self._led.is_lit

    def close(self) -> None:
        """Turn the LED off and release both pins."""
        # Close the button first, so a late press cannot turn the LED back on
        self._button.close()
        with self._lock:
            self._led.off()
            self._led.close()
