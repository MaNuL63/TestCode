"""2-Spieler-Snake-Spiel für den Raspberry Pi 5.

Hardware:
- 2,8"-TFT-SPI-Display (ST7789, 320x240)
- 2 analoge Joysticks über ADS1115 (I2C)
- Aktiver Buzzer (GPIO 23) und rote LED (GPIO 17) für Game-Over-Feedback
"""

import random
import time

import adafruit_ads1x15.ads1115 as ADS
import board
import busio
import digitalio
from adafruit_ads1x15.analog_in import AnalogIn
from adafruit_rgb_display import st7789
from gpiozero import LED, Buzzer
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Spielkonfiguration und Konstanten
# ---------------------------------------------------------------------------

# Display-Auflösung (Querformat) und Raster-Blockgröße in Pixeln
WIDTH, HEIGHT = 320, 240
BLOCK_SIZE = 8

# Schwellenwerte für die Joystick-Erkennung (Totzone zwischen LOW_THR und HIGH_THR)
LOW_THR = 10000
HIGH_THR = 20000

# Farbdefinitionen im RGB-Format
COLOR_BG = (0, 0, 0)
COLOR_P1 = (0, 255, 0)
COLOR_P2 = (0, 100, 255)
COLOR_FOOD = (255, 255, 0)

# Bewegungsintervall in Sekunden (bestimmt die Spielgeschwindigkeit)
MOVE_DELAY = 0.12

# GPIO-Pin-Konfiguration
TFT_CS_PIN = board.D6
TFT_DC_PIN = board.D24
TFT_RESET_PIN = board.D25
RED_LED_PIN = 17
BUZZER_PIN = 23


def init_hardware():
    """Initialisiert Display (SPI), ADS1115/Joysticks (I2C) sowie LED und Buzzer (GPIO)."""
    # SPI-Bus und ST7789-Display mit 60 MHz Baudrate für flüssige Bildausgabe konfigurieren
    spi = board.SPI()
    cs_pin = digitalio.DigitalInOut(TFT_CS_PIN)
    dc_pin = digitalio.DigitalInOut(TFT_DC_PIN)
    reset_pin = digitalio.DigitalInOut(TFT_RESET_PIN)

    disp = st7789.ST7789(
        spi,
        rotation=270,
        width=240,
        height=320,
        cs=cs_pin,
        dc=dc_pin,
        rst=reset_pin,
        baudrate=60000000,
    )

    # I2C-Bus und ADS1115 (860 SPS) für die Joystick-Eingabe initialisieren
    i2c = busio.I2C(board.SCL, board.SDA)
    ads = ADS.ADS1115(i2c, data_rate=860)

    # Analoge Joystick-Kanäle zuweisen (X/Y entsprechend physischer Verkabelung getauscht)
    joysticks = {
        "j1_x": AnalogIn(ads, 1),
        "j1_y": AnalogIn(ads, 0),
        "j2_x": AnalogIn(ads, 3),
        "j2_y": AnalogIn(ads, 2),
    }

    # LED und Buzzer als Game-Over-Aktoren initialisieren und zurücksetzen
    red_led = LED(RED_LED_PIN)
    buzzer = Buzzer(BUZZER_PIN)
    red_led.off()
    buzzer.off()

    return disp, joysticks, red_led, buzzer


def get_direction(vx, vy, last_dir, pending_dir=None):
    """Wertet analoge Joystick-Rohwerte aus und gibt die nächste Bewegungsrichtung zurück.

    Prüft gegen die zuletzt ausgeführte Richtung (`last_dir`), um schnelle
    180-Grad-Richtungswechsel innerhalb eines Bewegungsintervalls zu verhindern,
    und berücksichtigt die verkabelungsbedingte Achseninvertierung.
    """
    if pending_dir is None:
        pending_dir = last_dir

    if vx > HIGH_THR and last_dir != (BLOCK_SIZE, 0):
        return (-BLOCK_SIZE, 0)
    if vx < LOW_THR and last_dir != (-BLOCK_SIZE, 0):
        return (BLOCK_SIZE, 0)
    if vy < LOW_THR and last_dir != (0, BLOCK_SIZE):
        return (0, -BLOCK_SIZE)
    if vy > HIGH_THR and last_dir != (0, -BLOCK_SIZE):
        return (0, BLOCK_SIZE)
    return pending_dir


def spawn_food(occupied=()):
    """Erzeugt eine zufällige, unbelegte Futterposition auf dem Spielraster."""
    occupied_set = set(occupied)
    free_cells = [
        (x, y)
        for x in range(0, WIDTH, BLOCK_SIZE)
        for y in range(0, HEIGHT, BLOCK_SIZE)
        if (x, y) not in occupied_set
    ]
    if not free_cells:
        return (
            random.randrange(0, WIDTH, BLOCK_SIZE),
            random.randrange(0, HEIGHT, BLOCK_SIZE),
        )
    return random.choice(free_cells)


