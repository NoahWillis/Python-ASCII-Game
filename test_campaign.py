import contextlib
import io
import json
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC))
from archive import load, save, snapshot
from campaign import Game, initialize
from depths import STRIDE
from character import player, classes, races
from items import Items
from vale import DIRECTIONS, Vale, corridors, DEPTHS
from terminal import play

SAFE = "=+VTHCRDF*"


def hero(name="Fighter", race="Human"):
    p = player("Ash", name, race, 1)
    for stat, value in zip(p.stats, [15, 14, 13, 12, 10, 8]):
        p.stats[stat] += value
    initialize(p)
    p.hit_points = p.max_hit_points
    return p


def paths(world, start):
    routes = {start: ""}
    queue = [start]
    for x, y in queue:
        for key, (dx, dy) in DIRECTIONS.items():
            pos = x+dx, y+dy
            if pos not in routes and world.tile(*pos).id in SAFE:
                routes[pos] = routes[x, y] + key
                queue.append(pos)
    return routes


def walk(g, site):
    for key in paths(g.world, g.pos)[g.world.sites[site]]:
        g.move(key)
    assert g.site == site


def direction(g, room):
    return next(key for key, dest in g.links.items() if dest == room)


def strategy(b):
    if b.charged:
        return "g"
    if b.p.hit_points <= 8 and any(i.name == "Health Potion" for i in b.p.inventory):
        return "p"
    if b.p.mana_points >= 2 and b.name in ("Witch", "Skeleton"):
        return "m"
    return "a"


