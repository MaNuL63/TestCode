<p align="center">
  <img src="docs/images/banner.jpg" alt="Multi-Snake – 2-Spieler-Snake-Spiel für Raspberry Pi" width="100%">
</p>

<h1 align="center">Raspberry Pi 5 – 2-Spieler-Snake</h1>

<p align="center">
  <a href="https://github.com/MaNuL63/TestCode/actions/workflows/ci.yml"><img src="https://github.com/MaNuL63/TestCode/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/Hardware-Raspberry%20Pi%205-C51A4A?logo=raspberrypi&logoColor=white" alt="Raspberry Pi 5">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"></a>
</p>

Ein lokales **2-Spieler-Snake-Spiel für den Raspberry Pi 5**, entwickelt im Rahmen des Unterrichtsprojekts *LF7 Raspberry Pi Projekt*. Zwei Spieler steuern ihre Schlangen gleichzeitig über analoge Joysticks auf einem 2,8"-TFT-SPI-Display; bei einer Kollision geben eine LED und ein aktiver Buzzer visuelles und akustisches Feedback.

---

## Features

- **2-Spieler-Modus lokal:** Spieler 1 (Grün) und Spieler 2 (Blau) treten gleichzeitig auf demselben 320×240-Spielfeld (40×30-Raster) gegeneinander an.
- **Analoge Joystick-Steuerung:** Auswertung über einen 16-Bit-ADC (ADS1115, 860 SPS) inklusive konfigurierbarer Totzone gegen Stick-Drift sowie Schutz vor 180°-Selbstkollisionen innerhalb eines Ticks.
- **Flüssige Darstellung:** SPI-Ansteuerung des ST7789-Displays mit 60 MHz Baudrate.
- **Wraparound-Spielfeld:** Bildschirmränder dienen als Durchgang zur gegenüberliegenden Seite.
- **Kollisionserkennung & fairer Futter-Spawn:** Erkennt Selbst-, Gegner- und Frontalkollisionen (Unentschieden); neues Futter erscheint ausschließlich auf freien Feldern.
- **Multisensorisches Game-Over-Feedback:** Rotes Ergebnis-Display, 0,5 s Signalton über den aktiven Buzzer und 3 s Leuchtsignal über die rote LED, anschließend automatischer Neustart.
- **Separate Hardware-Tests & Unit-Tests:** Diagnose-Skripte für alle Bauteile sowie hardware-unabhängige Logik-Tests (`unittest`).

---

## Projektstruktur

```text
.
├── README.md                                   # Projektübersicht, Verkabelung & Anleitung
├── LICENSE                                     # MIT-Lizenz
├── requirements.txt                            # Python-Abhängigkeiten
├── .gitignore                                  # Git-Ausschlüsse (venv, __pycache__, IDE-Dateien)
├── .github/
│   └── workflows/
│       └── ci.yml                              # GitHub Actions CI (ruff, Syntax-Check, Unit-Tests)
├── src/
│   └── snake_game.py                           # Hauptprogramm (2-Spieler-Snake)
├── hardware_tests/
│   ├── display_test.py                         # Funktionstest: 2,8"-TFT-Display (ST7789 via SPI)
│   ├── joystick_test.py                        # Funktionstest: 2 Joysticks über ADS1115 (I2C)
│   ├── buzzer_test.py                          # Funktionstest: Aktiver Buzzer (GPIO 23)
│   └── led_test.py                             # Funktionstest: KY-011 LED-Modul (GPIO 17)
├── tests/
│   └── test_snake_game.py                      # Hardware-unabhängige Unit-Tests der Spiellogik
└── docs/
    ├── Bechtloff_Yalda_RaspberryProjekt.docx   # Vollständige Projektdokumentation inkl. Schaltbildern
    └── images/                                 # Extrahierte Aufbau- und Verkabelungsfotos
```

---

## Hardware & Bauteilliste

