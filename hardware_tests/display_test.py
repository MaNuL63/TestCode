"""Funktionstest für das 2,8"-TFT-SPI-Display mit ST7789-Treiber."""

import board
import digitalio
from adafruit_rgb_display import st7789
from PIL import Image, ImageDraw

# Display-Auflösung im Querformat (Landscape)
WIDTH = 320
HEIGHT = 240


def main():
    print("Initialisiere ST7789-Display-Test...")

    # SPI-Schnittstelle für die Kommunikation mit dem Display initialisieren
    spi = board.SPI()

    # GPIO-Pins für Chip Select, Data/Command und Reset definieren
    cs_pin = digitalio.DigitalInOut(board.D6)
    dc_pin = digitalio.DigitalInOut(board.D24)
    reset_pin = digitalio.DigitalInOut(board.D25)

    # ST7789-Display-Treiber instanziieren (Rotation je nach Montage anpassen)
    disp = st7789.ST7789(
        spi,
        rotation=90,
        width=240,
        height=320,
        x_offset=0,
        y_offset=0,
        cs=cs_pin,
        dc=dc_pin,
        rst=reset_pin,
        baudrate=24000000,
    )

    # Testbild erzeugen: grüner Hintergrund mit schwarzem Rahmen und zentriertem Text
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=(0, 255, 0))
    draw.rectangle((0, 0, WIDTH - 1, HEIGHT - 1), outline=(0, 0, 0), width=10)
    draw.text((WIDTH // 2 - 40, HEIGHT // 2), "ST7789 TEST", fill="black")

    # Testbild an das Display senden (bei ValueError explizite Rotation als Fallback)
    try:
        disp.image(image)
        print("Display-Test erfolgreich.")
    except ValueError:
        print("Standard-Ausrichtung fehlgeschlagen, verwende explizite Rotation (90°)...")
        disp.image(image, rotation=90)
        print("Display-Test mit Fallback-Rotation erfolgreich.")


if __name__ == "__main__":
    main()
