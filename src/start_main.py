import os
import msvcrt
import time
import random
import textwrap

from character import classes, races, languages, player
from map import Map, generate_cave_map, generate_dungeon_map
from tile import ANSI_RED, ANSI_RESET, cave, dungeon, ruins, mountain, valley, exit_tile, village, city, plains
from tile import enemy_skeleton, enemy_bandit, enemy_wolf, enemy_zombie, enemy_bandit_leader, enemy_spider, enemy_slime, enemy_bandit_archer, enemy_witch, enemy_minotaur
from saving import save_character, load_character, save_maps, load_maps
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

width = os.get_terminal_size().columns
height = os.get_terminal_size().lines

global maps

game_running = True

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def save_game(character, current_coords, maps, player_x, player_y, game_map):
    # Save enemy positions for the current map
    enemy_positions = get_enemy_positions(game_map)
    if current_coords in maps:
        # Update tuple to include enemy positions
        old_map_tuple = maps[current_coords]
        if len(old_map_tuple) == 3:
            maps[current_coords] = (game_map, player_x, player_y, enemy_positions)
        else:
            maps[current_coords] = (*old_map_tuple[:3], enemy_positions)
    else:
        maps[current_coords] = (game_map, player_x, player_y, enemy_positions)
    save_character.player_x = player_x 
    save_character.player_y = player_y 
    save_character.current_coords = current_coords
    save_character.inventory = character.inventory if hasattr(character, 'inventory') else []
    save_character.equipment = character.equipment if hasattr(character, 'equipment') else []
    save_character.equipped_slots = getattr(character, 'equipped_slots', {})
    save_character.languages = character.languages if hasattr(character, 'languages') else []
    save_character.skills = character.skills if hasattr(character, 'skills') else []
    save_character.prof_skills = character.prof_skills if hasattr(character, 'prof_skills') else []
    save_character.stats = character.stats if hasattr(character, 'stats') else {}
    save_character.char_race = character.char_race if hasattr(character, 'char_race') else 'Human'
    save_character(
        character.name if hasattr(character, 'name') and character.name else 'Unknown',
        character.char_class if hasattr(character, 'char_class') else 'Warrior',
        character.level if hasattr(character, 'level') else 1,
        character.hit_points if hasattr(character, 'hit_points') else 0,
        character.mana_points if hasattr(character, 'mana_points') else 0,
        character.armor_class if hasattr(character, 'armor_class') else 0,
    )

    maps[current_coords] = (game_map, player_x, player_y, enemy_positions)
    save_maps(maps)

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


def show_info(class_name):
    info = { class_name: classes.get(class_name, {}).get("description", None) }
    races_selected = False
    if info.get(class_name) is None:
        info = { class_name: races.get(class_name, {}).get("description", None) }
        races_selected = True

    if races_selected:
        clear_screen()
        print(f"{'+' + ('=' * (width - 2)) + '+'}")
        print(f"{'Race Info: ':^{width}}")
        print(f"{'+' + ('=' * (width - 2)) + '+'}")
        print(f"{class_name:^{width}}")
        print()
        print(f"{info.get(class_name, 'No info available.'):^{width}}")
        print()
        print(f"{'Languages:':^{width}}")
        for lang in races.get(class_name, {}).get("languages", []):
            print(f"{lang:^{width}}")
        print()
        print(f"{'Bonus Proficiencies:':^{width}}")
        for prof in races.get(class_name, {}).get("bonus", []):
            print(f"{prof:^{width}}")
        print()
    else:
        clear_screen()
        print(f"{'+' + ('=' * (width - 2)) + '+'}")
        print(f"{'Class Info: ':^{width}}")
        print(f"{'+' + ('=' * (width - 2)) + '+'}")
        print(f"{class_name:^{width}}")
        print()
        print(f"{info.get(class_name, 'No info available.'):^{width}}")
        print()
        hitpoints = classes.get(class_name, {}).get('hit_points', 0)
        manapoints = classes.get(class_name, {}).get('mana_points', 0)
        skills = classes.get(class_name, {}).get('skills', [])
        print(f"Hit Points: {hitpoints}".center(width))
        print(f"Mana Points: {manapoints}".center(width))
        print(f"{'Skills:':^{width}}")
        for skill in skills:
            print(f"{skill:^{width}}")
        print()
    print("Press any key to return . . .")
    msvcrt.getch()