| Bauteil | Typ | Beschreibung |
|---|---|---|
| **Raspberry Pi 5 (4 GB)** | Controller | Zentraler Einplatinencomputer |
| **2,8" TFT SPI Display (ST7789)** | Sensor / Aktor | 320×240 Pixel Auflösung, Ansteuerung via SPI |
| **2× Analoger 2-Achsen-Joystick** | Sensor | Steuerung für Spieler 1 und Spieler 2 |
| **ADS1115 (16-Bit ADC)** | Schnittstelle | Wandelt 4 analoge Joystick-Achsen für den I2C-Bus |
| **Aktiver Buzzer** | Aktor | Akustisches Signal bei Game Over |
| **KY-011 LED-Modul** | Aktor | Visuelles Signal bei Game Over (roter Kanal) |
| **Widerstand (220 Ω)** | Schutzbauteil | Vorwiderstand zum Schutz der LED |

<p align="center">
  <img src="docs/images/components_overview.jpg" alt="Übersicht der verwendeten Hardware-Komponenten" width="600">
</p>

---

## Verkabelung (Pinbelegung)

### 1. TFT-Display (ST7789 via SPI)

| Display-Pin | Funktion | Raspberry Pi (physisch) | GPIO |
|---|---|---|---|
| `VCC` | Stromversorgung (5 V / 3,3 V je nach Modul) | Pin 2 | `5V` |
| `GND` | Masse | Pin 39 | `GND` |
| `CS` | Chip Select | Pin 31 | `GPIO 6` |
| `RESET` | Hardware-Reset | Pin 22 | `GPIO 25` |
| `DC / RS` | Data / Command | Pin 18 | `GPIO 24` |
| `SDI / MOSI` | SPI-Datenleitung | Pin 19 | `GPIO 10` |
| `SCK` | SPI-Taktsignal | Pin 23 | `GPIO 11` |
| `LED` | Hintergrundbeleuchtung | Pin 1 | `3,3V` |

<details>
<summary>Aufbaufoto: Display am Raspberry Pi 5</summary>
<p align="center">
  <img src="docs/images/wiring_display.jpg" alt="Verkabelung des ST7789 TFT-Displays am Raspberry Pi 5" width="700">
</p>
</details>

### 2. ADS1115 (ADC via I2C)

| ADS1115-Pin | Funktion | Raspberry Pi | Hinweis |
|---|---|---|---|
| `VDD` | Stromversorgung | `3,3V` | Bestimmt den maximalen Messbereich |
| `GND` | Masse | `GND` | Bezugspotential |
| `SCL` | I2C-Takt | Pin 5 / `GPIO 3` | — |
| `SDA` | I2C-Daten | Pin 3 / `GPIO 2` | — |
| `ADDR` | I2C-Adresse | `GND` | Setzt Adresse auf `0x48` |
| `ALRT` | Alarm/Ready | *nicht belegt* | Nicht benötigt |

<details>
<summary>Detailfoto: ADS1115 Pinbeschriftung</summary>
<p align="center">
  <img src="docs/images/ads1115_pinout.jpg" alt="Pinout des ADS1115 16-Bit ADC Moduls" width="260">
</p>
</details>

### 3. Analoge Joysticks am ADS1115

| Joystick-Pin | Anschluss | Funktion |
|---|---|---|
| `+5V` (beide) | `3,3V` | Betriebsspannung (entsprechend `VDD` des ADS1115) |
| `GND` (beide) | `GND` | Masse |
| `J1 VRx` / `VRy` | `A0` / `A1` | Spieler 1 (im Hauptprogramm softwareseitig getauscht) |
| `J2 VRx` / `VRy` | `A2` / `A3` | Spieler 2 (im Hauptprogramm softwareseitig getauscht) |
| `SW` | *nicht belegt* | Integrierter Taster ungenutzt |

### 4. Aktiver Buzzer & KY-011 LED-Modul (GPIO)

