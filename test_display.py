"""Exercise terminal output, including characters left over from previous screens."""
import io
import re
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from test_campaign import Game, hero
import cartography
import map as ui
import panels

ANSI = re.compile(r"\033\[([?0-9;]*)([A-Za-z])")


def replay(output, width, height):
    """Replay cursor moves and printable text on a fixed-size terminal."""
    screen = [[" "] * width for _ in range(height)]
    x = y = 0
    start = 0
    for code in ANSI.finditer(output + "\033[0m"):
        for char in output[start:code.start()]:
            if not (0 <= x < width and 0 <= y < height):
                raise AssertionError(f"Output overflow at {x}, {y}")
            screen[y][x] = char
            x += 1
        if code[2] == "H":
            y, x = (int(v)-1 for v in code[1].split(";")) if code[1] else (0, 0)
        start = code.end()
    return "\n".join("".join(row) for row in screen)


def dimensions(width, height):
    return patch.multiple(ui, VIEW_WIDTH=width, VIEW_HEIGHT=height,
                          MAP_WIDTH=width-32, MAP_HEIGHT=height-4,
                          MAP_INNER_WIDTH=width-34, MAP_INNER_HEIGHT=height-6)


def reedwick(width, height):
    g = Game(hero(), 770512397)
    keys = iter("\r\r\x08")
    screens = []

    def key():
        screens.append(replay(output.getvalue(), width, height))
        return next(keys)

    with dimensions(width, height), redirect_stdout(io.StringIO()) as output, patch("map.get_key", key):
        panels.draw(g)
        panels.visit(g)
        panels.draw(g)
        screens.append(replay(output.getvalue(), width, height))
    return screens


class DisplayTests(unittest.TestCase):
    def test_replace_town_with_dialogue(self):
        for width, height in [(80, 24), (120, 30), (141, 41)]:
            town, dialogue, back, world = reedwick(width, height)
            self.assertIn("Kit the peddler", town)
            self.assertIn("Kit the peddler", back)
            self.assertNotIn("peddler", dialogue)
            self.assertNotIn("Jobs", dialogue)
            self.assertNotIn("W/S select", dialogue)
            self.assertEqual(dialogue.count("Fen"), 1)
            self.assertEqual(dialogue.count("Enter continue"), 1)
            self.assertIn("The Saint took", dialogue)
            self.assertNotIn("Continue", world)
            self.assertEqual(world.count("@"), 1)
            for screen in (town, dialogue, back, world):
                self.assertIn("Main Hand: Longsword", screen)
                for row in screen.splitlines()[1:height-5]:
                    self.assertEqual(row[width-33], "│")

    def test_camera_edges_and_generation(self):
        g = Game(hero(), 42)
        grid = g.world.get_chunk(0, 0)
        ids = [[t.id for t in row] for row in grid]
        rng = g.rng.getstate()
        for pos in [(1, 1), (44, 25), g.pos]:
            for width, height in [(46, 18), (86, 24), (107, 35)]:
                lines = [ANSI.sub("", row) for row in cartography.rows(g.world, pos, width, height)]
                self.assertEqual(len(lines), height)
                self.assertTrue(all(len(row) == width for row in lines))
                self.assertEqual("".join(lines).count("@"), 1)
        self.assertEqual(ids, [[t.id for t in row] for row in grid])
        self.assertEqual(g.rng.getstate(), rng)

    def test_level_panel_and_health_bars(self):
        from healthbar import HealthBar
        g = Game(hero(), 12)
        g.reward(0, 100)
        strength = g.p.stats["strength"]
        with dimensions(80, 24), redirect_stdout(io.StringIO()) as out, patch("map.get_key", side_effect=["\r", "\r", "q"]):
            panels.allocate(g)
        self.assertEqual(g.p.stats["strength"], strength+1)
        self.assertEqual(g.p.stat_points, 1)
        self.assertIn("1 point", replay(out.getvalue(), 80, 24))
        self.assertEqual(HealthBar.meter(-5, 10, 4, plain=True), "[----]")
        self.assertEqual(HealthBar.meter(12, 10, 4, plain=True), "[####]")
        for foe in panels.duel.TRAITS:
            g.challenge(foe)
            b = g.fight
            b.hp -= 3
            b.turn = 3
            with dimensions(80, 24), redirect_stdout(io.StringIO()) as output:
                panels.sidebar(g)
                panels.duel.draw_turn(b, 1, "", (0, -3))
            screen = replay(output.getvalue(), 80, 24)
            self.assertIn("VS", screen)
            self.assertIn("-3 HP", screen)
            self.assertIn(f"HP {b.hp}/{b.max_hp}", screen)
            self.assertIn(HealthBar.symbol_remaining, screen)
            if b.charged:
                self.assertIn("CHARGE > GUARD", screen)

    def test_inventory_stats_and_row_identity(self):
        import character
        from items import Items
        for width, height in [(80, 24), (120, 30)]:
            p = hero()
            p.add_item(Items("Health Potion", "consumable", 3))
            p.add_item(Items("Blade", "weapon", 1, "main hand", hitDie="1d6"))
            selected = Items("Blade", "weapon", 1, "main hand", hitDie="2d6")
            p.add_item(selected)
            pack = [item for item in p.inventory if item.type != "currency"]
            keys = [b"s"]*pack.index(selected) + [b"\r", b"y", b"\r", b"\x08"]
            with (patch.object(character, "msvcrt", create=True) as keyboard,
                  patch("character.clear_screen"), redirect_stdout(io.StringIO()) as out):
                keyboard.getch.side_effect = keys
                character.open_inventory(p, width, height)
            self.assertIs(p.equipped_slots["main hand"], selected)
            self.assertIn("Health Potion x2", out.getvalue())
            self.assertIn("Blade  2d6 DMG", out.getvalue())
            self.assertIn("Equipped: Longsword  1d8 DMG", out.getvalue())
            self.assertIn("Chain Mail  +4 AC", out.getvalue())
            self.assertLessEqual(max(map(len, out.getvalue().splitlines())), width)

    def test_scroll_in_short_window(self):
        g = Game(hero(), 7)
        detail = "\n".join(f"Long text number {n}" for n in range(13)) + "\nEnd"
        with dimensions(80, 24), redirect_stdout(io.StringIO()) as out, patch("map.get_key", side_effect=["s", "\r"]):
            panels.Menu(g).notice(detail)
        screen = replay(out.getvalue(), 80, 24)
        self.assertIn("Lines 2-14 of 14", screen)
        self.assertIn("End   ", screen)
        self.assertNotIn("Long text number 0", screen)