def create_new_game():
    class_selected = 0
    race_selected = 0
    race_confirmed, class_confirmed = False, False
    class_names = list(classes.keys())
    race_names = list(races.keys())
    clear_screen()
    print("Creating a new game...")
    box_width = 40
    box_x = (width - box_width) // 2
    box_y = height // 4
    print("\n" * box_y)
    print(" " * box_x + "+" + "-" * (box_width - 2) + "+")
    print(" " * box_x + "|{:^{w}}|".format("Character Creation", w=box_width-2))
    print(" " * box_x + "+" + "-" * (box_width - 2) + "+")
    print(f'{"":^{box_x}}', end="")
    name = get_string("enter your character name: ")
    while True:
        if not race_confirmed:
            clear_screen()
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            print(f"{'Choose your character race: ':^{width}}")
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            for idx, race in enumerate(race_names):
                option_text = race.center(width)
                line = f"{option_text}"
                if idx == race_selected:
                    print(f"\033[47m\033[30m{line}\033[0m")
                else:
                    print(line)
            print("Press I for info and enter to select")
            key = msvcrt.getch()
            if key == b'w' and race_selected > 0:
                race_selected -= 1
            elif key == b's' and race_selected < len(race_names) - 1:
                race_selected += 1
            elif key == b'i':
                show_info(race_names[race_selected])
            elif key in {b'\r', b'\n'}:
                print(f"\nYou chose: {race_names[race_selected]}")
                input("Press any key to continue...")
                if "one extra" in races.get(race_names[race_selected], {}).get("languages", []):
                    print(f"{'You gain proficiency in one extra language of your choice.':^{width}}")
                    print(f"{'Choose your extra language: ':^{width}}")
                    extra_language_selected = 0
                    extra_language_names = languages.copy()
                    while True:
                        clear_screen()
                        print(f"{'+' + ('=' * (width - 2)) + '+'}")
                        print(f"{'Choose your extra language: ':^{width}}")
                        print(f"{'+' + ('=' * (width - 2)) + '+'}")
                        for idx, lang in enumerate(extra_language_names):
                            option_text = lang.center(width)
                            line = f"{option_text}"
                            if idx == extra_language_selected:
                                print(f"\033[47m\033[30m{line}\033[0m")
                            else:
                                print(line)
                        print("Press I for info and enter to select")
                        key = msvcrt.getch()
                        if key == b'w' and extra_language_selected > 0:
                            extra_language_selected -= 1
                        elif key == b's' and extra_language_selected < len(extra_language_names) - 1:
                            extra_language_selected += 1
                        elif key in {b'\r', b'\n'}:
                            if extra_language_names[extra_language_selected] in races.get(race_names[race_selected], {}).get("languages", []):
                                print(f"\nYou cannot choose a language you already speak.")
                                input("Press any key to continue...")
                            else:
                                print(f"\nYou chose: {extra_language_names[extra_language_selected]}")
                                input("Press any key to continue...")
                                break
                race_confirmed = True
        elif not class_confirmed:
            clear_screen()
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            print(f"{'Choose your character class: ':^{width}}")
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            for idx, clss in enumerate(class_names):
                option_text = clss.center(width)
                line = f"{option_text}"
                if idx == class_selected:
                    print(f"\033[47m\033[30m{line}\033[0m")
                else:
                    print(line)
            print("Press I for info and enter to select")

            key = msvcrt.getch()
            if key == b'w' and class_selected > 0:
                class_selected -= 1
            elif key == b's' and class_selected < len(class_names) - 1:
                class_selected += 1
            elif key == b'i':
                show_info(class_names[class_selected])
            elif key in {b'\r', b'\n'}:
                clear_screen()
                box_width = 60
                box_x = (width - box_width) // 2
                box_y = height // 6
                while True:
                    hitpoints = classes.get(class_names[class_selected], {}).get('hit_points', 0)
                    manapoints = classes.get(class_names[class_selected], {}).get('mana_points', 0)
                    skills = classes.get(class_names[class_selected], {}).get('skills', [])
                    desc = classes.get(class_names[class_selected], {}).get('description', '')
                    desc_lines = textwrap.wrap(desc, width=box_width-4)  # 4 for padding
                    clear_screen()
                    print("\n" * box_y)
                    print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                    print(" " * box_x + "│{:^{w}}│".format(f"Class: {class_names[class_selected]}", w=box_width-2))
                    print(" " * box_x + "├" + "─" * (box_width - 2) + "┤")
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "│{:<{w}}│".format("Description: ", w=box_width-2))
                    for line in desc_lines:
                        print(" " * box_x + "│ {:<{w}} │".format(line, w=box_width-4))
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "│{:<{w}}│".format(f"HitPoints: {hitpoints}", w=box_width-2))
                    print(" " * box_x + "│{:<{w}}│".format(f"ManaPoints: {manapoints}", w=box_width-2))
                    print(" " * box_x + "│{:<{w}}│".format(f"Skills: {', '.join(skills)}", w=box_width-2))
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "│{:^{w}}│".format("", w=box_width-2))
                    print(" " * box_x + "├" + "─" * (box_width - 2) + "┤")
                    print(" " * box_x + "│{:^{w}}│".format(f"Confirm Class? '{class_names[class_selected]}'? (Y/N)", w=box_width-2))
                    print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                    confirm = msvcrt.getch().lower()
                
                    if confirm == b'y':
                        print()
                        print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                        print(" " * box_x + "│{:^{w}}│".format(f"'{class_names[class_selected]}' confirmed!", w=box_width-2))
                        print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                        msvcrt.getch()
                        plr = player(name, class_names[class_selected], race_names[race_selected], 1)
                        if 'one extra' in plr.languages:
                            plr.languages.remove('one extra')
                            plr.languages.append(extra_language_names[extra_language_selected])
                        class_confirmed = True
                        break
                    elif confirm == b'n':
                        break
                    elif confirm == b'd' and class_selected < len(class_names) - 1:
                        class_selected += 1
                    elif confirm == b'a' and class_selected > 0 and class_selected != 0:
                        class_selected -= 1

        else:
            clear_screen()
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            print(f"{'Choose your stats: ':^{width}}")
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            print(f"{'Options: ':^{width}}")
            print(f"{'1. Roll for Stats':^{width}}")
            print(f"{'2. Use Point Buy ':^{width}}")
            print(f"{'3. Standard Array':^{width}}")
            while True:
                key = msvcrt.getch()
                if key == b'1' or key == b'3':
                    clear_screen()
                    stat_selected = 0
                    if key == b'1':
                        temp_stats = roll_stats()
                    else:
                        temp_stats = [15, 14, 13, 12, 10, 8]

                    original_stats = plr.stats.copy()
                    while len(temp_stats) > 0:
                        clear_screen()
                        print(f"{'Available Stats:':^{width}}")
                        print(f"{temp_stats}".center(width))
                        print(f"{'Assign Stats:':^{width}}")
                        print()
                        for idx, stat in enumerate(plr.stats):
                            option_text = str(stat).center(width)
                            if plr.stats[stat] != 0:
                                option_text = f"{stat} ({plr.stats[stat]})".center(width)
                            line = f"{option_text}"
                            if idx == stat_selected:
                                print(f"\033[47m\033[30m{line}\033[0m")
                            else:
                                print(line)

                        print()
                        print(f"{'Proficient Skills:':^{width}}")
                        for skill in plr.prof_skills:
                            corresponding_ability = plr.skills[skill]["ability"]
                            line = f"{skill} : {corresponding_ability[:3].upper()}"
                            print(f"{line:^{width}}")

                        key = msvcrt.getch()
                        if key == b'w' and stat_selected > 0:
                            stat_selected -= 1
                        elif key == b's' and stat_selected < len(plr.stats) - 1:
                            stat_selected += 1
                        elif key in {b'\r', b'\n'}:
                            if plr.stats[plr.getSelectedStat(stat_selected)] == original_stats[plr.getSelectedStat(stat_selected)]:
                                num_selected = 0
                                while True:
                                    clear_screen()
                                    print(f"{'+' + ('=' * (width - 2)) + '+'}")
                                    print(f"{'Choose stat: ':^{width}}")
                                    print(f"{'+' + ('=' * (width - 2)) + '+'}")
                                    for idx, stat_num in enumerate(temp_stats):
                                        option_text = str(stat_num).center(width)
                                        line = f"{option_text}"
                                        if idx == num_selected:
                                            print(f"\033[47m\033[30m{line}\033[0m")
                                        else:
                                            print(line)
                                    key = msvcrt.getch()
                                    if key == b'w' and num_selected > 0:
                                        num_selected -= 1
                                    elif key == b's' and num_selected < len(temp_stats) - 1:
                                        num_selected += 1
                                    elif key in {b'\r', b'\n'}:
                                        plr.stats[plr.getSelectedStat(stat_selected)] += temp_stats[num_selected]
                                        temp_stats.remove(temp_stats[num_selected])
                                        break
                                    elif key in {b'\x08', b'\1xb'}:
                                        # Escape key to go back
                                        break

                            else:
                                print(f"\nYou already assigned a value to {plr.getSelectedStat(stat_selected)}.")
                                input("Press any key to continue...")
                    clear_screen()
                    print(f"{'+' + ('=' * (width - 2)) + '+'}")
                    print(f"{'Character Stats: ':^{width}}")
                    print(f"{'+' + ('=' * (width - 2)) + '+'}")
                    print("Stats after assignment:".center(width))
                    for stat, value in plr.stats.items():
                        print(f"{stat}: {value}".center(width))
                    
                    input("Press any key to continue...")
                    plr.updateAC()
                    start_game(plr, None)
                elif key == b'2':
                    stats, points, costs = point_buy()
                    stat_selected = 0
                    w, s = False, False
                    while points > 0:
                        clear_screen()
                        print(f"{'Point Buy Stats: ':^{width}}")
                        print(f"Assign stats...".center(width))
                        print()
                        for idx, stat in enumerate(plr.stats):
                            option_text = str(stat).center(width)
                            if plr.stats[stat] != 0:
                                option_text = f"{stat} ({plr.stats[stat]})".center(width)
                            line = f"{option_text}"
                            if idx == stat_selected:
                                print(f"\033[47m\033[30m{line}\033[0m")
                            else:
                                print(line)
                        print()
                        print(f"{'Points Remaining: ' + str(points):^{width}}")
                        key = msvcrt.getch()
                        if key == b'w' and stat_selected > 0:
                            stat_selected -= 1
                        elif key == b's' and stat_selected < len(plr.stats) - 1:
                            stat_selected += 1
                        elif key in {b'\r', b'\n'}:
                            stat_upgrade = max(8, plr.stats[plr.getSelectedStat(stat_selected)])
                            mod = plr.stats[plr.getSelectedStat(stat_selected)]
                            while True:
                                clear_screen()
                                print(f"{'Point Buy Stats: ':^{width}}")
                                print(f"Assign stats...".center(width))
                                print()                                

                                for idx, stat in enumerate(plr.stats):
                                    option_text = str(stat).center(width)
                                    if idx == stat_selected:
                                        option_text = f"{stat} | {stat_upgrade}".center(width)
                                    line = f"{option_text}"
                                    if idx == stat_selected:
                                        print(f"\033[47m\033[30m{line}\033[0m")
                                    else:
                                        print(line)
                                print()
                                print(f"{'Points Remaining: ' + str(points):^{width}}")

                                key = msvcrt.getch()
                                if key == b'w' and stat_upgrade <= 14 and points >= costs.get(stat_upgrade + 1, 0):
                                    stat_upgrade += 1
                                    s = False
                                elif key == b's' and stat_upgrade > 8:
                                    stat_upgrade -= 1
                                    s = True
                                elif key in {b'\r', b'\n'} and stat_upgrade != plr.stats[plr.getSelectedStat(stat_selected)]:
                                    if s:
                                        plr.stats[plr.getSelectedStat(stat_selected)] = (stat_upgrade)

                                        if stat_upgrade in costs:
                                            points += costs[stat_upgrade]
                                        break
                                    elif stat_upgrade <= 14 and points >= costs.get(stat_upgrade):
                                        plr.stats[plr.getSelectedStat(stat_selected)] = stat_upgrade + mod

                                        if stat_upgrade in costs:
                                            points -= costs[stat_upgrade]
                                        break
                    clear_screen()
                    print(f"{'+' + ('=' * (width - 2)) + '+'}")
                    print(f"{'Character Stats: ':^{width}}")
                    print(f"{'+' + ('=' * (width - 2)) + '+'}")
                    print("Stats after assignment:".center(width))
                    for stat, value in plr.stats.items():
                        print(f"{stat}: {value}".center(width))
                    
                    input("Press any key to continue...")
                    plr.updateAC()

                    start_game(plr, None)


