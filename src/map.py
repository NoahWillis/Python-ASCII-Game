from healthbar import HealthBar
import shutil
import random
import os
import sys
import json
# =========================
# ANSI + TILE DEFINITIONS
# =========================

ANSI_RESET = "\033[0m"
ANSI_GREEN = "\033[32m"
ANSI_GRAY = "\033[90m"
ANSI_YELLOW = "\033[33m"
ANSI_MAGENTA = "\033[35m"
ANSI_WHITE = "\033[97m"

class Tile:
    def __init__(self, symbol, color="", tile_id=" ", blocked=False, enterable=False):
        self.symbol = f"{color}{symbol}{ANSI_RESET}"
        self.id = tile_id
        self.blocked = blocked
        self.enterable = enterable

plains = Tile(" ", ANSI_GREEN, " ", blocked=False)
wall = Tile("X", ANSI_GRAY, "X", blocked=True)
tall_grass = Tile("'", ANSI_GREEN, "'", blocked=False)
mushroom = Tile(",", ANSI_YELLOW, ",", blocked=False)
village = Tile("⌂", ANSI_WHITE, "⌂", blocked=False, enterable=True)
dungeon = Tile("▣", ANSI_MAGENTA, "▣", blocked=False)
player_tile = Tile("@", ANSI_WHITE, "@", blocked=False)

TILE_BY_ID = {
    " ": plains,
    "X": wall,
    "'": tall_grass,
    ",": mushroom,
    "⌂": village,
    "▣": dungeon,
}

# =========================
# WORLD SETTINGS
# =========================

CHUNK_SIZE = 50

HUD_WIDTH = 32
STATUS_HEIGHT = 4

VIEW_WIDTH, VIEW_HEIGHT = shutil.get_terminal_size()

MAP_WIDTH = VIEW_WIDTH - HUD_WIDTH
MAP_HEIGHT = VIEW_HEIGHT - STATUS_HEIGHT

MAP_INNER_WIDTH = MAP_WIDTH - 2
MAP_INNER_HEIGHT = MAP_HEIGHT - 2

WORLD_SEED = 12345

WALL_CELL = 1
FLOOR_CELL = 0

player_x = 5
player_y = 5

SAVE_DIR = f"saves/world_{WORLD_SEED}"
WORLD_FILE = os.path.join(SAVE_DIR, "world.json")
os.makedirs(SAVE_DIR, exist_ok=True)

# =========================
# TERMINAL UTIL
# =========================

def move_cursor(x, y):
    sys.stdout.write(f"\033[{y+1};{x+1}H")

def cursor_home():
    sys.stdout.write("\033[H")

def hide_cursor():
    sys.stdout.write("\033[?25l")

def show_cursor():
    sys.stdout.write("\033[?25h")

def flush():
    sys.stdout.flush()

# =========================
# WORLD UTIL
# =========================

def world_to_chunk(x, y):
    cx = x // CHUNK_SIZE
    cy = y // CHUNK_SIZE
    lx = x % CHUNK_SIZE
    ly = y % CHUNK_SIZE
    return cx, cy, lx, ly

def world_noise(x, y):
    return random.Random(hash((WORLD_SEED, x, y))).random()

# =========================
# CHUNK GENERATION
# =========================

PAD = 3

def ensure_open_area(grid):
    floor_count = sum(1 for row in grid for c in row if c == FLOOR_CELL)
    if floor_count < (CHUNK_SIZE * CHUNK_SIZE) * 0.15:
        cx = CHUNK_SIZE // 2
        cy = CHUNK_SIZE // 2
        for y in range(cy - 6, cy + 6):
            for x in range(cx - 6, cx + 6):
                grid[y][x] = FLOOR_CELL

def smooth_walls(grid):
    """Five passes of the classic eight-neighbour rule. Sum triples once per row."""
    size = len(grid)
    for _ in range(5):
        triples = [[a + b + c for a, b, c in zip(row, row[1:], row[2:])]
                   for row in grid]
        new = [grid[0]]
        for y in range(1, size-1):
            row = grid[y]
            # Including the centre, five of nine means a wall. This keeps
            # the original centre value when exactly four neighbours are walls.
            inner = [int(a+b+c >= 5) for a, b, c in zip(triples[y-1], triples[y], triples[y+1])]
            new.append([row[0], *inner, row[-1]])
        grid = [*new, grid[-1]]
    return grid


