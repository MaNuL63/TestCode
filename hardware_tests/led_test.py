"""Funktionstest für das KY-011 Zweifarben-LED-Modul (roter Kanal an GPIO 17)."""

import time

from gpiozero import LED

RED_LED_PIN = 17
# GREEN_LED_PIN = 26  # Optional für zweiten Kanal (zwingend mit 220-Ohm-Vorwiderstand)


def main():
    # Im Projektaufbau wird ausschließlich der rote Kanal (GPIO 17) verwendet.
    red = LED(RED_LED_PIN)

    print("Starte LED-Test (Rot an GPIO 17)...")
    try:
        red.on()
        time.sleep(1)
    finally:
        red.off()
    print("LED-Test beendet.")


if __name__ == "__main__":
    main()