def roll_stat():
    rolls = [random.randint(1, 6) for _ in range(4)]
    return sum(sorted(rolls)[1:])  # Drop lowest roll

def roll_stats():
    return [roll_stat() for _ in range(6)]

def point_buy():
    points = 27
    costs = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}
    stats = {stat: 8 for stat in ["STR", "DEX", "CON", "INT", "WIS", "CHA"]}
    # Example: stats["STR"] = 15; points -= costs[15]
    return stats, points, costs


def draw_player(x, y):
    print(f"\033[{y+1};{x+1}H{ANSI_RED}@{ANSI_RESET}", end='', flush=True)

def erase_player(x, y, game_map):
    print(f"\033[{y+1};{x+1}H{game_map.map_data[y][x].symbol}", end='', flush=True)

def erase_enemy(ex, ey, game_map):
    # Print the terrain symbol, not the enemy symbol
    print(f"\033[{ey+1};{ex+1}H{plains.symbol}", end='', flush=True)

def get_enemy_positions(game_map):
    from tile import enemy_skeleton, enemy_bandit, enemy_wolf, enemy_zombie, enemy_bandit_leader, enemy_spider, enemy_slime, enemy_bandit_archer, enemy_witch, enemy_minotaur
    tile_to_type = {
        enemy_skeleton: "Skeleton",
        enemy_bandit: "Bandit",
        enemy_wolf: "Wolf",
        enemy_zombie: "Zombie",
        enemy_bandit_leader: "Bandit Leader",
        enemy_spider: "Spider",
        enemy_slime: "Slime",
        enemy_bandit_archer: "Bandit Archer",
        enemy_witch: "Witch",
        enemy_minotaur: "Minotaur"
    }
    positions = []
    for y, row in enumerate(game_map.map_data):
        for x, tile in enumerate(row):
            for t, name in tile_to_type.items():
                if tile.symbol == t.symbol:
                    positions.append((x, y, name))
    return positions

def draw_enemies(game_map, enemy_states=None, player_x=None, player_y=None):
    # Only show arrows for enemies within a 15x15 square of the player
    arrow_positions = set()
    from tile import enemy_skeleton, enemy_bandit, enemy_wolf, enemy_zombie, enemy_bandit_leader, enemy_spider, enemy_slime, enemy_bandit_archer, enemy_witch, enemy_minotaur, plains
    enemy_tiles = [enemy_skeleton, enemy_bandit, enemy_wolf, enemy_zombie, enemy_bandit_leader, enemy_spider, enemy_slime, enemy_bandit_archer, enemy_witch, enemy_minotaur]
    arrow_map = {'up': '^', 'down': 'v', 'left': '<', 'right': '>'}
    # Track previous arrow positions to clear them
    if not hasattr(draw_enemies, 'prev_arrows'):
        draw_enemies.prev_arrows = set()
    # Clear previous arrows by redrawing terrain
    for ax, ay in draw_enemies.prev_arrows:
        if 0 <= ax < game_map.width and 0 <= ay < game_map.height:
            print(f"\033[{ay+1};{ax+1}H{game_map.map_data[ay][ax].symbol}", end='', flush=True)
    draw_enemies.prev_arrows.clear()
    # Draw arrows only for enemies within 20 tiles in both x and y
    if player_x is not None and player_y is not None and enemy_states:
        for state in enemy_states:
            dist_x = abs(state['x'] - player_x)
            dist_y = abs(state['y'] - player_y)
            if dist_x <= 20 and dist_y <= 20:
                x, y, facing = state['x'], state['y'], state['facing']
                if facing == 'up' and y > 0:
                    ax, ay = x, y-1
                elif facing == 'down' and y < game_map.height-1:
                    ax, ay = x, y+1
                elif facing == 'left' and x > 0:
                    ax, ay = x-1, y
                elif facing == 'right' and x < game_map.width-1:
                    ax, ay = x+1, y
                else:
                    continue
                arrow = arrow_map.get(facing, '?')
                print(f"\033[{ay+1};{ax+1}H{arrow}", end='', flush=True)
                arrow_positions.add((ax, ay))
                draw_enemies.prev_arrows.add((ax, ay))
    # Draw enemies 
    if enemy_states:
        for state in enemy_states:
            x, y = state['x'], state['y']
            for etile in enemy_tiles:
                if game_map.map_data[y][x].symbol == etile.symbol:
                    if (x, y) not in arrow_positions:
                        print(f"\033[{y+1};{x+1}H{etile.symbol}", end='', flush=True)
                    break