class CampaignTests(unittest.TestCase):
    def test_routes_and_return_corridors(self):
        for seed in range(100):
            world = Vale(seed)
            self.assertTrue(set(world.sites.values()) <= paths(world, world.sites["Reedwick"]).keys())
            for site in DEPTHS:
                links = corridors(seed, site)
                self.assertEqual(len(links), 7)
                for room, exits in links.items():
                    for key, dest in exits.items():
                        self.assertEqual(links[dest][dict(zip("wasd", "sdwa"))[key]], room)
        self.assertEqual(Vale(123).sites, Vale(123).sites)
        self.assertNotEqual(Vale(123).sites, Vale(124).sites)

    def test_points_and_legacy_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"campaign"
            g = Game(hero(), 42, layout=1)
            g.reward(0, 301)
            self.assertEqual(g.p.stat_points, 4)
            old = snapshot(g)
            old["version"] = 1
            del old["layout"], old["hero"]["stat_points"], old["camps"]
            payload = json.dumps(old)
            path.write_text(json.dumps([hashlib.sha256(payload.encode()).hexdigest(), payload]))
            h = load(path)
            self.assertEqual(h.world.sites["Salt Cave"], (9, 7))
            self.assertEqual(h.p.stat_points, 4)
            self.assertFalse(h.p.increase_stat("luck"))
            hp, ac = h.p.max_hit_points, h.p.armor_class
            for stat in ("dexterity", "constitution", "constitution"):
                self.assertTrue(h.p.increase_stat(stat))
            self.assertEqual(h.p.max_hit_points, hp+1)
            self.assertEqual(h.p.armor_class, ac+1)
            save(h, path)
            restored = load(path)
            self.assertEqual(restored.p.stat_points, 1)
            self.assertEqual(restored.p.max_hit_points, hp+1)
            self.assertEqual(restored.p.armor_class, ac+1)
            self.assertTrue(restored.p.increase_stat("strength"))
            self.assertFalse(restored.p.increase_stat("strength"))

    def test_cross_chunks_camp_and_save(self):
        g = Game(hero(), 72)
        self.assertGreater(g.world.sites["Highglass"][0], 100)
        self.assertLess(g.world.sites["Salt Cave"][1], 0)
        for x in range(-225, 226):
            self.assertFalse(g.world.tile(x, 25).blocked)
        g.p.player_x, g.p.player_y = -224, 25
        g.move("a")
        self.assertIn((-225, 25), g.camps)
        g.p.hit_points = 1
        g.enter()
        self.assertEqual(g.p.hit_points, g.p.max_hit_points)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"camp"
            save(g, path)
            h = load(path)
            self.assertEqual(h.pos, (-225, 25))
            h.travel("Reedwick")
            h.travel("Camp (-225, 25)")
            self.assertEqual(h.pos, g.pos)
        before = g.world.get_chunk(-5, 0)
        for cx in range(40):
            g.world.get_chunk(cx, 1)
        self.assertLessEqual(len(g.world.loaded), 36)
        self.assertEqual(before, g.world.get_chunk(-5, 0))
        self.assertTrue(any(tile.id == "X" and tile.blocked for row in before for tile in row))

    def test_creation(self):
        for c in classes:
            for race in races:
                p = hero(c, race)
                self.assertTrue(p.equipped_slots["main hand"])
                self.assertEqual(len(p.equipment), sum(bool(i) for i in p.equipped_slots.values()))
                self.assertFalse(set(p.inventory) & set(p.equipment))

    def test_trade(self):
        g = Game(hero(), 1)
        g.travel("Highglass")
        g.buy("Chime Blade")
        self.assertEqual(g.gold, 10)
        g.buy("Oak Shield")
        self.assertEqual(g.gold, 1)
        new = g.p.inventory[-1]
        old = g.p.equipped_slots["offhand"]
        ac = g.p.armor_class
        g.use(new)
        self.assertIn(old, g.p.inventory)
        self.assertEqual(ac, g.p.armor_class)
        g.sell(new)
        self.assertEqual(g.gold, 1)
        g.sell(old)
        g.sell(old)
        self.assertEqual(g.gold, 3)
        g.use(new)
        self.assertEqual(g.p.armor_class, ac-2)
        self.assertTrue(g.pay(3))
        self.assertFalse(g.pay(1))
        g.reward(5, 301)
        self.assertEqual((g.gold, g.p.level, g.p.experience), (5, 3, 1))

    def test_visible_enemies_and_retreat(self):
        from cartography import cell
        from vale import HOSTILES
        g = Game(hero(), 123)
        world = g.world
        world.get_chunk(-1, 0)
        positions = world.enemies[-1, 0].copy()
        self.assertTrue(positions)
        for (x, y), name in positions.items():
            self.assertIn(world.tile(x, y).id, ".t:',")
            self.assertEqual(cell(world, x, y, g.pos)[1][-1], HOSTILES[name])
        (x, y), name = next(iter(positions.items()))
        for key, (dx, dy) in DIRECTIONS.items():
            if not world.tile(x-dx, y-dy).blocked:
                break
        start = (x-dx, y-dy)
        g.p.player_x, g.p.player_y = start
        self.assertIn(name, g.adjacent_enemy())
        g.move(key)
        self.assertEqual(g.fight.name, name)
        self.assertEqual(g.pos, start)
        g.fight.outcome = "fled"
        g.finish()
        self.assertEqual(g.pos, start)
        self.assertEqual(world.enemy_at(x, y), name)
        g.move(key)
        g.fight.outcome = "won"
        g.finish()
        self.assertEqual(g.pos, (x, y))
        self.assertIsNone(world.enemy_at(x, y))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"world"
            save(g, path)
            h = load(path)
            self.assertIsNone(h.world.enemy_at(x, y))
            self.assertEqual(h.world.enemies[-1, 0], positions)
            h.p.player_x, h.p.player_y = start
            with patch.object(h.rng, "randrange", return_value=0):
                h.move(key)
            self.assertIsNone(h.fight)

    def test_stack_trade_use_and_migration(self):
        g = Game(hero(), 2)
        def potions(game):
            return [i for i in game.p.inventory if i.name == "Health Potion"]
        g.buy("Health Potion")
        self.assertEqual([i.current_stack for i in potions(g)], [2])
        g.sell(potions(g)[0])
        self.assertEqual((potions(g)[0].current_stack, g.gold), (1, 8))
        for _ in range(3):
            g.p.inventory.append(Items("Health Potion", "consumable", 3))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"hero"
            save(g, path)
            h = load(path)
            self.assertEqual([i.current_stack for i in potions(h)], [4])
            h.p.hit_points = 1
            h.use(potions(h)[0])
            self.assertEqual(potions(h)[0].current_stack, 3)
            h.p.hit_points = 1
            h.challenge("Spider")
            h.fight.first = True
            with patch.object(h.fight, "roll", return_value=1):
                h.fight.round("p")
            self.assertEqual(potions(h)[0].current_stack, 2)
            self.assertGreater(h.p.hit_points, 1)
            for _ in range(98):
                h.p.add_item(Items("Health Potion", "consumable", 3))
            self.assertEqual([i.current_stack for i in potions(h)], [99, 1])

    def test_battle(self):
        g = Game(hero(), 6)
        g.challenge("Bell Saint")
        b = g.fight
        b.turn = 3
        hp = b.hp
        b.poison = True
        b.round("g")
        self.assertEqual(b.hp, hp-7)
        self.assertFalse(b.poison)
        b.first = True
        with patch.object(b, "roll", return_value=20):
            b.round("a")
            self.assertIn("CRIT", b.log[0])
            b.round("f")
        self.assertEqual(b.outcome, "fled")
        g.finish()
        g.challenge("Spider")
        g.p.hit_points = 1
        g.fight.poison = True
        g.fight.round("a")
        self.assertEqual(g.fight.outcome, "lost")
        g.finish()
        self.assertEqual(g.gold, 7)
        self.assertEqual(g.p.hit_points, g.p.max_hit_points)

    def test_jobs(self):
        g = Game(hero(), 2)
        g.job("Post")
        walk(g, "Latchford")
        g.job("Post")
        self.assertIn("ally", g.flags)
        g.job("Strike")
        walk(g, "Old Ferry")
        g.enter()
        walk(g, "Latchford")
        g.job("Strike", "expose")
        self.assertEqual(g.price("Health Potion"), 3)
        gold = g.gold
        g.job("Strike", "hide")
        self.assertEqual(g.gold, gold)
        self.assertEqual(g.jobs["Strike"], "done")

    def test_bribe_and_retrieval(self):
        g = Game(hero(), 77)
        walk(g, "Latchford")
        g.job("Strike")
        walk(g, "Old Ferry")
        g.enter()
        walk(g, "Latchford")
        g.job("Strike", "hide")
        self.assertEqual(g.jobs["Strike"], "failed")
        self.assertEqual(g.gold, 25)
        self.assertEqual(g.price("Health Potion"), 4)
        walk(g, "Highglass")
        g.job("Salvage")
        g.job("Salvage")
        self.assertEqual(g.jobs["Salvage"], "active")
        g.flags.add("Salt Cave/vault")
        g.job("Salvage")
        self.assertEqual(g.jobs["Salvage"], "done")

    def test_classic_import(self):
        from archive import import_classic
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"hero.txt"
            path.write_text("Name: Rain\nClass: Fighter\nRace: Human\nLevel: 1\n"
                            "Hit Points: 8\nMana Points: 2\nExperience: 12\n"
                            "Stats: strength=12, dexterity=10, constitution=11, intelligence=12, wisdom=10, charisma=11\n"
                            "Inventory: Gold Coin|currency|7|9999|||None\n"
                            "Equipment: Shield|equipment|1|1|offhand||2\n")
            before = path.read_bytes()
            g = import_classic(path)
            self.assertEqual(g.gold, 7)
            self.assertEqual(g.p.armor_class, 12)
            self.assertEqual(g.p.experience, 12)
            self.assertEqual(path.read_bytes(), before)

    def test_save_and_damage(self):
        g = Game(hero(), 2)
        g.talk()
        g.job("Post")
        walk(g, "Salt Cave")
        g.enter()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"save"
            save(g, path)
            h = load(path)
            self.assertEqual(snapshot(g), snapshot(h))
            self.assertEqual(g.rng.random(), h.rng.random())
            self.assertIn(h.p.equipped_slots["main hand"], h.p.equipment)
            g.challenge("Wolf")
            with self.assertRaises(ValueError):
                save(g, path)
            self.assertEqual(load(path).room, "gate")
            path.write_text(path.read_text().replace("Ash", "Alex"))
            with self.assertRaises(ValueError):
                load(path)

    def test_original_screens(self):
        import character
        import panels
        keys = list(b"Ash\r" + b"s\r" + b"ssss\r" + b"y\r3" + b"\r\r" + b"s\r\r"*5)
        with (patch.object(character, "msvcrt", create=True) as keyboard,
              patch("character.clear_screen"), patch("builtins.input", return_value=""),
              contextlib.redirect_stdout(io.StringIO()) as out):
            keyboard.getch.side_effect = [bytes([k]) for k in keys]
            p = player.create_new_game(player, 100, 36, False)
            self.assertEqual((p.char_race, p.char_class), ("Elf", "Fighter"))
            initialize(p)
            g = Game(p, 42)
            p.hit_points = 1
            keyboard.getch.side_effect = [b"s", b"\r", b"y", b"\r", b"\x08"]
            character.open_inventory(p, 100, 36)
            self.assertGreater(p.hit_points, 1)
            self.assertFalse(any(i.name == "Health Potion" for i in p.inventory))
            with (patch("map.get_key", side_effect=iter("\r\r\r\x08j\rq")),
                  patch("panels.clear_screen"), patch("panels.save") as checkpoint):
                panels.play(g, False)
                checkpoint.assert_called_once_with(g)
            self.assertEqual(g.stage, 1)
            for label in ["Character Creation", "Equipment", "Quest Journal", "Description", "Main Hand"]:
                self.assertIn(label, out.getvalue())

    def test_windows_boss_and_riddle(self):
        import panels
        g = Game(hero(), 42)
        g.talk()
        walk(g, "Salt Cave")
        g.enter()
        def keys():
            for room in ["guard", "trap", "riddle", "boss"]:
                yield from direction(g, room)*STRIDE
                if g.fight:
                    while g.fight:
                        yield "\r"
                    yield "\r"
                if room == "riddle":
                    yield "\r"
                    yield "\r"
            yield "q"
        with (patch("map.get_key", side_effect=keys()), patch("panels.save"),
              patch("panels.clear_screen"), contextlib.redirect_stdout(io.StringIO())):
            panels.play(g, False)
        self.assertEqual(g.stage, 2)

    def test_launcher(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(SRC/"start_main.py"), "--plain"],
                                    cwd=tmp, input="load\nnew\nAsh\n\n\n\n\n42\ne\ntalk\n\nq\nload\nq\nquit\n",
                                    text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Cannot open", result.stdout)
            self.assertIn("THE HOLLOW BELL [2/7]", result.stdout)

    def test_full_console_campaign(self):
        for ending in ("return", "bind"):
            g = Game(hero(), 42)
            def commands():
                yield "e"
                yield "talk"
                yield "jobs"
                yield "1"
                yield ""
                for site, town in zip(DEPTHS, ["Latchford", "Highglass", "Highglass"]):
                    for key in paths(g.world, g.pos)[g.world.sites[site]]:
                        yield key
                    yield "e"
                    for room in ["guard", "key", "guard", "trap", "vault", "trap", "riddle", "boss"]:
                        yield from direction(g, room)*STRIDE
                        while g.fight:
                            yield strategy(g.fight)
                        self.assertEqual(g.room, room)
                        if room == "key":
                            yield "r"
                            gold = g.gold
                            yield "r"
                            self.assertEqual(g.gold, gold)
                        if room == "riddle":
                            yield "wrong"
                            key = direction(g, "boss")
                            yield from key*4
                            self.assertEqual(g.room, "passage")
                            yield from dict(zip("wasd", "sdwa"))[key]*3
                            self.assertEqual(g.inside, g.dungeon.centers["riddle"])
                            yield DEPTHS[site][3]
                    yield "x"
                    for key in paths(g.world, g.pos)[g.world.sites[town]]:
                        yield key
                    yield "e"
                    yield "talk"
                    if g.stage == 6:
                        yield ending
                    if town == "Latchford":
                        yield "jobs"
                        yield "1"
                    yield "rest"
                    yield ""
                yield "q"

            with patch("builtins.input", side_effect=commands()), patch("terminal.save"), contextlib.redirect_stdout(io.StringIO()):
                play(g, False)
            self.assertEqual(g.stage, 7)
            self.assertIn("returned" if ending == "return" else "bound", g.flags)

if __name__ == "__main__":
    unittest.main()