def generate_chunk(cx, cy):
    size = CHUNK_SIZE + PAD * 2
    grid = []

    for y in range(size):
        row = []
        for x in range(size):
            wx = cx * CHUNK_SIZE + (x - PAD)
            wy = cy * CHUNK_SIZE + (y - PAD)
            row.append(WALL_CELL if world_noise(wx, wy) < 0.45 else FLOOR_CELL)
        grid.append(row)

    grid = smooth_walls(grid)

    cropped = [row[PAD:PAD + CHUNK_SIZE] for row in grid[PAD:PAD + CHUNK_SIZE]]
    ensure_open_area(cropped)

    tiles = []
    for y in range(CHUNK_SIZE):
        row = []
        for x in range(CHUNK_SIZE):
            if cropped[y][x] == WALL_CELL:
                row.append(wall)
            else:
                roll = world_noise(cx * CHUNK_SIZE + x, cy * CHUNK_SIZE + y)
                row.append(tall_grass if roll < 0.02 else mushroom if roll < 0.025 else plains)
        tiles.append(row)

    random.seed(hash((WORLD_SEED, cx, cy, "features")))
    for y in range(2, CHUNK_SIZE - 2):
        for x in range(2, CHUNK_SIZE - 2):
            if cropped[y][x] != FLOOR_CELL:
                continue
            if random.random() < 0.001:
                tiles[y][x] = village
            elif random.random() < 0.0008:
                for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    if cropped[y + dy][x + dx] == WALL_CELL:
                        tiles[y][x] = dungeon
                        break

    return tiles
# =========================
# CHUNK MANAGER
# =========================

class ChunkManager:
    def __init__(self, generator=None):
        self.generator = generator
        self.loaded = {}
        self.modified = set()

    def chunk_path(self, cx, cy):
        return os.path.join(SAVE_DIR, f"chunk_{cx}_{cy}.json")

    def get_chunk(self, cx, cy):
        if (cx, cy) not in self.loaded:
            if self.generator:
                chunk = self.generator(cx, cy)
            else:
                chunk = generate_chunk(cx, cy)
                self.load_chunk(cx, cy, chunk)
            self.loaded[(cx, cy)] = chunk
        return self.loaded[(cx, cy)]

    def load_chunk(self, cx, cy, chunk):
        path = self.chunk_path(cx, cy)
        if not os.path.exists(path):
            return

        with open(path, "r") as f:
            data = json.load(f)

        for key, tile_id in data["tiles"].items():
            x, y = map(int, key.split(","))
            chunk[y][x] = TILE_BY_ID[tile_id]

    def set_tile(self, cx, cy, x, y, tile):
        chunk = self.get_chunk(cx, cy)
        chunk[y][x] = tile
        self.modified.add((cx, cy))

    def save_all(self):
        for cx, cy in self.modified:
            chunk = self.loaded[(cx, cy)]
            data = {"tiles": {}}

            base = generate_chunk(cx, cy)

            for y in range(CHUNK_SIZE):
                for x in range(CHUNK_SIZE):
                    if chunk[y][x].id != base[y][x].id:
                        data["tiles"][f"{x},{y}"] = chunk[y][x].id

            if data["tiles"]:
                with open(self.chunk_path(cx, cy), "w") as f:
                    json.dump(data, f)
def save_world(cm, player_x, player_y):
    data = {
        "seed": WORLD_SEED,
        "player": {
            "x": player_x,
            "y": player_y
        }
    }

    with open(WORLD_FILE, "w") as f:
        json.dump(data, f)

    cm.save_all()

def load_world(player_x, player_y):

    if not os.path.exists(WORLD_FILE):
        return  # new world

    with open(WORLD_FILE, "r") as f:
        data = json.load(f)

    player_x = data["player"]["x"]
    player_y = data["player"]["y"]

def get_tile_at(cm, wx, wy):
    cx, cy, lx, ly = world_to_chunk(wx, wy)
    return cm.get_chunk(cx, cy)[ly][lx]

# =========================
# RENDERING
# =========================

def draw_map_border():
    x = 0
    y = 0
    w = MAP_WIDTH
    h = MAP_HEIGHT

    # Top
    move_cursor(x, y)
    sys.stdout.write("┌" + "─" * (w - 2) + "┐")

    # Sides
    for i in range(1, h):
        move_cursor(x, y + i)
        sys.stdout.write("│")
        move_cursor(x + w-1, y + i)
        sys.stdout.write("│")

    # Bottom
    move_cursor(x, y + h - 1)
    sys.stdout.write("└" + "─" * (w - 2) + "┘")
    
