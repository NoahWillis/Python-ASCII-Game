from random import randint, choice, random
from tile import Tile, plains, forest, pines, mountain, water, village, cave, dungeon, ruins, city, desert, snow, beach, lava, ice, swamp, bridge, road, portal, trap, treasure, shrine, ruined_wall, dense_forest, tall_grass, sand_dune, crystal, grave, magic_circle, waterfall, mushroom_patch, campfire, castle, obelisk, fog, ocean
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
        self.landmasses = []  # Store landmass info for player spawning
        self.LAND_MASS_SIZE_MAX = self.width * self.height // 4
        self.LAND_MASS_SIZE_MIN = self.width * self.height // 8


        # Initialize map with ocean
        self.map_data: list[list[Tile]]
        self.generate_map()

        print("Generating landmasses...")
        
        # Generate 1-3 random landmasses
        num_landmasses = randint(1, 3)
        print(f"Creating {num_landmasses} landmass(es)...")
        
        for i in range(num_landmasses):
            print(f"Generating landmass {i+1}/{num_landmasses}...")
            self.generate_landmass()
        
        # Add some additional features to landmasses
        print("Adding features to landmasses...")
        self.add_landmass_features()
        
        print("Map generation completed successfully!")

    def generate_map(self) -> None:
        self.map_data = [[ocean for _ in range(self.width)] for _ in range(self.height)]

    def generate_landmass(self):
        """Generate a single landmass with random biome and beaches"""
        # Choose random biome: plains, desert, or snow
        biomes = [plains, desert, snow]
        biome = choice(biomes)
        
        # Calculate landmass size based on world size
        min_size = min(200, self.LAND_MASS_SIZE_MIN)
        max_size = min(800, self.LAND_MASS_SIZE_MAX)
        
        landmass_width = randint(min_size, max_size)
        landmass_height = randint(min_size, max_size)
        
        # Choose random location with padding from edges
        padding = 50
        center_x = randint(padding + landmass_width//2, self.width - padding - landmass_width//2)
        center_y = randint(padding + landmass_height//2, self.height - padding - landmass_height//2)
        
        # Generate irregular landmass shape using organic growth
        landmass_tiles = set()
        self.grow_landmass_organic(center_x, center_y, landmass_width, landmass_height, landmass_tiles)
        
        # Place the base biome tiles
        for x, y in landmass_tiles:
            if 0 <= x < self.width and 0 <= y < self.height:
                self.map_data[y][x] = biome
        
        # Add beaches around the landmass (for plains and desert only)
        if biome in [plains, desert]:
            self.add_beaches_to_landmass(landmass_tiles)
        
        # Store landmass info for spawning
        landmass_info = {
            'center': (center_x, center_y),
            'tiles': landmass_tiles,
            'biome': biome
        }
        self.landmasses.append(landmass_info)
        
        print(f"Generated {biome.symbol.strip() if hasattr(biome, 'symbol') else 'unknown'} landmass at ({center_x}, {center_y})")

    def grow_landmass_organic(self, center_x, center_y, target_width, target_height, landmass_tiles):
        """Grow landmass organically from center point"""
        # Start with center point
        to_process = [(center_x, center_y)]
        landmass_tiles.add((center_x, center_y))
        
        # Target number of tiles based on ellipse area
        target_area = int((target_width * target_height * 3.14159) / 6)  # Roughly elliptical
        
        while to_process and len(landmass_tiles) < target_area:
            current_batch = to_process[:10]  # Process in small batches
            to_process = to_process[10:]
            
            for x, y in current_batch:
                # Check each direction
                for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                    new_x, new_y = x + dx, y + dy
                    
                    if (new_x, new_y) in landmass_tiles:
                        continue
                    
                    # Calculate distance from center
                    dist_x = abs(new_x - center_x)
                    dist_y = abs(new_y - center_y)
                    
                    # Use elliptical probability - higher chance near center
                    ellipse_factor = (dist_x / (target_width / 2)) ** 2 + (dist_y / (target_height / 2)) ** 2
                    
                    if ellipse_factor <= 1.0:
                        # Higher probability near center, random factor for organic shape
                        probability = max(0.1, 0.9 - ellipse_factor * 0.7) * (0.6 + random() * 0.4)
                        
                        if random() < probability:
                            landmass_tiles.add((new_x, new_y))
                            to_process.append((new_x, new_y))

    def add_beaches_to_landmass(self, landmass_tiles):
        """Add beach tiles around the edge of a landmass"""
        beach_tiles = set()
        
        for x, y in landmass_tiles:
            # Check adjacent tiles
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                adj_x, adj_y = x + dx, y + dy
                
                # If adjacent tile is ocean and not already part of landmass
                if (0 <= adj_x < self.width and 0 <= adj_y < self.height and 
                    (adj_x, adj_y) not in landmass_tiles and 
                    self.map_data[adj_y][adj_x] == ocean):
                    
                    # 70% chance to place beach
                    if random() < 0.7:
                        beach_tiles.add((adj_x, adj_y))
        
        # Place beach tiles
        for x, y in beach_tiles:
            self.map_data[y][x] = beach

    def add_landmass_features(self):
        """Add features to existing landmasses"""
        for landmass in self.landmasses:
            biome = landmass['biome']
            tiles = landmass['tiles']
            
            # Convert tiles to list for random selection
            tile_list = list(tiles)
            
            if len(tile_list) < 10:
                continue  # Skip very small landmasses
            
            # Add biome-specific features
            if biome == plains:
                self.add_plains_features(tile_list)
            elif biome == desert:
                self.add_desert_features(tile_list)
            elif biome == snow:
                self.add_snow_features(tile_list)

    def add_plains_features(self, tile_list):
        """Add plains-specific features"""
        num_features = len(tile_list) // 100  # Roughly 1 feature per 100 tiles
        
        for _ in range(max(1, num_features)):
            if not tile_list:
                break
            x, y = choice(tile_list)
            
            # Random feature for plains
            feature = choice([forest, village, tall_grass, ruins, cave])
            
            if 0 <= x < self.width and 0 <= y < self.height:
                self.map_data[y][x] = feature

    def add_desert_features(self, tile_list):
        """Add desert-specific features"""
        num_features = len(tile_list) // 150  # Fewer features in desert
        
        for _ in range(max(1, num_features)):
            if not tile_list:
                break
            x, y = choice(tile_list)
            
            # Random feature for desert
            feature = choice([sand_dune, ruins, cave, obelisk, treasure])
            
            if 0 <= x < self.width and 0 <= y < self.height:
                self.map_data[y][x] = feature

    def add_snow_features(self, tile_list):
        """Add snow-specific features"""
        num_features = len(tile_list) // 120
        
        for _ in range(max(1, num_features)):
            if not tile_list:
                break
            x, y = choice(tile_list)
            
            # Random feature for snow
            feature = choice([ice, pines, cave, crystal, shrine])
            
            if 0 <= x < self.width and 0 <= y < self.height:
                self.map_data[y][x] = feature

    def find_landmass_spawn(self):
        """Find a spawn point on one of the generated landmasses"""
        if not self.landmasses:
            print("No landmasses found! Using fallback spawn.")
            return self.width // 2, self.height // 2
        
        # Choose a random landmass
        chosen_landmass = choice(self.landmasses)
        landmass_tiles = list(chosen_landmass['tiles'])
        
        if not landmass_tiles:
            print("Chosen landmass has no tiles! Using fallback spawn.")
            return self.width // 2, self.height // 2
        
        # Try to find a good spawn point (avoid features if possible)
        suitable_tiles = []
        basic_biomes = [plains, desert, snow]  # Base biome tiles only
        
        for x, y in landmass_tiles:
            if (0 <= x < self.width and 0 <= y < self.height and 
                self.map_data[y][x] in basic_biomes):
                suitable_tiles.append((x, y))
        
        if suitable_tiles:
            spawn_x, spawn_y = choice(suitable_tiles)
            biome_name = "plains" if chosen_landmass['biome'] == plains else \
                        "desert" if chosen_landmass['biome'] == desert else "snow"
            print(f"Spawning player on {biome_name} landmass at ({spawn_x}, {spawn_y})")
            return spawn_x, spawn_y
        else:
            # Fallback to any tile in the landmass
            spawn_x, spawn_y = choice(landmass_tiles)
            print(f"Spawning player on landmass at ({spawn_x}, {spawn_y})")
            return spawn_x, spawn_y

    def find_other_landmass(self, player_x: int, player_y: int, min_distance: int = 50):
        """
        Find a spawn point on a landmass different from the one the player is currently on.
        If the player's coordinate is not on any known landmass, pick a landmass at least
        `min_distance` away from the player's coords (if possible).
        Returns (x, y).
        """
        if not self.landmasses:
            print("No landmasses found! Using fallback spawn.")
            return self.width // 2, self.height // 2

        # Determine which landmass the player is on (if any)
        player_land_idx = None
        for idx, lm in enumerate(self.landmasses):
            if (player_x, player_y) in lm['tiles']:
                player_land_idx = idx
                break

        # Collect candidate landmasses excluding the player's current one
        candidates = []
        for idx, lm in enumerate(self.landmasses):
            if idx == player_land_idx:
                continue
            # compute distance to player's position (use center)
            cx, cy = lm['center']
            dx = cx - player_x
            dy = cy - player_y
            dist2 = dx*dx + dy*dy
            if dist2 >= (min_distance * min_distance):
                candidates.append(lm)

        # If no candidates meet the distance requirement, relax and include all non-player landmasses
        if not candidates:
            candidates = [lm for i, lm in enumerate(self.landmasses) if i != player_land_idx]

        if not candidates:
            # No other landmasses available
            print("No other landmasses available; falling back to find_landmass_spawn().")
            return self.find_landmass_spawn()

        chosen_landmass = choice(candidates)
        landmass_tiles = list(chosen_landmass['tiles'])

        # Prefer base-biome tiles for spawn
        basic_biomes = [plains, desert, snow]
        suitable_tiles = [ (x,y) for x,y in landmass_tiles if 0 <= x < self.width and 0 <= y < self.height and self.map_data[y][x] in basic_biomes ]
        if suitable_tiles:
            spawn_x, spawn_y = choice(suitable_tiles)
            print(f"Spawning on different landmass at ({spawn_x}, {spawn_y})")
            return spawn_x, spawn_y

        # fallback to any tile in chosen landmass
        spawn_x, spawn_y = choice(landmass_tiles)
        print(f"Spawning on different landmass at ({spawn_x}, {spawn_y})")
        return spawn_x, spawn_y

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
    player_x, player_y = game_map.find_landmass_spawn();
    os.system('cls' if os.name == 'nt' else 'clear')
    move_and_redraw(game_map, player_x, player_y)