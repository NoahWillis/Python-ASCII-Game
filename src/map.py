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
    def __init__(self, symbol, color=""):
        self.symbol = f"{color}{symbol}{ANSI_RESET}"

plains = Tile(" ", ANSI_GREEN)
wall = Tile("X", ANSI_GRAY)
tall_grass = Tile("'", ANSI_GREEN)
mushroom = Tile(",", ANSI_YELLOW)
village = Tile("⌂", ANSI_WHITE)
dungeon = Tile("▣", ANSI_MAGENTA)
player_tile = Tile("@", ANSI_WHITE)

TILE_BY_ID = {
    " ": plains,
    "X": wall,
    "'": tall_grass,
    ",": mushroom,
    "⌂": village,
    "▣": dungeon
}

# =========================
# WORLD SETTINGS
# =========================

CHUNK_SIZE = 50
WORLD_WIDTH = 1000
WORLD_HEIGHT = 1000

VIEW_WIDTH = os.get_terminal_size().columns
VIEW_HEIGHT = os.get_terminal_size().lines

WORLD_SEED = 12345

WALL_CELL = 1
FLOOR_CELL = 0

player_x = 5
player_y = 5

SAVE_DIR = f"saves/world_{WORLD_SEED}"
WORLD_FILE = os.path.join(SAVE_DIR, "world.json")
os.makedirs(SAVE_DIR, exist_ok=True)

# =========================
# UTIL
# =========================

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def world_to_chunk(x, y):
    cx = x // CHUNK_SIZE
    cy = y // CHUNK_SIZE
    lx = x % CHUNK_SIZE
    ly = y % CHUNK_SIZE
    return cx, cy, lx, ly

def world_noise(x, y):
    """Deterministic continuous noise in world-space"""
    return random.Random(hash((WORLD_SEED, x, y))).random()

# =========================
# CHUNK GENERATION
# =========================

PAD = 3

def ensure_open_area(grid):
    """Prevent dead all-wall chunks"""
    floor_count = sum(1 for row in grid for c in row if c == FLOOR_CELL)
    if floor_count < (CHUNK_SIZE * CHUNK_SIZE) * 0.15:
        cx = CHUNK_SIZE // 2
        cy = CHUNK_SIZE // 2
        for y in range(cy - 6, cy + 6):
            for x in range(cx - 6, cx + 6):
                grid[y][x] = FLOOR_CELL

def generate_chunk(cx, cy):
    size = CHUNK_SIZE + PAD * 2

    # --- WORLD-SPACE SEEDED NOISE ---
    grid = []
    for y in range(size):
        row = []
        for x in range(size):
            wx = cx * CHUNK_SIZE + (x - PAD)
            wy = cy * CHUNK_SIZE + (y - PAD)

            n = world_noise(wx, wy)
            row.append(WALL_CELL if n < 0.45 else FLOOR_CELL)
        grid.append(row)

    # --- SMOOTHING ---
    for _ in range(5):
        new = [r[:] for r in grid]
        for y in range(1, size - 1):
            for x in range(1, size - 1):
                walls = 0
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        if grid[y + dy][x + dx] == WALL_CELL:
                            walls += 1

                if walls >= 5:
                    new[y][x] = WALL_CELL
                elif walls <= 3:
                    new[y][x] = FLOOR_CELL
                else:
                    new[y][x] = grid[y][x]
        grid = new

    # --- CROP CENTER ---
    cropped = [
        row[PAD:PAD + CHUNK_SIZE]
        for row in grid[PAD:PAD + CHUNK_SIZE]
    ]

    ensure_open_area(cropped)

    # --- TILE CONVERSION ---
    tiles = []
    for y in range(CHUNK_SIZE):
        row = []
        for x in range(CHUNK_SIZE):
            if cropped[y][x] == WALL_CELL:
                row.append(wall)
            else:
                roll = world_noise(
                    cx * CHUNK_SIZE + x,
                    cy * CHUNK_SIZE + y
                )
                if roll < 0.02:
                    row.append(tall_grass)
                elif roll < 0.025:
                    row.append(mushroom)
                else:
                    row.append(plains)
        tiles.append(row)

    # --- FEATURES ---
    random.seed(hash((WORLD_SEED, cx, cy, "features")))

    for y in range(2, CHUNK_SIZE - 2):
        for x in range(2, CHUNK_SIZE - 2):
            if cropped[y][x] != FLOOR_CELL:
                continue

            if random.random() < 0.001:
                tiles[y][x] = village

            if random.random() < 0.0008:
                for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    if cropped[y + dy][x + dx] == WALL_CELL:
                        tiles[y][x] = dungeon
                        break

    return tiles

# =========================
# CHUNK MANAGER
# =========================

class ChunkManager:
    def __init__(self):
        self.loaded = {}
        self.modified = set()

    def chunk_path(self, cx, cy):
        return os.path.join(SAVE_DIR, f"chunk_{cx}_{cy}.json")

    def get_chunk(self, cx, cy):
        if (cx, cy) not in self.loaded:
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

def save_world(cm):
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

def load_world():
    global player_x, player_y

    if not os.path.exists(WORLD_FILE):
        return  # new world

    with open(WORLD_FILE, "r") as f:
        data = json.load(f)

    player_x = data["player"]["x"]
    player_y = data["player"]["y"]

# =========================
# RENDERING
# =========================

def draw_world(cm, px, py):
    clear()

    half_w = VIEW_WIDTH // 2
    half_h = VIEW_HEIGHT // 2

    for wy in range(py - half_h, py + half_h):
        line = ""
        for wx in range(px - half_w, px + half_w):
            cx, cy, lx, ly = world_to_chunk(wx, wy)
            chunk = cm.get_chunk(cx, cy)

            if wx == px and wy == py:
                line += player_tile.symbol
            else:
                line += chunk[ly][lx].symbol

        print(line)

# =========================
# INPUT + MOVEMENT
# =========================

def get_key():
    if os.name == "nt":
        import msvcrt
        return msvcrt.getch().decode("utf-8").lower()
    else:
        import tty, termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
        return ch.lower()

# =========================
# MAIN
# =========================

def main():
    global player_x, player_y

    cm = ChunkManager()
    load_world()  

    while True:
        draw_world(cm, player_x, player_y)

        key = get_key()
        if key == "q":
            save_world(cm)
            break

        dx = dy = 0
        if key == "w": dy = -1
        elif key == "s": dy = 1
        elif key == "a": dx = -1
        elif key == "d": dx = 1

        nx, ny = player_x + dx, player_y + dy

        player_x, player_y = nx, ny

if __name__ == "__main__":
    main()