def draw_world(cm, character):
    px, py = character.player_x, character.player_y

    cursor_home()

    draw_map_border()

    half_w = MAP_INNER_WIDTH // 2
    half_h = MAP_INNER_HEIGHT // 2

    for row, wy in enumerate(range(py - half_h, py - half_h + MAP_INNER_HEIGHT)):
        move_cursor(1, row + 1)  # inside border
        line = ""

        for wx in range(px - half_w, px - half_w + MAP_INNER_WIDTH):
            if cm.generator and not (0 <= wx < CHUNK_SIZE and 0 <= wy < CHUNK_SIZE):
                line += " "
                continue
            cx, cy, lx, ly = world_to_chunk(wx, wy)
            if wx == px and wy == py:
                line += player_tile.symbol
            else:
                tile = cm.get_chunk(cx, cy)[ly][lx]
                line += tile.symbol if tile.id != '#' else ' '

        sys.stdout.write(line)

    flush()

def draw_box(x, y, w, h, title=None):
    move_cursor(x, y)
    sys.stdout.write("┌" + "─" * (w - 2) + "┐")

    if title:
        move_cursor(x + 2, y)
        sys.stdout.write(title)

    for i in range(1, h - 1):
        move_cursor(x, y + i)
        sys.stdout.write("│" + " " * (w - 2) + "│")

    move_cursor(x, y + h - 1)
    sys.stdout.write("└" + "─" * (w - 2) + "┘")


def draw_hud(player, *, status=True, mana_max=None):
    x = MAP_WIDTH

    def line(row, value):
        move_cursor(x+2, row)
        sys.stdout.write(value)

    def gauge(row, name, amount, maximum, color):
        label = f"{name} {amount}/{maximum}"
        length = max(1, HUD_WIDTH-7-len(label))
        line(row, label + " " + HealthBar.meter(amount, maximum, length, color))

    draw_box(x, 0, HUD_WIDTH, 5, " Info ")
    line(1, f"{player.name} the {player.char_race} {player.char_class}"[:HUD_WIDTH-4])
    points = f"  [L] +{player.stat_points} stats" if not status and player.stat_points else ""
    line(2, f"Level {player.level}{points}"[:HUD_WIDTH-4])
    gauge(3, "XP", player.experience, 100*player.level, "yellow")
    draw_box(x, 5, HUD_WIDTH, 9, " Stats ")
    gauge(6, "HP", player.hit_points, player.max_hit_points, "green")
    if mana_max is None:
        line(7, f"MP {player.mana_points}")
    else:
        gauge(7, "MP", player.mana_points, mana_max, "blue3")
    line(8, f"AC {player.armor_class}   Initiative {getattr(player, 'initiative', 0):+}")
    for row, slot, title in ((10, "main hand", "Main Hand"), (11, "offhand", "Off Hand")):
        name = getattr(player.equipped_slots.get(slot), "name", "None")
        line(row, f"{title}: {name}"[:HUD_WIDTH-4])
    draw_box(x, 14, HUD_WIDTH, VIEW_HEIGHT - 14 - STATUS_HEIGHT, " Description ")
    if status:
        draw_status_bar()

def draw_status_bar(prompt="Use WASD to move. Q to quit."):
    y = VIEW_HEIGHT - STATUS_HEIGHT
    draw_box(0, y, VIEW_WIDTH, STATUS_HEIGHT)
    move_cursor(2, y + 1)
    sys.stdout.write(prompt)

# =========================
# INPUT
# =========================
def get_key():
    if os.name == "nt":
        import msvcrt
        return msvcrt.getwch().lower()
    import tty, termios
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        return sys.stdin.read(1).lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

# =========================
# MAIN
# =========================

def main():
    global player_x, player_y

    cm = ChunkManager()
    hide_cursor()

    try:
        while True:
            draw_world(cm, player_x, player_y)
            key = get_key()
            if key == "q":
                break
            if key == "w": player_y -= 1
            elif key == "s": player_y += 1
            elif key == "a": player_x -= 1
            elif key == "d": player_x += 1

            if player_x not in cm.getTile(*world_to_chunk(player_x, player_y)[:2], *world_to_chunk(player_x, player_y)[2:]).id:
                player_x = max(0, min(player_x, 9999))
                player_y = max(0, min(player_y, 9999))
    finally:
        show_cursor()

if __name__ == "__main__":
    main()