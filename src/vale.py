"""Seeded campaign region, layered onto the original chunk and tile API."""
from random import Random
from map import Tile, ChunkManager, get_tile_at, CHUNK_SIZE, smooth_walls, wall

# Glyph, approximate coordinates, arrival text
PLACES = {
    "Reedwick": ("V", 6, 12, "Village of reed cutters. Every cradle is stuffed with wool to muffle the bells."),
    "Salt Cave": ("C", 10, 6, "White ribs of salt hum like tuning forks."),
    "Latchford": ("T", 19, 12, "A toll town straddling the ferry road. The boatmen are on strike."),
    "Choir Ruins": ("R", 20, 20, "Rain fills the open mouths of stone singers."),
    "Highglass": ("H", 33, 12, "Mirrored city of bell makers. No one here casts a reflection."),
    "Mute Spire": ("D", 39, 5, "The stairs turn like a screw inside a vast bronze throat."),
    "Old Ferry": ("F", 14, 17, "A tarred skiff rocks against a broken pier."),
    "Star Cairn": ("*", 34, 21, "Each slate bears the name of a sailor lost inland."),
}
TOWNS = ("Reedwick", "Latchford", "Highglass")
DEPTHS = {
    # guardian, boss, inscription, answer
    "Salt Cave": ("Spider", "Orc", "Born of the sea, I vanish in water. SALT or GLASS?", "salt"),
    "Choir Ruins": ("Skeleton", "Witch", "I answer when called yet have no tongue. ECHO or WIND?", "echo"),
    "Mute Spire": ("Bandit Leader", "Bell Saint", "Strike me and I sing. BELL or ROPE?", "bell"),
}
DIRECTIONS = {"w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0)}
HOSTILES = {"Bandit": "B", "Wolf": "W", "Spider": "S"}
LEGEND = ("B bandit   W wolf   S spider   Step onto one to fight.\n"
          "@ you   = road   + bridge   ~ river   X wall   ! camp\n"
          ". grass   t pine   : dunes   ' frost   , marsh\n"
          "V village  T town  H city  F ferry  * cairn\n"
          "C cave  R ruins  D spire   (water and walls block)")
COLORS = {"t": "32", ".": "32", ",": "36", "~": "34", "^": "90", "'": "97", ":": "33",
          "=": "33", "+": "33", "C": "35", "R": "35", "D": "35"}
TILES = {g: Tile(g, f"\033[{COLORS.get(g, '97')}m", tile_id=g, blocked=g in "~^#", enterable=g in "VTHF*CRD")
         for g in ".t:',~^#=+VTHF*CRD"}


TILES["X"] = wall
TILES["!"] = Tile("!", tile_id="!", enterable=True)

# Version one coordinates stay in PLACES for the original campaign saves.
OPEN_SITES = {
    "Reedwick": (6, 12), "Salt Cave": (24, -12), "Latchford": (61, 12),
    "Choir Ruins": (68, 52), "Highglass": (113, 12), "Mute Spire": (139, -36),
    "Old Ferry": (41, 37), "Star Cairn": (122, 64),
}


def wilderness(seed, cx, cy):
    # An extra five cells on every edge let smoothing continue across seams.
    n, pad = CHUNK_SIZE, 5
    noise = []
    for y in range(cy*n-pad, (cy+1)*n+pad):
        row = []
        for column in (cx-1, cx, cx+1):
            rng = Random(f"{seed}/{column}/{y}")
            bits = rng.randbytes(n)
            part = bits[-pad:] if column < cx else bits[:pad] if column > cx else bits
            row.extend(int(value < 115) for value in part)
        noise.append(row)
    walls = smooth_walls(noise)
    grid = []
    for j in range(n):
        y = cy*n+j
        row = []
        # Shared clearings line up across chunk boundaries and link camps.
        river = 47 + abs((y % 24) - 12) // 3
        for i in range(n):
            x = cx*n+i
            biome = ("'" if y < -18 else ":" if y > 24 and x > 86 else
                     "," if abs(x-river) <= 3 else
                     "t" if hash((seed, x//16, y//12)) % 3 == 0 else ".")
            if x == river:
                biome = "+" if j == 25 else "~"
            elif walls[j+pad][i+pad] and i != 25 and j != 25:
                biome = "X"
            row.append(TILES[biome])
        grid.append(row)
    grid[25][25] = TILES["!"]
    return grid


class Vale(ChunkManager):
    def __init__(self, seed, layout=2):
        super().__init__(generator=self.generate)
        self.seed = seed
        rng = Random(seed)
        self.layout = layout
        self.enemies = {}
        self.defeated = set()
        # Stable spawn identities survive movement, saves and chunk eviction.
        self.patrols = {}
        self.occupants = {}
        anchors = OPEN_SITES if layout == 2 else {k: v[1:3] for k, v in PLACES.items()}
        self.sites = {name: (x + rng.randint(-1, 1), y + rng.randint(-1, 1))
                      for name, (x, y) in anchors.items()}
        self.names = {xy: name for name, xy in self.sites.items()}

    def get_chunk(self, cx, cy):
        # Regenerate distant terrain on demand. Discoveries live on the player.
        if (cx, cy) not in self.loaded and len(self.loaded) >= 36:
            oldest = next(iter(self.loaded))
            self.loaded.pop(oldest)
            self.enemies.pop(oldest, None)
        return super().get_chunk(cx, cy)

    def generate(self, cx, cy):
        grid = wilderness(self.seed, cx, cy)
        if self.layout == 1 and (cx, cy) == (0, 0):
            self.original_valley(grid)
        n = CHUNK_SIZE

        def pave(x, y):
            i, j = x - cx*n, y - cy*n
            if 0 <= i < n and 0 <= j < n:
                grid[j][i] = TILES["+" if grid[j][i].id in "~+" else "="]

        # Travel the original highway or take an exit into the wilderness.
        for x in range(0, 46 if self.layout == 1 else 142):
            pave(x, 12)
        for x, y in self.names:
            for row in range(min(y, 12), max(y, 12) + 1):
                pave(x, row)
        for (x, y), name in self.names.items():
            if (x//n, y//n) == (cx, cy):
                grid[y % n][x % n] = TILES[PLACES[name][0]]
        self.enemies[cx, cy] = self.place_enemies(grid, cx, cy)
        return grid

    def place_enemies(self, grid, cx, cy):
        # Separate deterministic stream: scenery and combat rolls never move foes.
        rng = Random(f"patrols/{self.seed}/{cx}/{cy}")
        spawns = {}
        for y in range(0, CHUNK_SIZE, 10):
            for x in range(0, CHUNK_SIZE, 10):
                for _ in range(12):
                    i, j = x+rng.randrange(1, 9), y+rng.randrange(1, 9)
                    if grid[j][i].id not in ".t:',":
                        continue
                    if sum(not grid[j+dy][i+dx].blocked for dx, dy in DIRECTIONS.values()) < 2:
                        continue
                    pos = cx*CHUNK_SIZE+i, cy*CHUNK_SIZE+j
                    if any(abs(pos[0]-sx)+abs(pos[1]-sy) <= 2 for sx, sy in self.names):
                        continue
                    spawns[pos] = rng.choice(("Bandit", "Bandit", "Spider", "Wolf"))
                    break
        return spawns

    def spawn_at(self, pos):
        chunk = pos[0]//CHUNK_SIZE, pos[1]//CHUNK_SIZE
        if chunk not in self.loaded:
            self.get_chunk(*chunk)
        return self.enemies[chunk].get(pos)

    def enemy_at(self, x, y):
        pos = x, y
        if pos in self.patrols:
            return None
        home = self.occupants.get(pos, pos)
        if home not in self.defeated:
            return self.spawn_at(home)

    def defeat(self, pos):
        home = self.occupants.pop(pos, pos)
        self.patrols.pop(home, None)
        self.defeated.add(home)

    def patrol_tile(self, home, pos):
        # One enemy per ten-tile sector. Its patrol cannot overlap a neighbour.
        x, y = pos
        return (x//10 == home[0]//10 and y//10 == home[1]//10
                and self.tile(x, y).id in ".t:',"
                and all(abs(x-a)+abs(y-b) > 2 for a, b in self.names))

    def set_patrol(self, home, pos):
        old = self.patrols.pop(home, None)
        if old is not None:
            del self.occupants[old]
        if pos != home:
            self.patrols[home] = pos
            self.occupants[pos] = home

    def patrol(self, player, turn):
        px, py = player
        reach = 24
        for cx in range((px-reach)//CHUNK_SIZE, (px+reach)//CHUNK_SIZE+1):
            for cy in range((py-reach)//CHUNK_SIZE, (py+reach)//CHUNK_SIZE+1):
                self.get_chunk(cx, cy)
                for home in self.enemies[cx, cy]:
                    x, y = self.patrols.get(home, home)
                    if home in self.defeated or max(abs(x-px), abs(y-py)) > reach:
                        continue
                    moves = [(x+dx, y+dy) for dx, dy in DIRECTIONS.values()]
                    rng = Random(f"step/{self.seed}/{turn}/{home}")
                    rng.shuffle(moves)
                    for pos in moves:
                        if pos != player and self.patrol_tile(home, pos):
                            self.set_patrol(home, pos)
                            break

    def original_valley(self, grid):
        rng = Random(self.seed + 37)
        river = 14
        for y in range(1, 26):
            river = min(16, max(13, river + rng.choice([-1, 0, 1])))
            for x in range(1, 45):
                biome = ("'" if y < 5 + rng.randrange(3) else
                         "," if abs(x - river) <= 2 else
                         ":" if x > 27 and y > 14 else
                         "t" if x < 12 or y > 18 else ".")
                glyph = "~" if x == river else "^" if rng.random() < .08 else biome
                grid[y][x] = TILES[glyph]

    def tile(self, x, y):
        return get_tile_at(self, x, y)


def corridors(seed, site):
    """Grow a tree of rooms, with a locked branch and a distant sanctum."""
    rng = Random(f"{seed}/{site}")
    rooms = {(0, 0): "gate"}
    links = {"gate": {}}
    opposite = dict(zip("wasd", "sdwa"))
    for room in ("guard", "key", "trap", "vault", "riddle", "boss"):
        parent = {"guard": "gate", "key": "guard", "trap": "guard",
                  "vault": "trap", "riddle": "trap", "boss": "riddle"}[room]
        x, y = next(pos for pos, name in rooms.items() if name == parent)
        options = [(k, (x+dx, y+dy)) for k, (dx, dy) in DIRECTIONS.items()
                   if (x+dx, y+dy) not in rooms]
        # Keep branches growing outward so the next junction always has space.
        outward = [(k, pos) for k, pos in options if sum(map(abs, pos)) > abs(x)+abs(y)]
        key, pos = rng.choice(outward)
        rooms[pos] = room
        links[parent][key] = room
        links[room] = {opposite[key]: parent}
    return links