def move_snake(snake, head, food, score, other_snake=()):
    """Bewegt eine Schlange um ein Feld und prüft auf Nahrungsaufnahme."""
    snake.insert(0, head)
    if head == food:
        score += 1
        food = spawn_food(tuple(snake) + tuple(other_snake))
    else:
        snake.pop()
    return snake, food, score


def reset_game():
    """Setzt den Spielzustand auf die Ausgangskonfiguration zurück."""
    snake1 = [(32, 120), (24, 120), (16, 120)]
    snake2 = [(288, 120), (296, 120), (304, 120)]
    return {
        "snake1": snake1,
        "dir1": (BLOCK_SIZE, 0),
        "last_dir1": (BLOCK_SIZE, 0),
        "snake2": snake2,
        "dir2": (-BLOCK_SIZE, 0),
        "last_dir2": (-BLOCK_SIZE, 0),
        "food": spawn_food(snake1 + snake2),
        "score1": 0,
        "score2": 0,
    }


def game_over_sequence(disp, red_led, buzzer, winner_text):
    """Aktiviert LED und Buzzer und zeigt den Game-Over-Bildschirm auf dem Display an."""
    red_led.on()
    buzzer.on()
    time.sleep(0.5)
    buzzer.off()

    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=(50, 0, 0))
    draw.text((WIDTH // 2 - 40, HEIGHT // 2 - 20), "GAME OVER!", fill=(255, 255, 255))
    draw.text((WIDTH // 2 - 50, HEIGHT // 2 + 10), winner_text, fill=(255, 255, 0))
    disp.image(img)

    time.sleep(3)
    red_led.off()


def render_frame(disp, image, draw, state):
    """Zeichnet Spielfeld, Futter, beide Schlangen sowie den Punktestand."""
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=COLOR_BG)
    draw.rectangle(
        (
            state["food"][0],
            state["food"][1],
            state["food"][0] + BLOCK_SIZE - 1,
            state["food"][1] + BLOCK_SIZE - 1,
        ),
        fill=COLOR_FOOD,
    )

    for snake, color in ((state["snake1"], COLOR_P1), (state["snake2"], COLOR_P2)):
        for segment in snake:
            draw.rectangle(
                (
                    segment[0],
                    segment[1],
                    segment[0] + BLOCK_SIZE - 1,
                    segment[1] + BLOCK_SIZE - 1,
                ),
                fill=color,
            )

    draw.text((5, 5), f"P1: {state['score1']}", fill=COLOR_P1)
    draw.text((WIDTH - 45, 5), f"P2: {state['score2']}", fill=COLOR_P2)
    disp.image(image)


def main():
    print("Initialisiere Hardware...")
    disp, joysticks, red_led, buzzer = init_hardware()

    state = reset_game()
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)
    last_move_time = time.time()

    print("Spiel gestartet. Drücke STRG+C zum Beenden.")

    try:
        while True:
            # Analoge Joystick-Werte beider Spieler auslesen
            v1x, v1y = joysticks["j1_x"].value, joysticks["j1_y"].value
            v2x, v2y = joysticks["j2_x"].value, joysticks["j2_y"].value

            state["dir1"] = get_direction(v1x, v1y, state["last_dir1"], state["dir1"])
            state["dir2"] = get_direction(v2x, v2y, state["last_dir2"], state["dir2"])

            # Spiellogik und Rendering nur im definierten Bewegungsintervall ausführen
            if time.time() - last_move_time >= MOVE_DELAY:
                head1 = (
                    (state["snake1"][0][0] + state["dir1"][0]) % WIDTH,
                    (state["snake1"][0][1] + state["dir1"][1]) % HEIGHT,
                )
                head2 = (
                    (state["snake2"][0][0] + state["dir2"][0]) % WIDTH,
                    (state["snake2"][0][1] + state["dir2"][1]) % HEIGHT,
                )
                state["last_dir1"] = state["dir1"]
                state["last_dir2"] = state["dir2"]

                # Kollisionserkennung (Selbst-, Gegner- und Frontalkollision)
                dead1 = head1 in state["snake1"] or head1 in state["snake2"]
                dead2 = head2 in state["snake2"] or head2 in state["snake1"]
                if head1 == head2:
                    dead1 = dead2 = True

                if dead1 or dead2:
                    if dead1 and dead2:
                        msg = "Unentschieden!"
                    elif dead1:
                        msg = "P2 gewinnt!"
                    else:
                        msg = "P1 gewinnt!"

                    game_over_sequence(disp, red_led, buzzer, msg)
                    state = reset_game()
                    last_move_time = time.time()
                    continue

                state["snake1"], state["food"], state["score1"] = move_snake(
                    state["snake1"], head1, state["food"], state["score1"], state["snake2"]
                )
                state["snake2"], state["food"], state["score2"] = move_snake(
                    state["snake2"], head2, state["food"], state["score2"], state["snake1"]
                )

                render_frame(disp, image, draw, state)
                last_move_time = time.time()

            time.sleep(0.001)

    except KeyboardInterrupt:
        pass
    finally:
        red_led.off()
        buzzer.off()
        print("\nSpiel beendet.")


if __name__ == "__main__":
    main()