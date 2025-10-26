import json
from map import Map

def save_character(name, char_class, level, hit_points, mana_points, armor_class, filename="character_save.txt"):
    with open(filename, "w") as f:
        f.write(f"Name: {name}\n")
        f.write(f"Class: {char_class}\n")
        # Save race if available
        if hasattr(save_character, 'char_race'):
            f.write(f"Race: {save_character.char_race}\n")
        f.write(f"Level: {level}\n")
        f.write(f"Hit Points: {hit_points}\n")
        f.write(f"Mana Points: {mana_points}\n")
        f.write(f"Armor Class: {armor_class}\n")
        # Save stats
        if hasattr(save_character, 'stats'):
            stats_str = ", ".join([f"{k}={v}" for k, v in save_character.stats.items()])
            f.write(f"Stats: {stats_str}\n")
        # Save skills with proficiency
        if hasattr(save_character, 'skills'):
            skills_str = ", ".join([
                f"{k}|{v['ability']}|{v['description']}|{int(v.get('proficient', False))}" for k, v in save_character.skills.items()
            ])
            f.write(f"Skills: {skills_str}\n")
        # Save prof_skills
        if hasattr(save_character, 'prof_skills'):
            f.write(f"Prof Skills: {', '.join(save_character.prof_skills)}\n")
        # Save languages
        if hasattr(save_character, 'languages'):
            f.write(f"Languages: {', '.join(save_character.languages)}\n")
        # Save inventory if available
        def serialize_item(item):
            if hasattr(item, 'name') and hasattr(item, 'type'):
                hit_die = getattr(item, 'hitDie', '')
                armor_class = getattr(item, 'armor_class', '')
                return f"{item.name}|{item.type}|{item.current_stack}|{item.max_stack}|{item.equipment_slot if hasattr(item, 'equipment_slot') and item.equipment_slot else ''}|{hit_die}|{armor_class}"
            return str(item)
        if hasattr(save_character, 'inventory'):
            f.write("Inventory: " + ", ".join([serialize_item(item) for item in save_character.inventory]) + "\n")
        # Always save equipment, even if empty
        if hasattr(save_character, 'equipment'):
            f.write("Equipment: " + ", ".join([serialize_item(item) for item in save_character.equipment]) + "\n")
        else:
            f.write("Equipment: \n")
        # Save equipped slots for armor
        if hasattr(save_character, 'equipped_slots'):
            equipped_str = ", ".join([
                f"{slot}={serialize_item(item)}" for slot, item in save_character.equipped_slots.items()
            ])
            f.write(f"Equipped Slots: {equipped_str}\n")
        # Save player position and map coordinates if available
        if hasattr(save_character, 'player_x'):
            f.write(f"Player X: {save_character.player_x}\n")
        if hasattr(save_character, 'player_y'):
            f.write(f"Player Y: {save_character.player_y}\n")
        if hasattr(save_character, 'current_coords'):
            f.write(f"Current Coords: {save_character.current_coords}\n")
    return