def move_enemies_toward_player(game_map, player_x, player_y, enemy_states):
    from npcs import enemy_npcs
    positions = get_enemy_positions(game_map)
    if enemy_states is None:
        enemy_states = []
        for ex, ey, etype in positions:
            enemy_states.append({'x': ex, 'y': ey, 'type': etype, 'facing': random.choice(['up','down','left','right']), 'roam_origin': (ex, ey), 'roam_timer': random.randint(2, 6), 'aggroed': False})
    new_states = []
    for idx, state in enumerate(enemy_states):
        ex, ey, etype = state['x'], state['y'], state['type']
        new_x, new_y = ex, ey
        aggro = enemy_npcs.get(etype, {}).get("aggro_level", 1)
        facing = state['facing']
        aggroed = state.get('aggroed', False)

        # Vision cone: grows with aggro level (see more than one tile ahead)
        cone_tiles = set()
        if not aggroed:
            if facing == 'up':
                for i in range(1, aggro*3):
                    for dx in range(-i, i+1):
                        nx, ny = ex+dx, ey-i
                        if 0 <= nx < game_map.width and 0 <= ny < game_map.height:
                            cone_tiles.add((nx, ny))
            elif facing == 'down':
                for i in range(1, aggro*3):
                    for dx in range(-i, i+1):
                        nx, ny = ex+dx, ey+i
                        if 0 <= nx < game_map.width and 0 <= ny < game_map.height:
                            cone_tiles.add((nx, ny))
            elif facing == 'left':
                for i in range(1, aggro*3):
                    for dy in range(-i, i+1):
                        nx, ny = ex-i, ey+dy
                        if 0 <= nx < game_map.width and 0 <= ny < game_map.height:
                            cone_tiles.add((nx, ny))
            elif facing == 'right':
                for i in range(1, aggro*3):
                    for dy in range(-i, i+1):
                        nx, ny = ex+i, ey+dy
                        if 0 <= nx < game_map.width and 0 <= ny < game_map.height:
                            cone_tiles.add((nx, ny))
            roam_origin = state.get('roam_origin', (ex, ey))
            roam_timer = state.get('roam_timer', random.randint(2, 6))
            # for cx, cy in cone_tiles:
            #     if 0 <= cx < game_map.width and 0 <= cy < game_map.height:
            #         print(f"\033[{cy+1};{cx+1}H*", end='', flush=True)

            sees_player = (player_x, player_y) in cone_tiles
            
            if sees_player:
                aggroed = True
        # Aggroed enemies follow the player every turn
        if aggroed:
            dx = 1 if player_x > ex else -1 if player_x < ex else 0
            dy = 1 if player_y > ey else -1 if player_y < ey else 0
            # Only update facing if player is OUTSIDE the cone
            player_in_cone = (player_x, player_y) in cone_tiles
            # for cx, cy in cone_tiles:
            #     if 0 <= cx < game_map.width and 0 <= cy < game_map.height:
            #         print(f"\033[{cy+1};{cx+1}H*", end='', flush=True)
            if not player_in_cone:
                if abs(player_x - ex) > abs(player_y - ey):
                    facing = 'right' if dx > 0 else 'left' if dx < 0 else facing
                elif abs(player_y - ey) > 0:
                    facing = 'down' if dy > 0 else 'up' if dy < 0 else facing
            # Prefer horizontal/vertical movement
            if abs(player_x - ex) > abs(player_y - ey):
                new_x, new_y = ex + dx, ey
            elif abs(player_y - ey) > 0:
                new_x, new_y = ex, ey + dy
            else:
                new_x, new_y = ex, ey
            if 0 <= new_x < game_map.width and 0 <= new_y < game_map.height:
                if game_map.map_data[new_y][new_x] == plains:
                    erase_enemy(ex, ey, game_map)
                    game_map.map_data[new_y][new_x] = game_map.map_data[ey][ex]
                    game_map.map_data[ey][ex] = plains
                    ex, ey = new_x, new_y
                    moved = True
        state['x'], state['y'], state['aggroed'] = ex, ey, aggroed
        new_states.append(state)
    draw_enemies(game_map, new_states, player_x, player_y)
    draw_player(player_x, player_y)
    return new_states



