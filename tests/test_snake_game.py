"""Hardware-unabhängige Unit-Tests für die Spiellogik in src/snake_game.py."""

import importlib
import sys
import types
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def _load_snake_game_with_mocks():
    """Importiert snake_game ohne echte Raspberry-Pi-Hardware-Bibliotheken."""
    board_mod = types.ModuleType("board")
    board_mod.D6 = 6
    board_mod.D24 = 24
    board_mod.D25 = 25
    board_mod.SCL = 3
    board_mod.SDA = 2

    busio_mod = types.ModuleType("busio")
    digitalio_mod = types.ModuleType("digitalio")

    rgb_pkg = types.ModuleType("adafruit_rgb_display")
    rgb_pkg.st7789 = types.ModuleType("adafruit_rgb_display.st7789")

    ads_pkg = types.ModuleType("adafruit_ads1x15")
    ads_mod = types.ModuleType("adafruit_ads1x15.ads1115")
    analog_in_mod = types.ModuleType("adafruit_ads1x15.analog_in")
    analog_in_mod.AnalogIn = object
    ads_pkg.ads1115 = ads_mod

    gpiozero_mod = types.ModuleType("gpiozero")
    gpiozero_mod.LED = object
    gpiozero_mod.Buzzer = object

    mocks = {
        "board": board_mod,
        "busio": busio_mod,
        "digitalio": digitalio_mod,
        "adafruit_rgb_display": rgb_pkg,
        "adafruit_rgb_display.st7789": rgb_pkg.st7789,
        "adafruit_ads1x15": ads_pkg,
        "adafruit_ads1x15.ads1115": ads_mod,
        "adafruit_ads1x15.analog_in": analog_in_mod,
        "gpiozero": gpiozero_mod,
    }

    for name, mod in mocks.items():
        sys.modules.setdefault(name, mod)

    return importlib.import_module("snake_game")


snake_game = _load_snake_game_with_mocks()

CENTER = 13500
LOW = 5000
HIGH = 25000
B = snake_game.BLOCK_SIZE


class TestSnakeGameLogic(unittest.TestCase):
    def test_deadzone_keeps_pending_direction(self):
        self.assertEqual(
            snake_game.get_direction(CENTER, CENTER, (B, 0), (0, -B)),
            (0, -B),
        )

    def test_basic_directions_with_inverted_axes(self):
        # X > HIGH -> links, X < LOW -> rechts, Y < LOW -> hoch, Y > HIGH -> runter
        self.assertEqual(snake_game.get_direction(HIGH, CENTER, (0, B)), (-B, 0))
        self.assertEqual(snake_game.get_direction(LOW, CENTER, (0, B)), (B, 0))
        self.assertEqual(snake_game.get_direction(CENTER, LOW, (B, 0)), (0, -B))
        self.assertEqual(snake_game.get_direction(CENTER, HIGH, (B, 0)), (0, B))

    def test_prevents_direct_180_degree_reversal(self):
        self.assertEqual(snake_game.get_direction(HIGH, CENTER, (B, 0)), (B, 0))
        self.assertEqual(snake_game.get_direction(LOW, CENTER, (-B, 0)), (-B, 0))
        self.assertEqual(snake_game.get_direction(CENTER, LOW, (0, B)), (0, B))
        self.assertEqual(snake_game.get_direction(CENTER, HIGH, (0, -B)), (0, -B))

    def test_prevents_rapid_double_turn_180_self_collision(self):
        # Schlange bewegt sich nach rechts; Spieler drückt vor dem nächsten Tick
        # zuerst Hoch und direkt danach Links -> Links muss blockiert werden, Hoch bleibt aktiv.
        last_dir = (B, 0)
        pending = snake_game.get_direction(CENTER, LOW, last_dir, last_dir)
        self.assertEqual(pending, (0, -B))

        pending = snake_game.get_direction(HIGH, CENTER, last_dir, pending)
        self.assertEqual(pending, (0, -B))

    def test_spawn_food_avoids_occupied_cells(self):
        all_cells = [
            (x, y)
            for x in range(0, snake_game.WIDTH, B)
            for y in range(0, snake_game.HEIGHT, B)
        ]
        only_free = all_cells[-1]
        occupied = all_cells[:-1]

        self.assertEqual(snake_game.spawn_food(occupied), only_free)

    def test_move_snake_normal_and_eat(self):
        snake = [(32, 120), (24, 120), (16, 120)]
        other = [(288, 120), (296, 120), (304, 120)]
        food = (80, 80)

        # Normale Bewegung ohne Futter
        snake, new_food, score = snake_game.move_snake(snake, (40, 120), food, 0, other)
        self.assertEqual(snake, [(40, 120), (32, 120), (24, 120)])
        self.assertEqual(new_food, food)
        self.assertEqual(score, 0)

        # Bewegung auf das Futter -> Wachstum + Punkt + neues freies Futter
        snake, new_food, score = snake_game.move_snake(snake, food, food, score, other)
        self.assertEqual(len(snake), 4)
        self.assertEqual(snake[0], food)
        self.assertEqual(score, 1)
        self.assertNotIn(new_food, snake)
        self.assertNotIn(new_food, other)

    def test_reset_game_initial_state(self):
        state = snake_game.reset_game()
        self.assertEqual(state["score1"], 0)
        self.assertEqual(state["score2"], 0)
        self.assertEqual(state["dir1"], state["last_dir1"])
        self.assertEqual(state["dir2"], state["last_dir2"])
        self.assertNotIn(state["food"], state["snake1"])
        self.assertNotIn(state["food"], state["snake2"])


if __name__ == "__main__":
    unittest.main()
