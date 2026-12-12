import sys

import os
import shutil

classic = "--classic" in sys.argv
size = shutil.get_terminal_size()
if __name__ == "__main__" and not classic and (
    "--plain" in sys.argv or os.name != "nt" or not sys.stdin.isatty()
    or not sys.stdout.isatty() or size.columns < 80 or size.lines < 24
):
    from terminal import main
    main()
    sys.exit()

import msvcrt
import time
import random
import textwrap

from character import player, races, open_inventory
from map import ChunkManager, draw_status_bar, draw_hud, get_tile_at, save_world, load_world, draw_world, get_key
from tile import ANSI_RED, ANSI_RESET, cave, dungeon, ruins, mountain, valley, exit_tile, village, city, plains
from tile import enemy_skeleton, enemy_bandit, enemy_wolf, enemy_zombie, enemy_bandit_leader, enemy_spider, enemy_slime, enemy_bandit_archer, enemy_witch, enemy_minotaur
from saving import save_character, load_character
from items import Items

#--------------------------------------Weapons---------------------------------------------
## D&D 5e hit dice for weapons
sword = Items("Sword", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
axe = Items("Axe", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
bow = Items("Bow", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
dagger = Items("Dagger", "weapon", 1, equipment_slot="main hand", hitDie='1d4')
mace = Items("Mace", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
longsword = Items("Longsword", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
shortsword = Items("Shortsword", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
greatsword = Items("Greatsword", "weapon", 1, equipment_slot="main hand", hitDie='2d6')
rapier = Items("Rapier", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
scimitar = Items("Scimitar", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
halberd = Items("Halberd", "weapon", 1, equipment_slot="main hand", hitDie='1d10')
spear = Items("Spear", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
trident = Items("Trident", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
warhammer = Items("Warhammer", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
club = Items("Club", "weapon", 1, equipment_slot="main hand", hitDie='1d4')
flail = Items("Flail", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
morningstar = Items("Morningstar", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
quarterstaff = Items("Quarterstaff", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
crossbow = Items("Crossbow", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
handaxe = Items("Handaxe", "weapon", 1, equipment_slot="main hand", hitDie='1d6')
battleaxe = Items("Battleaxe", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
sling = Items("Sling", "weapon", 1, equipment_slot="main hand", hitDie='1d4')
throwing_knife = Items("Throwing Knife", "weapon", 1, equipment_slot="main hand", hitDie='1d4')
whip = Items("Whip", "weapon", 1, equipment_slot="main hand", hitDie='1d4')
katana = Items("Katana", "weapon", 1, equipment_slot="main hand", hitDie='1d8')
staff = Items("Staff", "weapon", 1, equipment_slot="main hand", hitDie='1d6')

#--------------------------------------Equipment---------------------------------------------
helmet = Items("Helmet", "equipment", 1, equipment_slot="head")
chainmail = Items("Chainmail", "equipment", 1, equipment_slot="torso")
plate_armor = Items("Plate Armor", "equipment", 1, equipment_slot="torso")
leather_armor = Items("Leather Armor", "equipment", 1, equipment_slot="torso")
wooden_shield = Items("Shield", "equipment", 1, equipment_slot="offhand", ac=2)
boots = Items("Boots", "equipment", 1, equipment_slot="boots")
greaves = Items("Greaves", "equipment", 1, equipment_slot="legs")
visor = Items("Visor", "equipment", 1, equipment_slot="head")
tabard = Items("Tabard", "equipment", 1, equipment_slot="torso")
surcoat = Items("Surcoat", "equipment", 1, equipment_slot="torso")

#--------------------------------------Currency---------------------------------------------

copper_coin = Items("Copper Coin(s)", "currency", 1,)
silver_coin = Items("Silver Coin(s)", "currency", 1,)
gold_coin = Items("Gold Coin(s)", "currency", 1,)
health_potion = Items("Health Potion", "consumable", 3)
food_ration = Items("Food Ration", "consumable", 5)
water_flask = Items("Water Flask", "consumable", 2)
torch = Items("Torch", "tool", 1, equipment_slot="offhand")

width, height = size

cm = ChunkManager()

game_running = True

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def save_game(character):
    # Save enemy positions for the current map
    save_character.player_x = character.player_x
    save_character.player_y = character.player_y 
    save_character.current_coords = (character.player_x, character.player_y)
    save_character.inventory = character.inventory if hasattr(character, 'inventory') else []
    save_character.equipment = character.equipment if hasattr(character, 'equipment') else []
    save_character.equipped_slots = getattr(character, 'equipped_slots', {})
    save_character.languages = character.languages if hasattr(character, 'languages') else []
    save_character.skills = character.skills if hasattr(character, 'skills') else []
    save_character.prof_skills = character.prof_skills if hasattr(character, 'prof_skills') else []
    save_character.stats = character.stats if hasattr(character, 'stats') else {}
    save_character.char_race = character.char_race if hasattr(character, 'char_race') else 'Human'
    save_character.experience = character.experience if hasattr(character, 'experience') else 0
    save_character(
        character.name if hasattr(character, 'name') and character.name else 'Unknown',
        character.char_class if hasattr(character, 'char_class') else 'Warrior',
        character.level if hasattr(character, 'level') else 1,
        character.hit_points if hasattr(character, 'hit_points') else 0,
        character.mana_points if hasattr(character, 'mana_points') else 0,
        character.armor_class if hasattr(character, 'armor_class') else 0,
    )

    cm.save_all()
    save_world(cm, character.player_x, character.player_y)

def get_string(prompt=""):
    print(prompt, end="", flush=True)
    chars = []
    while True:
        ch = msvcrt.getch()
        if ch in {b'\r', b'\n'}:  # Enter key
            print()
            break
        elif ch == b'\x08':  # Backspace
            if chars:
                chars.pop()
                print('\b \b', end="", flush=True)
        else:
            chars.append(ch.decode())
            print(ch.decode(), end="", flush=True)
    return ''.join(chars)

def draw_player(x, y, chunk):
    # Only draw if within bounds of the chunk
    if 0 <= y < len(chunk) and 0 <= x < len(chunk[0]):
        print(f"\033[{y+1};{x+1}H{ANSI_RED}@{ANSI_RESET}", end='', flush=True)

def erase_player(x, y, chunk):
    # Only erase if within bounds of the chunk
    if 0 <= y < len(chunk) and 0 <= x < len(chunk[0]):
        print(f"\033[{y+1};{x+1}H{chunk[y][x].symbol}", end='', flush=True)

def start_game(character):
    cm = ChunkManager()
    clear_screen()
    load_world(character.player_x, character.player_y)  

    draw_hud(character)
    while True:
        draw_world(cm, character)

        key = get_key()
        if key == "q":
            save_game(character)
            break

        dx = dy = 0
        if key == "w": dy = -1
        elif key == "s": dy = 1
        elif key == "a": dx = -1
        elif key == "d": dx = 1
        elif key == "i":
            open_inventory(character, width, height)
            draw_hud(character)
            continue

        nx, ny = character.player_x + dx, character.player_y + dy

        tile = get_tile_at(cm, nx, ny)

        if tile.enterable:
            draw_status_bar("Press Enter to enter.")
        else:
            draw_status_bar()

        if not tile.blocked:
            character.player_x, character.player_y = nx, ny


def draw_cave(game_map, player_x, player_y, character, prev_pos=None, discovered=None):
    # Determine light radius
    base_radius = 1
    if races[character.char_race]['darkvision']:
        base_radius = 100
    for item in getattr(character, 'equipment', []):
        if hasattr(item, 'name') and item.name.lower() in ['torch', 'lantern', 'lamp']:
            base_radius = 3
            break
    # Track discovered tiles
    if discovered is None:
        if not hasattr(draw_cave, 'discovered'):
            draw_cave.discovered = set()
        discovered = draw_cave.discovered
    # Add current visible tiles to discovered
    visible_now = set()
    for y in range(game_map.height):
        for x in range(game_map.width):
            if abs(x - player_x) + abs(y - player_y) <= base_radius:
                visible_now.add((x, y))
    # Redraw only the positions in visible_now and previous position
    positions_to_redraw = set(visible_now)
    if prev_pos:
        px, py = prev_pos
        positions_to_redraw.add((px, py))
    # Update discovered tiles
    discovered.update(visible_now)
    # Draw visible tiles
    for x, y in positions_to_redraw:
        print(f"\033[{y+1};{x+1}H", end="")
        if (x, y) == (player_x, player_y):
            print(f'{ANSI_RED}@{ANSI_RESET}', end='')
        else:
            print(game_map.map_data[y][x].symbol, end='')
    # Hide tiles that are no longer visible
    for x, y in discovered:
        if (x, y) not in visible_now:
            print(f"\033[{y+1};{x+1}H ", end='')

    print("", end='', flush=True)
    
def main_menu():
    clear_screen()

    logo = r'''
                  ______________
            ,===:'.,            `-._                
                `:.`---.__         `-._             
                `:.     `--.         `.             
                   \.        `.         `.         
           .(,,(,   \.         `.   ____,-`.,                           ____   _   _   ____
        (,'     `/   \.   ,--.___`.'                                   |  _ \ | \ | | |  _ \
    ,  ,'  ,--.  `,   \.;'         `                                   | | | ||  \| | | | | |
    ` {D, {    \  :    \;                                              | |_| || |\  | | |_| |
        V,,'   /  /    //                                              |____/ |_| \_| |____/ 
        j;    /  ,' ,-//.    ,---.      ,
        f\;' /  ,' /  _  \  /  _  \   / /
             \   `'  / \  `'  / \  `.' /
              `.___,'   `.__,'   `.__,'  
    '''

    mountain = [
    "        __   /^^\\         __        /^^^^^\\         __   /^^\\         ",
    "       /  \\_/    \\___    /  \\______/       \\___    /  \\_/    \\___     ",
    "   ___/     \\        \\__/         /            \\__/              \\    ",
    "  /          \\___      /          \\             _/                \\   ",
    " /               \\   _/            \\         __/                   \\  ",
    "/                 \\_/               \\_______/                       \\ ",
    ]

    animations = True
    menu_options = ["Start Game", "Load Game", "Settings", "Quit"]
    selected = 0
    while True:
        clear_screen()
        print(f"{'+' + ('=' * (width - 2)) + '+'}")
        print(f"{'MAIN MENU':^{width}}")
        print(f"{'+' + ('=' * (width - 2)) + '+'}")
        for idx, option in enumerate(menu_options):
            option_text = f"{option.center(width)}"
            if idx == selected:
                # White background, black text
                print(f"\033[47m\033[30m{option_text}\033[0m")
            else:
                print(option_text)
        for line in logo.strip("\n").splitlines():
            # Keep the dragon and lettering together on an 80-column console.
            if len(line.rstrip()) > width:
                left, right = line[:60].rstrip(), line[60:].strip()
                line = left + right.rjust(width-len(left)-1)
            print(line.rstrip())
        remaining = max(0, height - 8 - len(logo.strip('\n').splitlines()))
        for line in mountain[:remaining]:
           print((line * ((width // len(line)) + 1))[:width])
        key = msvcrt.getch()
        if key == b'w' and selected > 0:
            selected -= 1
        elif key == b's' and selected < len(menu_options) - 1:
            selected += 1
        elif key in {b'\r', b'\n'}:
            if not classic and selected in (0, 1):
                from panels import launch
                try:
                    launch(selected == 0, animations)
                finally:
                    print("\033[?25h", end="", flush=True)
            elif selected == 0:
                plr = player.create_new_game(player, width, height)
                start_game(plr)
            elif selected == 1:
                char_data = load_character()
                if char_data:
                    loaded_player = player(
                        char_data.get('Name', 'Unknown'),
                        char_data.get('Class', 'Warrior'),
                        char_data.get('Race', 'Human'),
                        int(char_data.get('Level', 1))
                    )
                    # Set additional fields after construction
                    loaded_player.hit_points = int(char_data.get('Hit Points', 0))
                    loaded_player.mana_points = int(char_data.get('Mana Points', 0))
                    loaded_player.armor_class = int(char_data.get('Armor Class', 0))
                    loaded_player.stats = char_data.get('Stats', {})
                    loaded_player.skills = char_data.get('Skills', {})
                    loaded_player.prof_skills = char_data.get('Prof Skills', [])
                    loaded_player.languages = char_data.get('Languages', [])
                    loaded_player.restore_inventory(char_data.get('Inventory', []))
                    loaded_player.equipment = char_data.get('Equipment', [])
                    loaded_player.equipped_slots = char_data.get('Equipped Slots', {})
                    loaded_player.player_x = int(char_data.get('Player X', 0))
                    loaded_player.player_y = int(char_data.get('Player Y', 0))
                    loaded_player.current_coords = char_data.get('Current Coords', (0, 0))
                    loaded_player.experience = int(char_data.get('Experience', 0))
                    try:
                        load_world(loaded_player.player_x, loaded_player.player_y)
                    except Exception:
                        loaded_maps = None

                    start_game(loaded_player)
                else:
                    print("No save file found. Press any key to return to menu.")
                    msvcrt.getch()
            elif selected == 2:
                from panels import choose
                setting = choose("Settings", ["Animations on", "Animations off"])
                if setting:
                    animations = setting == "Animations on"
            elif selected == 3:
                quit()
                break

def starting_screen():
    print(f"{'▀' * (width)}")
    print(f"{'DND':^{width}}")
    print(f"{'▀' * (width)}")
    print()
    print("Press any key to continue...")
    msvcrt.getch()
    main_menu()

if __name__ == "__main__":
    starting_screen()