def load_character(filename="character_save.txt"):
    character_data = {}
    try:
        with open(filename, "r") as f:
            for line in f:
                key, value = line.strip().split(":", 1)
                character_data[key.strip()] = value.strip()
        # Load inventory, player position and map coordinates if present
        from items import Items
        def deserialize_item(item_str):
            parts = [p.strip() for p in item_str.split("|")]
            if len(parts) >= 4:
                name, type_, current_stack, max_stack = parts[:4]
                equipment_slot = parts[4] if len(parts) > 4 and parts[4] else None
                hit_die = parts[5] if len(parts) > 5 and parts[5] else None
                try:
                    armor_class = int(parts[6]) if len(parts) > 6 and parts[6] else None
                except ValueError:
                    armor_class = None
                itm = Items(name, type_, int(max_stack), equipment_slot=equipment_slot)
                if hit_die:
                    itm.hitDie = hit_die
                if armor_class is not None:
                    itm.armor_class = armor_class
                # ...existing stack logic...
                try:
                    stack_val = int(current_stack)
                    if stack_val < itm.min_stack:
                        stack_val = itm.min_stack
                    elif stack_val > itm.max_stack:
                        stack_val = itm.max_stack
                    itm.set_current_stack(stack_val)
                except Exception:
                    itm.set_current_stack(itm.min_stack)
                return itm
            return item_str
        # Load stats
        if "Stats" in character_data:
            stats = {}
            for stat_pair in character_data["Stats"].split(","):
                if "=" in stat_pair:
                    k, v = stat_pair.split("=")
                    stats[k.strip()] = int(v.strip())
            character_data["Stats"] = stats
        # Load skills with proficiency
        if "Skills" in character_data:
            skills = {}
            for skill_str in character_data["Skills"].split(","):
                parts = [p.strip() for p in skill_str.split("|")]
                if len(parts) >= 4:
                    name, ability, desc, prof = parts[:4]
                    skills[name] = {"ability": ability, "description": desc, "proficient": bool(int(prof))}
            character_data["Skills"] = skills
        # Load prof_skills
        if "Prof Skills" in character_data:
            character_data["Prof Skills"] = [s.strip() for s in character_data["Prof Skills"].split(",") if s.strip()]
        # Load languages
        if "Languages" in character_data:
            character_data["Languages"] = [l.strip() for l in character_data["Languages"].split(",") if l.strip()]
        if "Inventory" in character_data:
            inv = character_data["Inventory"]
            character_data["Inventory"] = [deserialize_item(item) for item in inv.split(",") if item.strip()]
        if "Equipment" in character_data:
            equip = character_data["Equipment"]
            character_data["Equipment"] = [deserialize_item(item) for item in equip.split(",") if item.strip()]
        if "Equipped Slots" in character_data:
            eq_slots = character_data["Equipped Slots"]
            equipped_slots = {}
            for slot_item in eq_slots.split(","):
                if "=" in slot_item:
                    slot, item_str = slot_item.split("=", 1)
                    equipped_slots[slot.strip()] = deserialize_item(item_str.strip())
            character_data["Equipped Slots"] = equipped_slots
        if "Player X" in character_data:
            character_data["Player X"] = int(character_data["Player X"])
        if "Player Y" in character_data:
            character_data["Player Y"] = int(character_data["Player Y"])
        if "Current Coords" in character_data:
            coords_str = character_data["Current Coords"]
            character_data["Current Coords"] = tuple(map(int, coords_str.strip('()').split(',')))
        # Load race
        if "Race" in character_data:
            character_data["Race"] = character_data["Race"]
        return character_data
    except FileNotFoundError:
        print("Save file not found.")
        return None
    

    
def export_map(map_obj):
    return [[tile.symbol for tile in row] for row in map_obj.map_data]

def save_maps(maps, folder="worldSave"):
    """
    Save all region maps into a single world save JSON file in <project>/worldSave/world_save.json.
    The structure is a mapping of "x,y" -> region save payload (same shape as previous region_{x}_{y}.json).
    """
    import os
    folder_path = os.path.join(os.path.dirname(__file__), '..', folder)
    os.makedirs(folder_path, exist_ok=True)
    world_path = os.path.join(folder_path, "world_save.json")

    world_data = {}
    for coords, map_tuple in maps.items():
        if len(map_tuple) == 4:
            map_obj, px, py, enemy_positions = map_tuple
        else:
            map_obj, px, py = map_tuple
            enemy_positions = []
        # Collect river tiles (box-drawing chars)
        river_tiles = []
        for y in range(map_obj.height):
            for x in range(map_obj.width):
                symbol = map_obj.map_data[y][x].symbol
                if symbol in {'│', '─', '┌', '┐', '└', '┘', '├', '┤', '┬', '┴', '┼'}:
                    river_tiles.append((y, x, symbol))

        save_data = {
            "coords": coords,
            "map": export_map(map_obj),
            "player": [px, py],
            "enemies": enemy_positions,
            "rivers": river_tiles
        }
        key = f"{coords[0]},{coords[1]}"
        world_data[key] = save_data

    with open(world_path, "w") as f:
        json.dump(world_data, f)
    return