def start_game(character, loaded_maps):
    map_folder = os.path.join(os.path.dirname(__file__), '..', 'mapSave')
    if os.path.exists(map_folder):
        for fname in os.listdir(map_folder):
            fpath = os.path.join(map_folder, fname)
            if os.path.isfile(fpath):
                os.remove(fpath)
    size = os.get_terminal_size()
    term_width, term_height = size.columns, size.lines - 1
    char_data = getattr(character, 'char_data', None)
    if char_data is None and hasattr(character, 'name'):
        char_data = load_character()
        character.char_data = char_data
    # Determine starting map coordinates
    if loaded_maps and char_data and "Current Coords" in char_data and char_data["Current Coords"] in loaded_maps:
        current_coords = char_data["Current Coords"]
        map_tuple = loaded_maps[current_coords]
        game_map = map_tuple[0]
        player_x = char_data["Player X"] if "Player X" in char_data else game_map.width // 2
        player_y = char_data["Player Y"] if "Player Y" in char_data else game_map.height // 2
        maps = loaded_maps
        # Restore enemy positions if present
        if len(map_tuple) > 3:
            enemy_positions = map_tuple[3]
            # Clear all enemy tiles
            enemy_tile_map = {
                "Skeleton": enemy_skeleton,
                "Bandit": enemy_bandit,
                "Wolf": enemy_wolf,
                "Zombie": enemy_zombie,
                "Bandit Leader": enemy_bandit_leader,
                "Spider": enemy_spider,
                "Slime": enemy_slime,
                "Bandit Archer": enemy_bandit_archer,
                "Witch": enemy_witch,
                "Minotaur": enemy_minotaur
            }
            for ex, ey, etype in enemy_positions:
                if 0 <= ex < game_map.width and 0 <= ey < game_map.height and etype in enemy_tile_map:
                    game_map.map_data[ey][ex] = enemy_tile_map[etype]
    elif loaded_maps and (0, 0) in loaded_maps:
        current_coords = (0, 0)
        map_tuple = loaded_maps[(0, 0)]
        game_map = map_tuple[0]
        player_x, player_y = map_tuple[1], map_tuple[2]
        maps = loaded_maps
        # Restore enemy positions if present
        if len(map_tuple) > 3:
            enemy_positions = map_tuple[3]
            for y in range(game_map.height):
                for x in range(game_map.width):
                    if game_map.map_data[y][x].symbol in [enemy_skeleton.symbol, enemy_bandit.symbol, enemy_wolf.symbol, enemy_zombie.symbol, enemy_bandit_leader.symbol, enemy_spider.symbol, enemy_slime.symbol, enemy_bandit_archer.symbol, enemy_witch.symbol, enemy_minotaur.symbol]:
                        game_map.map_data[y][x] = plains
            enemy_tile_map = {
                "Skeleton": enemy_skeleton,
                "Bandit": enemy_bandit,
                "Wolf": enemy_wolf,
                "Zombie": enemy_zombie,
                "Bandit Leader": enemy_bandit_leader,
                "Spider": enemy_spider,
                "Slime": enemy_slime,
                "Bandit Archer": enemy_bandit_archer,
                "Witch": enemy_witch,
                "Minotaur": enemy_minotaur
            }
            for ex, ey, etype in enemy_positions:
                if 0 <= ex < game_map.width and 0 <= ey < game_map.height and etype in enemy_tile_map:
                    game_map.map_data[ey][ex] = enemy_tile_map[etype]
    else:
        game_map = Map(term_width, term_height)

        if character is not None:
            player_x = 0 
            player_y = 0
        else:
            player_x, player_y = term_width // 2, term_height // 2
        maps = {}
        current_coords = (0, 0)
        maps[current_coords] = (game_map, player_x, player_y)

    save_game(character, current_coords, maps, player_x, player_y, game_map)
    clear_screen()
    game_map.display_map()
    draw_player(player_x, player_y)
    draw_enemies(game_map)

    while True:
        key = msvcrt.getch()
        dx, dy = 0, 0
        if key == b'w':
            dy = -1
        elif key == b's':
            dy = 1
        elif key == b'a':
            dx = -1
        elif key == b'd':
            dx = 1
        elif key == b'q':
            # Quit the game
            clear_screen()
            print("Thanks for playing!")
            save_game(character, current_coords, maps, player_x, player_y, game_map)
            quit()
        elif key == b'i':
            open_inventory(character)
            save_game(character, current_coords, maps, player_x, player_y, game_map)
            for y in range(game_map.height):
                print(''.join([tile.symbol for tile in game_map.map_data[y]]))
            draw_player(player_x, player_y)
            draw_enemies(game_map)
        elif key.lower() == b'p':
            pass  # Pause functionality can be added later
        elif key in {b'\r', b'\n'}:
            current_tile = game_map.map_data[player_y][player_x]
            if current_tile.symbol.strip() in {cave.symbol.strip(), dungeon.symbol.strip(), ruins.symbol.strip()}:
                clear_screen()
                save_game(character, current_coords, maps, player_x, player_y, game_map)
                if current_tile.symbol.strip() == cave.symbol.strip():
                    area_type = 'cave'
                elif current_tile.symbol.strip() == dungeon.symbol.strip():
                    area_type = 'dungeon'
                else:
                    area_type = 'ruins'
                if area_type == 'cave':
                    enter_cave(maps, current_coords, player_x, player_y, character)


        new_x = player_x + dx
        new_y = player_y + dy

        # Check for edge and switch map
        at_left_edge = new_x < 0
        at_right_edge = new_x >= game_map.width
        at_top_edge = new_y < 0
        at_bottom_edge = new_y >= game_map.height

        if at_left_edge:
            next_coords = (current_coords[0] - 1, current_coords[1])
            maps[current_coords] = (game_map, player_x, player_y, get_enemy_positions(game_map))
            if next_coords in maps:
                map_tuple = maps[next_coords]
                game_map = map_tuple[0]
                player_x = map_tuple[1]
                player_y = map_tuple[2]
                # Restore enemy positions if present
                if len(map_tuple) > 3:
                    enemy_positions = map_tuple[3]
                    for y in range(game_map.height):
                        for x in range(game_map.width):
                            if game_map.map_data[y][x].symbol in [enemy_skeleton.symbol, enemy_bandit.symbol, enemy_wolf.symbol, enemy_zombie.symbol, enemy_bandit_leader.symbol, enemy_spider.symbol, enemy_slime.symbol, enemy_bandit_archer.symbol, enemy_witch.symbol, enemy_minotaur.symbol]:
                                game_map.map_data[y][x] = plains
                    enemy_tile_map = {
                        "Skeleton": enemy_skeleton,
                        "Bandit": enemy_bandit,
                        "Wolf": enemy_wolf,
                        "Zombie": enemy_zombie,
                        "Bandit Leader": enemy_bandit_leader,
                        "Spider": enemy_spider,
                        "Slime": enemy_slime,
                        "Bandit Archer": enemy_bandit_archer,
                        "Witch": enemy_witch,
                        "Minotaur": enemy_minotaur
                    }
                    for ex, ey, etype in enemy_positions:
                        if 0 <= ex < game_map.width and 0 <= ey < game_map.height and etype in enemy_tile_map:
                            game_map.map_data[ey][ex] = enemy_tile_map[etype]
            else:
                game_map = Map(game_map.width, game_map.height)
                player_x = game_map.width - 1
            current_coords = next_coords
            clear_screen()
            for y in range(game_map.height):
                print(''.join([tile.symbol for tile in game_map.map_data[y]]))
            draw_player(player_x, player_y)
            draw_enemies(game_map)
            continue
        elif at_right_edge:
            next_coords = (current_coords[0] + 1, current_coords[1])
            maps[current_coords] = (game_map, player_x, player_y, get_enemy_positions(game_map))
            if next_coords in maps:
                map_tuple = maps[next_coords]
                game_map = map_tuple[0]
                player_x = map_tuple[1]
                player_y = map_tuple[2]
                if len(map_tuple) > 3:
                    enemy_positions = map_tuple[3]
                    for y in range(game_map.height):
                        for x in range(game_map.width):
                            if game_map.map_data[y][x].symbol in [enemy_skeleton.symbol, enemy_bandit.symbol, enemy_wolf.symbol, enemy_zombie.symbol, enemy_bandit_leader.symbol, enemy_spider.symbol, enemy_slime.symbol, enemy_bandit_archer.symbol, enemy_witch.symbol, enemy_minotaur.symbol]:
                                game_map.map_data[y][x] = plains
                    enemy_tile_map = {
                        "Skeleton": enemy_skeleton,
                        "Bandit": enemy_bandit,
                        "Wolf": enemy_wolf,
                        "Zombie": enemy_zombie,
                        "Bandit Leader": enemy_bandit_leader,
                        "Spider": enemy_spider,
                        "Slime": enemy_slime,
                        "Bandit Archer": enemy_bandit_archer,
                        "Witch": enemy_witch,
                        "Minotaur": enemy_minotaur
                    }
                    for ex, ey, etype in enemy_positions:
                        if 0 <= ex < game_map.width and 0 <= ey < game_map.height and etype in enemy_tile_map:
                            game_map.map_data[ey][ex] = enemy_tile_map[etype]
            else:
                game_map = Map(game_map.width, game_map.height)
                player_x = 0
            current_coords = next_coords
            clear_screen()
            for y in range(game_map.height):
                print(''.join([tile.symbol for tile in game_map.map_data[y]]))
            draw_player(player_x, player_y)
            draw_enemies(game_map)
            continue
        elif at_top_edge:
            next_coords = (current_coords[0], current_coords[1] - 1)
            maps[current_coords] = (game_map, player_x, player_y, get_enemy_positions(game_map))
            if next_coords in maps:
                map_tuple = maps[next_coords]
                game_map = map_tuple[0]
                player_y = game_map.height - 1
                player_x = map_tuple[1]
                if len(map_tuple) > 3:
                    enemy_positions = map_tuple[3]
                    for y in range(game_map.height):
                        for x in range(game_map.width):
                            if game_map.map_data[y][x].symbol in [enemy_skeleton.symbol, enemy_bandit.symbol, enemy_wolf.symbol, enemy_zombie.symbol, enemy_bandit_leader.symbol, enemy_spider.symbol, enemy_slime.symbol, enemy_bandit_archer.symbol, enemy_witch.symbol, enemy_minotaur.symbol]:
                                game_map.map_data[y][x] = plains
                    enemy_tile_map = {
                        "Skeleton": enemy_skeleton,
                        "Bandit": enemy_bandit,
                        "Wolf": enemy_wolf,
                        "Zombie": enemy_zombie,
                        "Bandit Leader": enemy_bandit_leader,
                        "Spider": enemy_spider,
                        "Slime": enemy_slime,
                        "Bandit Archer": enemy_bandit_archer,
                        "Witch": enemy_witch,
                        "Minotaur": enemy_minotaur
                    }
                    for ex, ey, etype in enemy_positions:
                        if 0 <= ex < game_map.width and 0 <= ey < game_map.height and etype in enemy_tile_map:
                            game_map.map_data[ey][ex] = enemy_tile_map[etype]
            else:
                game_map = Map(game_map.width, game_map.height)
                player_y = game_map.height - 1
            current_coords = next_coords
            clear_screen()
            for y in range(game_map.height):
                print(''.join([tile.symbol for tile in game_map.map_data[y]]))
            draw_player(player_x, player_y)
            draw_enemies(game_map)
            continue
        elif at_bottom_edge:
            next_coords = (current_coords[0], current_coords[1] + 1)
            maps[current_coords] = (game_map, player_x, player_y, get_enemy_positions(game_map))
            if next_coords in maps:
                map_tuple = maps[next_coords]
                game_map = map_tuple[0]
                player_y = 0
                player_x = map_tuple[1]
                if len(map_tuple) > 3:
                    enemy_positions = map_tuple[3]
                    for y in range(game_map.height):
                        for x in range(game_map.width):
                            if game_map.map_data[y][x].symbol in [enemy_skeleton.symbol, enemy_bandit.symbol, enemy_wolf.symbol, enemy_zombie.symbol, enemy_bandit_leader.symbol, enemy_spider.symbol, enemy_slime.symbol, enemy_bandit_archer.symbol, enemy_witch.symbol, enemy_minotaur.symbol]:
                                game_map.map_data[y][x] = plains
                    enemy_tile_map = {
                        "Skeleton": enemy_skeleton,
                        "Bandit": enemy_bandit,
                        "Wolf": enemy_wolf,
                        "Zombie": enemy_zombie,
                        "Bandit Leader": enemy_bandit_leader,
                        "Spider": enemy_spider,
                        "Slime": enemy_slime,
                        "Bandit Archer": enemy_bandit_archer,
                        "Witch": enemy_witch,
                        "Minotaur": enemy_minotaur
                    }
                    for ex, ey, etype in enemy_positions:
                        if 0 <= ex < game_map.width and 0 <= ey < game_map.height and etype in enemy_tile_map:
                            game_map.map_data[ey][ex] = enemy_tile_map[etype]
            else:
                game_map = Map(game_map.width, game_map.height)
                player_y = 0
            current_coords = next_coords
            clear_screen()
            for y in range(game_map.height):
                print(''.join([tile.symbol for tile in game_map.map_data[y]]))
            draw_player(player_x, player_y)
            draw_enemies(game_map)
            continue
    
        if 0 <= new_x < game_map.width and 0 <= new_y < game_map.height:
            # Prevent walking on mountains and valleys
            next_symbol = game_map.map_data[new_y][new_x].symbol.strip()
            if next_symbol not in {mountain.symbol, valley.symbol}:
                erase_player(player_x, player_y, game_map)
                player_x, player_y = new_x, new_y
                draw_player(player_x, player_y)
                move_enemies_toward_player(game_map, player_x, player_y, enemy_states=None)
                

