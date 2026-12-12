"""Time, lighting, encounters and traversal across saves."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from test_campaign import Game, hero, direction
from archive import load, save, snapshot
from cartography import rows, lit_style
from depths import floor, STRIDE
from vale import DEPTHS, DIRECTIONS


def render(g, plain=True):
    return "\n".join(rows(g.world, g.pos, 43 if plain else 86, 25, game=g, plain=plain))


def cave():
    g = Game(hero(), 42)
    g.talk()
    g.travel("Salt Cave")
    g.enter()
    return g


class ExplorationTests(unittest.TestCase):
    def test_patrol_clock_and_save(self):
        g = Game(hero(), 42)
        before = g.rng.getstate()
        render(g)
        render(g, False)
        self.assertEqual(g.turn, 0)
        for _ in range(3):
            g.advance()
        self.assertFalse(g.world.patrols)
        g.advance()
        self.assertTrue(g.world.patrols)
        self.assertEqual(g.rng.getstate(), before)
        self.assertEqual(len(g.world.patrols), len(g.world.occupants))
        for home, dest in g.world.patrols.items():
            self.assertEqual(sum(abs(a-b) for a, b in zip(home, dest)), 1)
            self.assertNotEqual(dest, g.pos)
            self.assertIn(g.world.tile(*dest).id, ".t:',")
            self.assertIsNone(g.world.enemy_at(*home))
            self.assertEqual(g.world.enemy_at(*dest), g.world.spawn_at(home))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"patrol"
            save(g, path)
            h = load(path)
            self.assertEqual(snapshot(g), snapshot(h))
            for _ in range(8):
                g.advance()
                h.advance()
            self.assertEqual(g.world.patrols, h.world.patrols)
            home, dest = next(iter(g.world.patrols.items()))
            g.world.defeat(dest)
            save(g, path)
            restored = load(path)
            self.assertIn(home, restored.world.defeated)
            for _ in range(4):
                restored.advance()
            self.assertIsNone(restored.world.enemy_at(*home))
            self.assertIsNone(restored.world.enemy_at(*dest))

    def test_light_and_rest(self):
        g = Game(hero(), 42)
        self.assertEqual(g.clock, "D1 08:00 Day")
        self.assertIsNone(g.visibility())
        g.turn = 120
        self.assertEqual(g.phase, "Dusk")
        g.turn = 144
        self.assertEqual(g.phase, "Night")
        night = g.visibility()
        self.assertTrue(all((x-g.pos[0])**2+(y-g.pos[1])**2 <= 16 for x, y in night))
        plain = render(g)
        self.assertNotIn("\033", plain)
        torch = next(i for i in g.p.inventory if i.name == "Torch")
        g.use(torch)
        self.assertTrue(night < g.visibility())
        self.assertLess(render(g).count(" "), plain.count(" "))
        self.assertIn(lit_style("=", 5), render(g, False))
        g.use(torch)
        self.assertEqual(g.visibility(), night)
        g.rest()
        self.assertEqual(g.clock, "D2 04:00 Night")
        g.turn += 12
        self.assertEqual(g.phase, "Dawn")
        g.turn += 24
        self.assertEqual(g.phase, "Day")

    def test_dungeon_tiles_and_memory(self):
        g = cave()
        key = direction(g, "guard")
        original = render(g)
        self.assertNotIn("E", original)
        self.assertNotIn("B", original)
        self.assertIn("@", original)
        g.use(next(i for i in g.p.inventory if i.name == "Torch"))
        self.assertIn("E", render(g))
        self.assertNotIn("B", render(g))
        for _ in range(4):
            g.move(key)
        self.assertEqual(g.room, "passage")
        self.assertEqual(g.turn, 4)
        self.assertIsNone(g.fight)
        at = g.inside
        wall_key = next(k for k, (dx, dy) in DIRECTIONS.items()
                        if (at[0]+dx, at[1]+dy) not in g.dungeon.tiles)
        self.assertEqual(g.move(wall_key), "Stone wall.")
        self.assertEqual(g.inside, at)
        self.assertEqual(g.turn, 4)
        view = render(g)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"cave"
            save(g, path)
            h = load(path)
            self.assertEqual(h.inside, at)
            self.assertEqual(h.explored, g.explored)
            self.assertEqual(render(h), view)
            for _ in range(STRIDE-4):
                h.move(key)
            h.fight.outcome = "fled"
            h.finish()
            self.assertNotEqual(h.inside, h.dungeon.centers["guard"])
            h.move(key)
            h.fight.outcome = "won"
            h.finish()
            self.assertEqual(h.inside, h.dungeon.centers["guard"])
            self.assertNotIn("E", render(h))
            self.assertIn((0, 0), h.explored[h.site])

    def test_old_room_save(self):
        g = cave()
        old = snapshot(g)
        old.update(version=2, room="key")
        old["flags"].extend(["Salt Cave/guard", "Salt Cave/key"])
        for field in ("inside", "turn", "explored", "patrols"):
            del old[field]
        payload = json.dumps(old)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"old"
            path.write_text(json.dumps([hashlib.sha256(payload.encode()).hexdigest(), payload]))
            h = load(path)
            self.assertEqual(h.inside, h.dungeon.centers["key"])
            self.assertEqual(h.clock, "D1 08:00 Day")
            self.assertNotIn("k", render(h))

    def test_generated_doors_cannot_be_bypassed(self):
        for site in DEPTHS:
            for seed in range(40):
                d = floor(seed, site)
                for required, protected in (("key", "vault"), ("riddle", "boss"), ("guard", "trap")):
                    queue = [(0, 0)]
                    reached = set(queue)
                    for x, y in queue:
                        for dx, dy in DIRECTIONS.values():
                            pt = x+dx, y+dy
                            if pt in d.tiles and pt not in reached and d.locks.get(pt) != required:
                                reached.add(pt)
                                queue.append(pt)
                    self.assertIn(d.centers[required], reached)
                    self.assertNotIn(d.centers[protected], reached)