def load_maps(folder="worldSave"):
    """
    Load a single world save file from <project>/worldSave/world_save.json and reconstruct the
    mapping of coords -> (Map, px, py, enemies)
    """
    import os
    from tile import Tile, plains, forest, pines, mountain, water, village, cave, dungeon, ruins, city, castle, valley, dense_forest, tall_grass, sand_dune, crystal, grave, magic_circle, waterfall, mushroom_patch, campfire, obelisk, fog, lava, ice, swamp, bridge, road, portal, trap, treasure, shrine, ruined_wall, mushroom_patch, desert, snow, grave

    symbol_map = {
        plains.symbol.strip(): plains,
        forest.symbol.strip(): forest,
        pines.symbol.strip(): pines,
        mountain.symbol.strip(): mountain,
        water.symbol.strip(): water,
        village.symbol.strip(): village,
        cave.symbol.strip(): cave,
        dungeon.symbol.strip(): dungeon,
        ruins.symbol.strip(): ruins,
        city.symbol.strip(): city,
        valley.symbol.strip(): valley,
        dense_forest.symbol.strip(): dense_forest,
        tall_grass.symbol.strip(): tall_grass,
        sand_dune.symbol.strip(): sand_dune,
        crystal.symbol.strip(): crystal,
        grave.symbol.strip(): grave,
        magic_circle.symbol.strip(): magic_circle,
        waterfall.symbol.strip(): waterfall,
        mushroom_patch.symbol.strip(): mushroom_patch,
        campfire.symbol.strip(): campfire,
        castle.symbol.strip(): castle,
        obelisk.symbol.strip(): obelisk,
        fog.symbol.strip(): fog,
        lava.symbol.strip(): lava,
        ice.symbol.strip(): ice,
        swamp.symbol.strip(): swamp,
        bridge.symbol.strip(): bridge,
        road.symbol.strip(): road,
        portal.symbol.strip(): portal,
        trap.symbol.strip(): trap,
        treasure.symbol.strip(): treasure,
        shrine.symbol.strip(): shrine,
        ruined_wall.symbol.strip(): ruined_wall,
        mushroom_patch.symbol.strip(): mushroom_patch,
        desert.symbol.strip(): desert,
        snow.symbol.strip(): snow,
        grave.symbol.strip(): grave,
        '│': Tile('│', '\033[34m'), '─': Tile('─', '\033[34m'),
        '┌': Tile('┌', '\033[34m'), '┐': Tile('┐', '\033[34m'),
        '└': Tile('└', '\033[34m'), '┘': Tile('┘', '\033[34m'),
        '├': Tile('├', '\033[34m'), '┤': Tile('┤', '\033[34m'),
        '┬': Tile('┬', '\033[34m'), '┴': Tile('┴', '\033[34m'),
        '┼': Tile('┼', '\033[34m'),
    }

    folder_path = os.path.join(os.path.dirname(__file__), '..', folder)
    world_path = os.path.join(folder_path, "world_save.json")
    maps = {}
    if not os.path.exists(world_path):
        return maps

    with open(world_path, "r") as f:
        world_data = json.load(f)

    for key, data in world_data.items():
        # key format is "x,y"
        coords = tuple(int(p) for p in key.split(','))
        map_obj = Map(len(data["map"][0]), len(data["map"]))
        map_obj.map_data = [
            [symbol_map.get(symbol.strip(), plains) for symbol in row]
            for row in data["map"]
        ]
        # Restore river tiles
        for y, x, symbol in data.get("rivers", []):
            map_obj.map_data[y][x] = symbol_map.get(symbol, Tile(symbol, '\033[34m'))
        px, py = data["player"]
        enemy_positions = data.get("enemies", [])
        maps[coords] = (map_obj, px, py, enemy_positions)
    return maps


# ---------------------- Fast binary save/load (RLE + zlib) ----------------------
import os, struct, zlib, tempfile, threading


def _build_tile_id_map():
    """Build mapping from Tile.symbol -> small integer id and reverse id -> Tile instance.
    This is best-effort: inspects the `tile` module for Tile instances.
    """
    try:
        import tile as tile_module
    except Exception:
        return {}, {}
    tile_to_id = {}
    id_to_tile = {}
    next_id = 1
    from tile import Tile
    for name, val in vars(tile_module).items():
        if isinstance(val, Tile):
            sym = val.symbol
            if sym not in tile_to_id:
                tile_to_id[sym] = next_id
                id_to_tile[next_id] = val
                next_id += 1
    return tile_to_id, id_to_tile


def _ints_to_rle_bytes(ints):
    """Encode sequence of ints using simple RLE into bytes using struct '<HI' for (value,uint16, count,uint32).
    """
    if not ints:
        return b""
    out = bytearray()
    last = ints[0]
    count = 1
    for v in ints[1:]:
        if v == last:
            count += 1
            if count >= 0xFFFFFFFF:
                out += struct.pack('<HI', last, count)
                count = 0
        else:
            out += struct.pack('<HI', last, count)
            last = v
            count = 1
    if count:
        out += struct.pack('<HI', last, count)
    return bytes(out)


def _rle_bytes_to_ints(data):
    out = []
    off = 0
    L = len(data)
    while off + 6 <= L:
        val, cnt = struct.unpack_from('<HI', data, off)
        out.extend([val] * cnt)
        off += 6
    return out


