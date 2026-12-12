"""Carve the existing room tree into connected walkable tiles."""
from functools import lru_cache
from random import Random

from vale import DIRECTIONS, corridors

STRIDE = 9
LEGEND = ("@ you   # rock   . floor   < stairs   + locked\n"
          "E guardian   B boss   k key   $ chest   ? inscription   ^ trap\n"
          "Walk onto objects to interact. Enter reads a riddle or uses stairs.\n"
          "R searches the key room. X returns to the surface.")


class Floor:
    def __init__(self, seed, site):
        self.links = corridors(seed, site)
        self.centers = {"gate": (0, 0)}
        self.rooms = {}
        self.tiles = set()
        self.locks = {}
        rng = Random(f"rooms/{seed}/{site}")
        queue = ["gate"]
        for room in queue:
            x, y = self.centers[room]
            # Never cut a cardinal entrance when rounding the corners.
            radius = rng.choice((2, 3))
            corners = rng.choice((0, 1, 2)) if site == "Salt Cave" else 0
            for dx in range(-radius, radius+1):
                for dy in range(-2, 3):
                    if abs(dx)+abs(dy) <= radius+2-corners:
                        self.rooms[x+dx, y+dy] = room
            for key, child in self.links[room].items():
                if child in self.centers:
                    continue
                dx, dy = DIRECTIONS[key]
                queue.append(child)
                self.centers[child] = x+STRIDE*dx, y+STRIDE*dy
                for step in range(1, STRIDE):
                    self.tiles.add((x+step*dx, y+step*dy))
                required = {"vault": "key", "boss": "riddle"}.get(child)
                if room == "guard":
                    required = "guard"
                if required:
                    self.locks[x+4*dx, y+4*dy] = required
        self.tiles.update(self.rooms)
        self.features = {pos: room for room, pos in self.centers.items()}
        self.walls = {(x+i, y+j) for x, y in self.tiles
                      for i in (-1, 0, 1) for j in (-1, 0, 1)} - self.tiles


@lru_cache(maxsize=12)
def floor(seed, site):
    return Floor(seed, site)


@lru_cache(maxsize=16)
def rays(radius):
    """Offsets to test before each target. The first opaque tile stays visible."""
    result = {}
    for x in range(-radius, radius+1):
        for y in range(-radius, radius+1):
            if x*x + y*y <= radius*radius:
                n = max(abs(x), abs(y))
                result[x, y] = tuple((round(x*i/n), round(y*i/n)) for i in range(1, n))
    return result


def field_of_view(origin, radius, opaque):
    x, y = origin
    visible = set()
    for (dx, dy), path in rays(radius).items():
        if not any(opaque((x+i, y+j)) for i, j in path):
            visible.add((x+dx, y+dy))
    return visible

