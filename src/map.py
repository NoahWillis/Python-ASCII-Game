from random import randint, choice, random
from tile import Tile, plains, forest, pines, mountain, water, village, cave, dungeon, ruins, city, desert, snow, lava, ice, swamp, bridge, road, portal, trap, treasure, shrine, ruined_wall, dense_forest, tall_grass, sand_dune, crystal, grave, magic_circle, waterfall, mushroom_patch, campfire, castle, obelisk, fog, ocean
from tile import valley, exit_tile
from tile import ANSI_WHITE
import os
import math
size = os.get_terminal_size()
term_width = size.columns
term_height = size.lines

LAND_MASSES = {plains, snow, desert}
LAND_TILES = {plains, forest, pines, desert, snow, tall_grass, sand_dune, dense_forest}

class Map:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height

        self.area = width * height

        # Example for each patch:
        self.map_data: list[list[Tile]]
        self.generate_map()



        # Generate land masses
        self.generate_patch(plains, randint(1, 3), width//2, self.area//2, True)

        progress_bar(0, self.width // 10)
        for _ in range(width // 25):
            self.generate_patch(water, randint(0, 5), 10, 60)
            self.generate_patch(desert, randint(0, 2), 10, 120)
            self.generate_patch(snow, randint(0, 2), 10, 120)
            self.generate_patch(forest, randint(0, 4), 13, 120)
            self.generate_patch(pines, randint(0, 4), 2, 120)
            self.generate_patch(village, randint(0, 2), 4, 7)
            self.generate_patch(cave, randint(0, 5), 1, 1)
            self.generate_patch(dungeon, randint(0, 1), 1, 1)
            self.generate_patch(ruins, randint(0, 3), 1, 1)
            self.generate_patch(city, randint(0, 1), 10, 15)
            self.generate_patch(lava, randint(0, 2), 3, 8)
            self.generate_patch(ice, randint(0, 2), 3, 8)
            self.generate_patch(swamp, randint(0, 2), 4, 10)
            self.generate_patch(bridge, randint(0, 1), 2, 3)
            self.generate_patch(road, randint(0, 3), 4, 10)
            self.generate_patch(portal, randint(0, 1), 1, 1)
            self.generate_patch(trap, randint(0, 2), 1, 2)
            self.generate_patch(treasure, randint(0, 1), 1, 1)
            self.generate_patch(shrine, randint(0, 1), 1, 1)
            self.generate_patch(ruined_wall, randint(0, 2), 3, 9)
            self.generate_patch(dense_forest, randint(0, 2), 8, 50)
            self.generate_patch(tall_grass, randint(0, 2), 8, 50)
            self.generate_patch(sand_dune, randint(0, 2), 8, 70)
            self.generate_patch(crystal, randint(0, 2), 2, 6)
            self.generate_patch(grave, randint(0, 2), 1, 2)
            self.generate_patch(magic_circle, randint(0, 1), 1, 1)
            self.generate_patch(waterfall, randint(0, 1), 2, 6)
            self.generate_patch(mushroom_patch, randint(0, 2), 2, 6)
            self.generate_patch(campfire, randint(0, 2), 1, 1)
            self.generate_patch(castle, randint(0, 2), 1, 1)
            self.generate_patch(obelisk, randint(0, 2), 1, 1)
            self.generate_patch(fog, randint(0, 2), 10, 150)
            self.generate_valleys(randint(0, 3))

            progress_bar(_+1, width // 10)

    def generate_map(self) -> None:
        self.map_data = [[ocean for _ in range(self.width)] for _ in range(self.height)]

    def generate_patch(
            self,
            tile: Tile,
            num_patches: int,
            min_size: int,
            max_size: int,
            irregular: bool = True
    ) -> None:
        for _ in range(num_patches):
            width = randint(min_size, max_size)
            height = randint(min_size, max_size)
            # Skip patch if map is too small
            if self.width - width - 1 < 1 or self.height - height - 1 < 1:
                continue

            start_x = randint(1, self.width - width - 1)
            start_y = randint(1, self.height - height - 1)

            if irregular:
                min_x = 3
                max_x = self.width - max_size
                if max_x < min_x:
                    init_start_x = min_x
                else:
                    init_start_x = randint(min_x, max_x)

            for i in range(height):
                if irregular:
                    width = randint(int(0.7 * max_size), max_size)
                    start_x = init_start_x - randint(1, 2)
                for j in range(width):
                    y_idx = start_y + i
                    x_idx = start_x + j
                    if 0 <= y_idx < self.height and 0 <= x_idx < self.width:
                        if self.map_data[y_idx][x_idx] not in LAND_MASSES:
                            continue
                        # Ensure only Tile objects are assigned
                        if isinstance(tile, Tile):
                            self.map_data[y_idx][x_idx] = tile
                        else:
                            self.map_data[y_idx][x_idx] = Tile(str(tile))

    def generate_special(self):
        special_tiles = [cave, dungeon, ruins, ]


    def generate_river(self, length: int, min_length=1000, max_length=1000) -> None:
        chars = {
            (True, True, False, False): '│',   # up, down
            (False, False, True, True): '─',   # left, right
            (True, False, True, False): '└',   # up, left
            (True, False, False, True): '┘',   # up, right
            (False, True, True, False): '┌',   # down, left
            (False, True, False, True): '┐',   # down, right
            (True, True, True, False):  '├',   # up, down, left
            (True, True, False, True):  '┤',   # up, down, right
            (True, False, True, True):  '┴',   # up, left, right
            (False, True, True, True):  '┬',   # down, left, right
            (True, True, True, True):   '┼',    # all directions
        }
        # Step 1: Generate a random river path without revisiting tiles
        length = randint(min_length, max_length)
        x, y = randint(2, self.width-3), 1
        river_path = [(x, y)]
        visited = set(river_path)
        last_dir = None
        for _ in range(length):
            directions = []
            candidates = []
            # Favor downward movement for smoother vertical rivers
            if y < self.height-2 and (x, y+1) not in visited:
                candidates += [('down', x, y+1)]*3
            if x > 1 and (x-1, y) not in visited and last_dir != 'right':
                candidates.append(('left', x-1, y))
            if x < self.width-2 and (x+1, y) not in visited and last_dir != 'left':
                candidates.append(('right', x+1, y))
            if y > 1 and (x, y-1) not in visited and last_dir != 'down':
                candidates.append(('up', x, y-1))
            # Only allow candidates not adjacent to more than one river tile
            for dir, nx, ny in candidates:
                adj = 0
                for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                    if (nx+dx, ny+dy) in visited:
                        adj += 1
                if adj <= 1:
                    directions.append((dir, nx, ny))
            if not directions:
                break
            direction, nx, ny = choice(directions)
            x, y = nx, ny
            river_path.append((x, y))
            visited.add((x, y))
            last_dir = direction
        # Step 2: Assign box-drawing characters based on actual adjacent river tiles
        river_set = set(river_path)
        for x, y in river_path:
            up = (x, y-1) in river_set
            down = (x, y+1) in river_set
            left = (x-1, y) in river_set
            right = (x+1, y) in river_set
            key = (up, down, left, right)
            neighbors = [up, down, left, right]
            n_count = sum(neighbors)
            # Endpoint logic: if only one direction, use ─ or │
            if n_count == 1:
                if up or down:
                    char = '│'
                else:
                    char = '─'
            # Corner logic: exactly two orthogonal neighbors
            elif n_count == 2:
                if (up and left):
                    char = '┘'
                elif (up and right):
                    char = '└'
                elif (down and left):
                    char = '┐'
                elif (down and right):
                    char = '┌'
                elif (up and down):
                    char = '│'
                elif (left and right):
                    char = '─'
                else:
                    char = chars.get(key, '│')
            else:
                char = chars.get(key, '│')
            blue = '\033[34m'
            reset = '\033[0m'
            self.map_data[y][x] = Tile(char)
    def generate_valleys(self, num_valleys, min_length=20, max_length=60):

        for _ in range(num_valleys):
            length = randint(min_length, max_length)
            # Start at a random edge (top, bottom, left, right)
            edge = choice(['top', 'bottom', 'left', 'right'])
            if edge == 'top':
                x, y = randint(2, self.width-3), 1
            elif edge == 'bottom':
                x, y = randint(2, self.width-3), self.height-2
            elif edge == 'left':
                x, y = 1, randint(2, self.height-3)
            else:
                x, y = self.width-2, randint(2, self.height-3)
            valley_path = [(x, y)]
            visited = set(valley_path)
            last_dir = None
            for _ in range(length):
                directions = []
                candidates = []
                # Favor inward movement
                if y < self.height-2 and (x, y+1) not in visited:
                    candidates += [('down', x, y+1)]*2
                if x > 1 and (x-1, y) not in visited:
                    candidates.append(('left', x-1, y))
                if x < self.width-2 and (x+1, y) not in visited:
                    candidates.append(('right', x+1, y))
                if y > 1 and (x, y-1) not in visited:
                    candidates.append(('up', x, y-1))
                # Only allow candidates not adjacent to more than one valley tile
                for dir, nx, ny in candidates:
                    adj = 0
                    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                        if (nx+dx, ny+dy) in visited:
                            adj += 1
                    if adj <= 1:
                        directions.append((dir, nx, ny))
                if not directions:
                    break
                direction, nx, ny = choice(directions)
                x, y = nx, ny
                valley_path.append((x, y))
                visited.add((x, y))
                last_dir = direction
            # Paint the valley tiles
            for vx, vy in valley_path:
                self.map_data[vy][vx] = valley


    def display_map(self) -> None:
        from tile import ANSI_BLUE, ANSI_RESET
        for y in range(min(term_height, self.height)):
            row_tiles = []
            for x in range(min(term_width, self.width)):
                symbol = self.map_data[y][x].symbol
                if symbol in {'│', '─', '┌', '┐', '└', '┘', '├', '┤', '┬', '┴', '┼'}:
                    symbol = f"{ANSI_BLUE}{symbol}{ANSI_RESET}"
                row_tiles.append(symbol)
            print("".join(row_tiles))

border_tile = Tile('█', ANSI_WHITE)
caveInterior = Tile('.', ANSI_WHITE)

def generate_cave_map(width, height):

    cave_map = Map(width, height)
    # Fill with cave tiles
    cave_map.map_data = [[caveInterior for _ in range(width)] for _ in range(height)]
    # Add white dot border
    for x in range(width):
        cave_map.map_data[0][x] = border_tile
        cave_map.map_data[height-1][x] = border_tile
    for y in range(height):
        cave_map.map_data[y][0] = border_tile
        cave_map.map_data[y][width-1] = border_tile
    # Generate a river (winding path) only on cave tiles
    river_length = randint(int(width*0.7), width*2)
    x, y = randint(2, width-3), 1
    for _ in range(river_length):
        if 1 < x < width-2 and 1 < y < height-2 and cave_map.map_data[y][x] == cave:
            cave_map.map_data[y][x] = water
        direction = choice(['down', 'left', 'right'])
        if direction == 'down':
            y += 1
        elif direction == 'left':
            x -= 1
        elif direction == 'right':
            x += 1
        # Clamp to avoid border
        x = max(1, min(width-2, x))
        y = max(1, min(height-2, y))
    # Generate special patches with 'x' border and '.' inside
    num_special_patches = randint(2, max(3, width // 10))
    for _ in range(num_special_patches):
        patch_w = randint(4, 7)
        patch_h = randint(3, 6)
        patch_x = randint(2, width - patch_w - 2)
        patch_y = randint(2, height - patch_h - 2)
        for py in range(patch_y, patch_y + patch_h):
            for px in range(patch_x, patch_x + patch_w):
                if (py == patch_y or py == patch_y + patch_h - 1 or px == patch_x or px == patch_x + patch_w - 1):
                    cave_map.map_data[py][px] = Tile('x')
                else:
                    cave_map.map_data[py][px] = Tile('.', )


    while True:
        ex, ey = randint(2, width-3), randint(2, height-3)
        if cave_map.map_data[ey][ex] == cave:
            cave_map.map_data[ey][ex] = exit_tile
            break
    return cave_map

def generate_dungeon_map(width, height):
    dungeon_map = Map(width, height)
    # Fill with dungeon tiles
    dungeon_map.map_data = [[dungeon for _ in range(width)] for _ in range(height)]
    # Add rooms (plains) and walls (mountain)
    num_rooms = randint(3, 6)
    for _ in range(num_rooms):
        rw, rh = randint(4, 8), randint(3, 6)
        rx, ry = randint(1, width - rw - 1), randint(1, height - rh - 1)
        for y in range(ry, ry + rh):
            for x in range(rx, rx + rw):
                dungeon_map.map_data[y][x] = plains
        # Add a ruin in some rooms
        if randint(0, 1):
            dungeon_map.map_data[ry + rh//2][rx + rw//2] = ruins
    # Add some random walls
    for _ in range(int(width * height * 0.1)):
        x, y = randint(1, width-2), randint(1, height-2)
        dungeon_map.map_data[y][x] = mountain
    return dungeon_map

def progress_bar(progress, total):
    percent = 100 * (progress / float(total))
    bar = '█' * int(percent) + '-' * (100 - int(percent))
    print(f"\r|{bar}| {percent:.2f}%", end="")

import msvcrt

def move_and_redraw(game_map, px, py):
    while True:
        # Calculate visible area
        half_w = term_width // 2
        half_h = term_height // 2
        min_x = max(0, px - half_w)
        max_x = min(game_map.width, px + half_w)
        min_y = max(0, py - half_h)
        max_y = min(game_map.height, py + half_h)

        # Draw only visible area
        for y in range(min_y, max_y):
            row_tiles = [game_map.map_data[y][x].symbol for x in range(min_x, max_x)]
            print("".join(row_tiles))
        print(f"Player: ({px}, {py})")

        # Movement input
        key = msvcrt.getch()
        if key == b'w' and py > 0:
            py -= 1
        elif key == b's' and py < game_map.height - 1:
            py += 1
        elif key == b'a' and px > 0:
            px -= 1
        elif key == b'd' and px < game_map.width - 1:
            px += 1
        elif key == b'q':
            break

        # Move cursor up to redraw only the map area
        print(f"\033[{max_y-min_y}A", end="")  # ANSI: move cursor up

# Example usage:
if __name__ == "__main__":
    game_map = Map(4000, 4000)
    player_x, player_y = game_map.width // 2, game_map.height // 2
    import os
    os.system('cls' if os.name == 'nt' else 'clear')
    move_and_redraw(game_map, player_x, player_y)