def save_world_fast(maps, filename=None, folder='worldSave', compress_level=1, async_write=True, atomic=True):
    """
    Fast binary save of `maps` (dict mapping coords -> (Map, px, py[, enemies])).
    Writes a single binary file (world_fast.bin) by default.
    - compress_level: zlib compression level (1..9)
    - async_write: run write in background thread and return Thread object
    - atomic: write to temp file and os.replace for atomic update
    Returns the Thread object if async_write True, else None.
    """
    folder_path = os.path.join(os.path.dirname(__file__), '..', folder)
    os.makedirs(folder_path, exist_ok=True)
    if filename is None:
        filename = os.path.join(folder_path, 'world_fast.bin')
    else:
        filename = os.path.join(folder_path, filename)

    tile_to_id, _ = _build_tile_id_map()

    def _worker():
        parts = []
        for coords, map_tuple in maps.items():
            if len(map_tuple) == 4:
                map_obj, px, py, enemies = map_tuple
            else:
                map_obj, px, py = map_tuple
                enemies = []
            # flatten to ids
            ids = []
            for row in map_obj.map_data:
                for tile in row:
                    ids.append(tile_to_id.get(tile.symbol, 0))
            rle = _ints_to_rle_bytes(ids)
            comp = zlib.compress(rle, level=compress_level)
            header = struct.pack('<iiHHiiI', coords[0], coords[1], map_obj.width, map_obj.height, px, py, len(comp))
            parts.append((header, comp))

        # write file
        if atomic:
            fd, tmp = tempfile.mkstemp(prefix='world_fast_', dir=os.path.dirname(filename))
            try:
                with os.fdopen(fd, 'wb') as f:
                    f.write(b'WORLDFST')
                    f.write(b'\x01' + b'\x00' * 7)
                    f.write(struct.pack('<I', len(parts)))
                    for header, comp in parts:
                        f.write(header)
                        f.write(comp)
                os.replace(tmp, filename)
            finally:
                if os.path.exists(tmp):
                    try:
                        os.remove(tmp)
                    except Exception:
                        pass
        else:
            with open(filename, 'wb') as f:
                f.write(b'WORLDFST')
                f.write(b'\x01' + b'\x00' * 7)
                f.write(struct.pack('<I', len(parts)))
                for header, comp in parts:
                    f.write(header)
                    f.write(comp)

    if async_write:
        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        return t
    else:
        _worker()
        return None


def load_world_fast(path=None, folder='worldSave'):
    """
    Load world saved by save_world_fast. Returns maps dict in the same shape as save.
    """
    if path is None:
        folder_path = os.path.join(os.path.dirname(__file__), '..', folder)
        path = os.path.join(folder_path, 'world_fast.bin')
    if not os.path.exists(path):
        return {}

    tile_to_id, id_to_tile = _build_tile_id_map()
    # invert tile_to_id -> id -> Tile instance by symbol mapping
    id_to_tile_obj = {v: id_to_tile.get(v) for v in id_to_tile}

    maps = {}
    with open(path, 'rb') as f:
        magic = f.read(8)
        if magic != b'WORLDFST':
            raise ValueError('Not a world_fast file')
        _ = f.read(8)
        count, = struct.unpack('<I', f.read(4))
        for _ in range(count):
            coords_x, coords_y, width, height, px, py, comp_len = struct.unpack('<iiHHiiI', f.read(24))
            comp = f.read(comp_len)
            rle = zlib.decompress(comp)
            ids = _rle_bytes_to_ints(rle)
            # build map object
            from map import Map
            import tile as tile_module
            # try to reconstruct using existing Tile instances by matching tile_to_id
            symbol_map = {}
            for name, val in vars(tile_module).items():
                if hasattr(val, 'symbol'):
                    symbol_map[val.symbol] = val

            map_obj = Map(width, height)
            data = []
            idx = 0
            for y in range(height):
                row = []
                for x in range(width):
                    tid = ids[idx] if idx < len(ids) else 0
                    idx += 1
                    tile_inst = id_to_tile_obj.get(tid)
                    if tile_inst is None:
                        # fallback: try to find by matching tile_to_id
                        found = None
                        for sym, id_ in tile_to_id.items():
                            if id_ == tid:
                                found = symbol_map.get(sym)
                                break
                        tile_inst = found if found is not None else tile_module.plains
                    row.append(tile_inst)
                data.append(row)
            map_obj.map_data = data
            maps[(coords_x, coords_y)] = (map_obj, px, py, [])
    return maps