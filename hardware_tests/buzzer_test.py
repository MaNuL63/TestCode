"""Funktionstest für den aktiven Buzzer an GPIO 23."""

import time

from gpiozero import Buzzer

BUZZER_PIN = 23


def main():
    buzzer = Buzzer(BUZZER_PIN)

    print("Starte Buzzer-Test...")
    print("Es sollten 3 kurze Signaltöne ertönen, danach ein periodischer Piepton.")
    print("Beenden mit STRG+C")

    try:
        # Drei kurze Signaltöne mit jeweils 200 ms Dauer ausgeben
        for i in range(3):
            print(f"Piep {i + 1}/3...")
            buzzer.on()
            time.sleep(0.2)
            buzzer.off()
            time.sleep(0.2)

        print("Initialer Test abgeschlossen. Wechsle in Dauertest (STRG+C zum Beenden)...")

        while True:
            buzzer.beep(on_time=0.1, off_time=0.5)
            time.sleep(2)

    except KeyboardInterrupt:
        print("\nBuzzer stummgeschaltet. Test beendet.")
    finally:
        buzzer.off()


if __name__ == "__main__":
    main()