def open_inventory(character):
    clear_screen()
    in_inventory = True
    selected_col, selected_row = 0, 0  

    inventory = getattr(character, 'inventory', ['Empty'])
    if not isinstance(inventory, list):
        inventory = [str(inventory)]

    while in_inventory:
    
        clear_screen()
        print(f"{'+' + ('─' * (width - 2)) + '+'}")
        print(f"{character.name}'s Info:".center(width))
        print(f"{'+' + ('─' * (width - 2)) + '+'}")
        stats_line = f" Class: {character.char_class} | Race: {character.char_race} | HP: {getattr(character, 'hit_points', 0)} | MP: {getattr(character, 'mana_points', 0)} | AC: {getattr(character, 'armor_class', 0)} | Level: {getattr(character, 'level', 1)}"
        print(f"{stats_line:^{width}}")
        print(f"{('─' * (width - 90)):^{width}}")
        currency_items = [item for item in inventory if hasattr(item, 'type') and item.type == 'currency']
        if currency_items:
            currency_line = " | ".join([
                f"{citem.name}: {citem.current_stack}" if hasattr(citem, 'name') and hasattr(citem, 'current_stack') else str(citem)
                for citem in currency_items
            ])
            print(f"{'Currency:':^{width}}\n{currency_line:^{width}}")
        print()

        # Separate currency items from inventory
        non_currency_items = [item for item in inventory if not (hasattr(item, 'type') and item.type == 'currency')]
        inventory_display = []
        for item in non_currency_items:
            if hasattr(item, 'type') and item.type != 'equipment':
                name = item.name if hasattr(item, 'name') else str(item)
                inventory_display.append(name)
        # Equipment column: only show equipment items
        equipment_display = []
        shown_names = set()
        # Only show equipment column items
        for eq in getattr(character, 'equipment', []):
            name = eq.getName() 
            part = eq.getEquipmentSlot() 
            # If equipped, show (e, part); else, just name
            part = str(part)
            temp = character.equipped_slots.get(part, None)
            if temp == 'None' or temp == None:
                display = name
            elif temp.name == name:
                display = f"{name} (e, {part})"
            else:
                display = name

            if display not in shown_names:
                equipment_display.append(display)
                shown_names.add(display)
        if not equipment_display:
            equipment_display = ['None']
        statuses = getattr(character, 'statuses', ['Healthy'])
        if not isinstance(statuses, list):
            statuses = [str(statuses)]

        skills_attr = getattr(character, 'skills', ['None'])
        skills = []
        if isinstance(skills_attr, dict):
            for skill_name, skill_info in skills_attr.items():
                ability = skill_info.get('ability', None)
                prof = skill_info.get('proficient', False)
                # Get stat modifier
                stat_val = getattr(character, 'stats', {}).get(ability, 0) if ability else 0
                if prof:
                    if character.level >= 16:
                        proficiency_bonus = 6
                    elif character.level >= 13:
                        proficiency_bonus = 5
                    elif character.level >= 9:
                        proficiency_bonus = 4
                    elif character.level >= 5:
                        proficiency_bonus = 3
                    else:
                        proficiency_bonus = 2
                    
                    modifier = (stat_val - 10) // 2 if isinstance(stat_val, int) else 0
                    modifier += proficiency_bonus
                else:
                    modifier = (stat_val - 10) // 2 if isinstance(stat_val, int) else 0
                    
                mod_str = f"+{modifier}" if modifier >= 0 else f"{modifier}"
                prof_str = " (prof)" if prof else ""
                skills.append(f"{skill_name} {mod_str}{prof_str}")
        elif isinstance(skills_attr, list):
            skills = skills_attr
        else:
            skills = [str(skills_attr)]
        max_rows = max(len(inventory_display), len(skills), len(equipment_display))
        col1 = inventory_display + [''] * (max_rows - len(inventory_display))
        col2 = skills + [''] * (max_rows - len(skills))
        col3 = equipment_display + [''] * (max_rows - len(equipment_display))
        col_width = (width // 3) - 1

        columns = [col1, col2, col3]

        col1_width = col_width
        col2_width = col_width
        col3_width = col_width-1
        if columns[selected_col][selected_row] == '':
            selected_row = 0
        print("┌{:─<{w1}}┬{:─<{w2}}┬{:─<{w3}}┐".format('', '', '', w1=col1_width, w2=col2_width, w3=col3_width))
        print("│{:^{w1}}│{:^{w2}}│{:^{w3}}│".format('Inventory', 'Skills', 'Equipment', w1=col1_width, w2=col2_width, w3=col3_width))
        print("├{:─<{w1}}┼{:─<{w2}}┼{:─<{w3}}┤".format('', '', '', w1=col1_width, w2=col2_width, w3=col3_width))
        for i in range(max_rows):
            row = []
            for col, w in zip(range(3), [col1_width, col2_width, col3_width]):
                item = [col1, col2, col3][col][i]
                prefix = "→ " if (selected_col == col and selected_row == i) else "   "
                cell = (prefix + item)[:w].ljust(w)
                row.append(cell)
            print("│" + "│".join(row) + "│")
        print("└{:─<{w1}}┴{:─<{w2}}┴{:─<{w3}}┘".format('', '', '', w1=col1_width, w2=col2_width, w3=col3_width))

        status_line = f"Statuses: {', '.join(statuses)}"
        print(f"┌{'─'*(width-2)}┐")
        print(f"{status_line:^{width}}")
        print(f"└{'─'*(width-2)}┘")
        print(f"{'Press I to see stats':^{width}}")
        key = msvcrt.getch()
        if key == b'w' and selected_row > 0:
            selected_row -= 1
        elif key == b's' and selected_row < max_rows - 1:
            if columns[selected_col][selected_row+1] != '':
                selected_row += 1
        elif key == b'a' and selected_col > 0:
            selected_col -= 1
            if columns[selected_col][selected_row] == '' and columns[selected_col][selected_row-1] == '':
                selected_row = 0
        elif key == b'd' and selected_col < 2:
            selected_col += 1
            if columns[selected_col][selected_row] == '' and columns[selected_col][selected_row-1] == '':
                selected_row = 0
        elif key == b'i':
            clear_screen()
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            print(f"{'Character Stats':^{width}}")
            print(f"{'+' + ('=' * (width - 2)) + '+'}")
            print(f"{'Stat|Value|Mod':^{width}}")
            for stat in character.stats:
                stat_val = character.stats[stat]
                modifier = (stat_val - 10) // 2 if isinstance(stat_val, int) else 0
                line = f"{stat[:3].upper()}: {character.stats[stat]} +({modifier})"
                print(f"{line:^{width}}")

            msvcrt.getch()  
        elif key == b'\x08':
            in_inventory = False
            clear_screen()
            break
        elif key in {b'\r', b'\n'}:
            # Enter pressed: determine which column and item
            if selected_col == 0:
                # Inventory: Use or Equip item
                item_name = col1[selected_row]
                for obj in character.inventory:
                    if hasattr(obj, 'name') and obj.name == item_name:
                        actual_item = obj
                        break
                if actual_item:
                    clear_screen()
                    box_width = 40
                    box_x = (width - box_width) // 2
                    box_y = 10
                    print("\n" * box_y)
                    print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                    if actual_item.type == "weapon" or actual_item.type == "tool":
                        print(" " * box_x + "│{:^{w}}│".format("Equip Weapon/Tool", w=box_width-2))
                        print(" " * box_x + "├" + "─" * (box_width - 2) + "┤")
                        print(" " * box_x + "│{:^{w}}│".format(f"Equip '{actual_item.name}'? (Y/N)", w=box_width-2))
                        print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                        while True:
                            confirm = msvcrt.getch().lower()
                            if confirm == b'y':
                                # Equip weapon: move from inventory to equipment
                                if actual_item in character.inventory:
                                    character.add_equipment(actual_item)
                                print()
                                print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                                print(" " * box_x + "|{:^{w}}|".format(f"'{actual_item.name}' equipped!", w=box_width-2))
                                print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                                msvcrt.getch()
                                break
                            elif confirm == b'n':
                                break
                        clear_screen()
                    else:
                        print(" " * box_x + "│{:^{w}}│".format("Use Item", w=box_width-2))
                        print(" " * box_x + "├" + "─" * (box_width - 2) + "┤")
                        print(" " * box_x + "│{:^{w}}│".format(f"Use '{actual_item.name}'? (Y/N)", w=box_width-2))
                        print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                        while True:
                            confirm = msvcrt.getch().lower()
                            if confirm == b'y':
                                # Use item logic here
                                print()
                                print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                                print(" " * box_x + "│{:^{w}}│".format(f"'{actual_item.name}' used!", w=box_width-2))
                                print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                                msvcrt.getch()
                                break
                            elif confirm == b'n':
                                break
                        clear_screen()
            elif selected_col == 1:
                skill_name = col2[selected_row]


            elif selected_col == 2:
                # Equipment: Unequip
                eq_item_name = col3[selected_row]
                if ' (e' in eq_item_name:
                    eq_item_name = eq_item_name.split(' (e')[0]
                eq_item = None
                for obj in character.equipment:
                    if hasattr(obj, 'name') and obj.name == eq_item_name:
                        eq_item = obj
                        break
                if eq_item:
                    clear_screen()
                    box_width = 40
                    box_x = (width - box_width) // 2
                    box_y = 10
                    print("\n" * box_y)
                    if character.equipped_slots.get(eq_item.equipment_slot) == 'None' or character.equipped_slots.get(eq_item.equipment_slot) is None or character.equipped_slots.get(eq_item.equipment_slot).getName() != eq_item.getName():
                        print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                        print(" " * box_x + "│{:^{w}}│".format("Equip Equipment", w=box_width-2))
                        print(" " * box_x + "├" + "─" * (box_width - 2) + "┤")
                        print(" " * box_x + "│{:^{w}}│".format(f"Equip '{eq_item.name}'? (Y/N)", w=box_width-2))
                        print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                        while True:
                            confirm = msvcrt.getch().lower()
                            if confirm == b'y':
                                character.update_equipment(eq_item)
                                print()
                                print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                                print(" " * box_x + "│{:^{w}}│".format(f"'{eq_item.getName()}' equipped!", w=box_width-2))
                                print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                                msvcrt.getch()
                                break
                            elif confirm == b'n':
                                break
                    elif character.equipped_slots.get(eq_item.equipment_slot).getName() == eq_item.getName():
                        print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                        print(" " * box_x + "│{:^{w}}│".format("Unequip Equipment", w=box_width-2))
                        print(" " * box_x + "├" + "─" * (box_width - 2) + "┤")
                        print(" " * box_x + "│{:^{w}}│".format(f"Unequip '{eq_item.getName()}'? (Y/N)", w=box_width-2))
                        print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                        while True:
                            confirm = msvcrt.getch().lower()
                            if confirm == b'y':
                                character.unequip_item(eq_item)
                                print()
                                print(" " * box_x + "┌" + "─" * (box_width - 2) + "┐")
                                print(" " * box_x + "│{:^{w}}│".format(f"'{eq_item.getName()}' unequipped!", w=box_width-2))
                                print(" " * box_x + "└" + "─" * (box_width - 2) + "┘")
                                msvcrt.getch()
                                break
                            elif confirm == b'n':
                                break


            clear_screen()
            # After unequipping, ensure selected_row is clamped to valid range
            selected_row = min(selected_row, max(len(col1), len(col2), len(col3)) - 1)
            continue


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

def enter_cave(maps, current_coords, player_x, player_y, character):
    # Store cave entrance coordinates
    cave_entrance_x, cave_entrance_y = player_x, player_y
    cave_map = generate_cave_map(random.randint(15, 50), random.randint(15, 50))
    game_map = cave_map
    player_x, player_y = 1, 1  # Start near top left
    in_cave = True
    while in_cave:
        key = msvcrt.getch()
        dx, dy = 0, 0
        if key == b'w':
            dy = -1
        elif key == b's':
            dy = 1
        elif key == b'a':
            dx = -1
        elif key == b'd':
            dx = 1
        elif key == b'q':
            in_cave = False
            break
        elif key == b'i':
            open_inventory(character)
        new_x = player_x + dx
        new_y = player_y + dy
        
        if 0 <= new_x < game_map.width and 0 <= new_y < game_map.height:
            next_symbol = game_map.map_data[new_y][new_x].symbol.strip()
            if next_symbol == exit_tile.symbol.strip():
                in_cave = False
                break
            elif next_symbol not in {mountain.symbol, valley.symbol, 'x', '.', }:
                player_x, player_y = new_x, new_y
                draw_cave(game_map, player_x, player_y, character)

    # After exit, place player next to cave entrance
    enPos = get_enemy_positions(maps[current_coords][0])
    overworld_map, _, _, enPos = maps[current_coords]
    # Try to move player right of cave entrance
    exit_x, exit_y = cave_entrance_x + 1, cave_entrance_y
    if (0 <= exit_x < overworld_map.width and overworld_map.map_data[exit_y][exit_x].symbol.strip() != cave.symbol.strip()):
        maps[current_coords] = (overworld_map, exit_x, exit_y)
    else:
        # Try left
        exit_x = cave_entrance_x - 1
        if (0 <= exit_x < overworld_map.width and overworld_map.map_data[exit_y][exit_x].symbol.strip() != cave.symbol.strip()):
            maps[current_coords] = (overworld_map, exit_x, exit_y)
        else:
            # Try below
            exit_x, exit_y = cave_entrance_x, cave_entrance_y + 1
            if (0 <= exit_y < overworld_map.height and overworld_map.map_data[exit_y][exit_x].symbol.strip() != cave.symbol.strip()):
                maps[current_coords] = (overworld_map, exit_x, exit_y)
            else:
                # Try above
                exit_y = cave_entrance_y - 1
                if (0 <= exit_y < overworld_map.height and overworld_map.map_data[exit_y][exit_x].symbol.strip() != cave.symbol.strip()):
                    maps[current_coords] = (overworld_map, exit_x, exit_y)

    clear_screen()
    for y in range(overworld_map.height):
        print(''.join([tile.symbol for tile in overworld_map.map_data[y]]))
    # Get new player position
    _, player_x, player_y = maps[current_coords]
    game_map = overworld_map
    
def main_menu():
    clear_screen()
    logo = [
        r"  ____   _   _   ____  ",
        r" |  _ \ | \ | | |  _ \ ",
        r" | | | ||  \| | | | | |",
        r" | |_| || |\  | | |_| |",
        r" |____/ |_| \_| |____/ "
        r""
    ]

    logo = r'''
                    ______________                  
            ,===:'.,            `-._                
                `:.`---.__         `-._             
                `:.     `--.         `.             
                    \.        `.         `.         
            (,,(,    \.         `.   ____,-`.,                          ____   _   _   ____ 
        (,'     `/   \.   ,--.___`.'                                   |  _ \ | \ | | |  _ \
    ,  ,'  ,--.  `,   \.;'         `                                   | | | ||  \| | | | | |
    ` {D, {    \  :    \;                                              | |_| || |\  | | |_| |
        V,,'   /  /    //                                              |____/ |_| \_| |____/ 
        j;    /  ,' ,-//.   ,---.      ,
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
        print(logo)
        for line in mountain:
            print((line * ((width // len(line)) + 1))[:width])
        key = msvcrt.getch()
        if key == b'w' and selected > 0:
            selected -= 1
        elif key == b's' and selected < len(menu_options) - 1:
            selected += 1
        elif key in {b'\r', b'\n'}:
            if selected == 0:
                print("Starting Game...")
                create_new_game()
            elif selected == 1:
                print("Loading Game...")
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
                    loaded_player.inventory = char_data.get('Inventory', [])
                    loaded_player.equipment = char_data.get('Equipment', [])
                    loaded_player.equipped_slots = char_data.get('Equipped Slots', {})
                    loaded_player.player_x = int(char_data.get('Player X', 0))
                    loaded_player.player_y = int(char_data.get('Player Y', 0))
                    loaded_player.current_coords = char_data.get('Current Coords', (0, 0))
                    try:
                        loaded_maps = load_maps()
                        print("Maps loaded successfully.")
                        input("> ")
                    except Exception:
                        loaded_maps = None
                        print("No maps found, starting with a new map.")
                        input("> ")

                    start_game(loaded_player, loaded_maps)
                else:
                    print("No save file found. Press any key to return to menu.")
                    msvcrt.getch()
            elif selected == 2:
                print("Opening Settings...")
                msvcrt.getch()
            elif selected == 3:
                print("Quitting...")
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

