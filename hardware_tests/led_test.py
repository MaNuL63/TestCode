"""Funktionstest für das KY-011 Zweifarben-LED-Modul (GPIO 17 / GPIO 26)."""

import time
from gpiozero import LED

RED_LED_PIN = 17
GREEN_LED_PIN = 26  # Optional; erfordert 220-Ohm-Vorwiderstand


def main():
    # Hinweis: Im Projektaufbau wird nur der rote Kanal (GPIO 17) mit 220-Ohm-Vorwiderstand genutzt.
    red = LED(RED_LED_PIN)
    _green = LED(GREEN_LED_PIN)

    print("Starte LED-Test (Rot an GPIO 17)...")
    try:
        red.on()
        time.sleep(1)
    finally:
        red.off()
        _green.off()
    print("LED-Test beendet.")


if __name__ == "__main__":
    main()
