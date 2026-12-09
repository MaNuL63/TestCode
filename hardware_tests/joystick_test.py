"""Funktionstest für beide analogen Joysticks über den ADS1115 (I2C)."""

import time

import adafruit_ads1x15.ads1115 as ADS
import board
import busio
from adafruit_ads1x15.analog_in import AnalogIn


def main():
    print("Starte Joystick- und ADS1115-Test...")

    try:
        # I2C-Bus über die Hardware-Pins SCL und SDA initialisieren
        i2c = busio.I2C(board.SCL, board.SDA)

        # ADS1115 Analog-Digital-Wandler am I2C-Bus (Standardadresse 0x48) initialisieren
        ads = ADS.ADS1115(i2c)
        print("ADS1115 erfolgreich erkannt.")

        # Vier analoge Eingangskanäle (A0-A3) für beide Joystick-Achsen definieren
        j1_x = AnalogIn(ads, 0)
        j1_y = AnalogIn(ads, 1)
        j2_x = AnalogIn(ads, 2)
        j2_y = AnalogIn(ads, 3)

        print("-" * 50)
        print("Joysticks bewegen, um Rohwerte zu prüfen.")
        print("Beenden mit STRG+C")
        print("-" * 50)

        while True:
            v1x, v1y = j1_x.value, j1_y.value
            v2x, v2y = j2_x.value, j2_y.value

            print(f"J1: X={v1x:>5} Y={v1y:>5}  |  J2: X={v2x:>5} Y={v2y:>5}", end="\r")
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nJoystick-Test beendet.")
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"\nI2C-/Hardware-Fehler: {exc}")


if __name__ == "__main__":
    main()