| Bauteil | Pin | Raspberry Pi | Hinweis |
|---|---|---|---|
| **Aktiver Buzzer** | `VCC` | `3,3V` (optional `5V`) | `5V` erzeugt höheren Schalldruck |
| **Aktiver Buzzer** | `GND` | `GND` | Masse |
| **Aktiver Buzzer** | `S` (Signal) | Pin 16 / `GPIO 23` | `HIGH` = Ton an |
| **KY-011 LED** | `Y` (Kathode) | `GND` | Masse |
| **KY-011 LED** | `R` (Rot) | Pin 11 / `GPIO 17` | **Zwingend 220-Ω-Vorwiderstand vorschalten!** |

<details>
<summary>Aufbaufoto: KY-011 LED-Modul mit Vorwiderständen auf dem Breadboard</summary>
<p align="center">
  <img src="docs/images/wiring_led.jpg" alt="Breadboard-Verkabelung des KY-011 LED-Moduls mit Vorwiderständen" width="460">
</p>
</details>

---

## Installation & Einrichtung

### 1. Schnittstellen aktivieren (Raspberry Pi OS)

SPI und I2C müssen aktiviert sein:

```bash
sudo raspi-config
```

Unter **Interface Options** jeweils **SPI** und **I2C** aktivieren. Optional lässt sich der I2C-Bus anschließend mit `i2cdetect -y 1` prüfen (Adresse `0x48` für den ADS1115).

### 2. Systempakete & virtuelle Python-Umgebung einrichten

```bash
sudo apt update
sudo apt install -y python3-venv i2c-tools

git clone https://github.com/MaNuL63/TestCode.git
cd TestCode

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Nutzung

Alle Skripte sollten innerhalb der aktivierten virtuellen Umgebung aus dem Projekt-Root heraus ausgeführt werden:

### Hardware einzeln testen

```bash
python3 hardware_tests/display_test.py
python3 hardware_tests/joystick_test.py
python3 hardware_tests/buzzer_test.py
python3 hardware_tests/led_test.py
```

### Hauptspiel starten

```bash
python3 src/snake_game.py
```

Beenden jederzeit mit `STRG+C` (LED und Buzzer werden automatisch sauber abgeschaltet).

### Unit-Tests ausführen (auch ohne Raspberry Pi)

```bash
python3 -m unittest discover -s tests -v
```

---

## Konfiguration (`src/snake_game.py`)

Wichtige Parameter lassen sich direkt im oberen Bereich von [`src/snake_game.py`](src/snake_game.py) anpassen:

- `MOVE_DELAY = 0.12`: Bewegungsintervall in Sekunden (kleiner = schneller).
- `BLOCK_SIZE = 8`: Größe eines Spielfeldfeldes in Pixeln.
- `LOW_THR = 10000` / `HIGH_THR = 20000`: Schwellenwerte der Joystick-Totzone.
- `rotation=270` & `baudrate=60000000`: Display-Ausrichtung (je nach Montage `0`, `90`, `180`, `270`) und SPI-Takt.

> **Hinweis zur Joystick-Achsenzuordnung:** In `hardware_tests/joystick_test.py` werden die Kanäle `0–3` direkt ausgelesen. In `src/snake_game.py` sind die Kanäle pro Spieler (`0`/`1` bzw. `2`/`3`) passend zur physischen Verkabelung getauscht.

---

## Dokumentation

Die vollständige Projektarbeit inklusive aller Schaltbilder und Aufbau-Fotos befindet sich unter [`docs/Bechtloff_Yalda_RaspberryProjekt.docx`](docs/Bechtloff_Yalda_RaspberryProjekt.docx).

---

## Autoren & Lizenz

Entwickelt von **Roger Bechtloff** & **Manuel Yalda** (April 2026).  
Veröffentlicht unter der [MIT-Lizenz](LICENSE).
