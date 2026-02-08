import msvcrt
from random import randint,  random
import os
import textwrap
from tile import quest_frame_one, animate_meet_in_middle, animate_text_meet_middle

from items import Items
import time

classes = {
    "Barbarian": {
        "description": "A fierce warrior of primitive background who can enter a battle rage.",
        "hit_points": 12,
        "mana_points": 0,
        "skills": ["Athletics", "Survival"]
    },
    "Bard": {
        "description": "An inspiring magician whose power echoes the music of creation.",
        "hit_points": 8,
        "mana_points": 6,
        "skills": ["Performance", "Persuasion"]
    },
    "Cleric": {
        "description": "A priestly champion who wields divine magic in service of a higher power.",
        "hit_points": 8,
        "mana_points": 6,
        "skills": ["Religion", "Medicine"]
    },
    "Druid": {
        "description": "A priest of the Old Faith, wielding the powers of nature and adopting animal forms.",
        "hit_points": 8,
        "mana_points": 6,
        "skills": ["Nature", "Animal Handling"]
    },
    "Fighter": {
        "description": "A master of martial combat, skilled with a variety of weapons and armor.",
        "hit_points": 10,
        "mana_points": 2,
        "skills": ["Athletics", "Intimidation"]
    },
    "Monk": {
        "description": "A master of martial arts, harnessing the power of the body in pursuit of physical and spiritual perfection.",
        "hit_points": 8,
        "mana_points": 2,
        "skills": ["Acrobatics", "Insight"]
    },
    "Paladin": {
        "description": "A holy warrior bound to a sacred oath.",
        "hit_points": 10,
        "mana_points": 4,
        "skills": ["Religion", "Persuasion"]
    },
    "Ranger": {
        "description": "A warrior who uses martial prowess and nature magic to combat threats on the edges of civilization.",
        "hit_points": 10,
        "mana_points": 2,
        "skills": ["Nature", "Survival"]
    },
    "Rogue": {
        "description": "A scoundrel who uses stealth and trickery to overcome obstacles and enemies.",
        "hit_points": 8,
        "mana_points": 4,
        "skills": ["Stealth", "Acrobatics"]
    },
    "Sorcerer": {
        "description": "A spellcaster who draws on inherent magic from a gift or bloodline.",
        "hit_points": 6,
        "mana_points": 8,
        "skills": ["Arcana", "Deception"]
    },
    "Warlock": {
        "description": "A wielder of magic that is derived from a bargain with an extraplanar entity.",
        "hit_points": 8,
        "mana_points": 8,
        "skills": ["Arcana", "Intimidation"]
    },
    "Wizard": {
        "description": "A scholarly magic-user capable of manipulating the structures of reality.",
        "hit_points": 6,
        "mana_points": 10,
        "skills": ["Arcana", "History"]
    },
    "Artificer": {
        "description": "A master of invention, using ingenuity and magic to unlock extraordinary capabilities.",
        "hit_points": 8,
        "mana_points": 6,
        "skills": ["Arcana", "Investigation"]
    }
}

languages = ["Common", "Elvish", "Dwarvish", "Halfling", "Draconic", "Gnomish", "Infernal", "Celestial", "Primordial", "Giant", "Auran", "Aquan"]

races = {
    "Human": {
        "description": "Versatile and ambitious, humans excel at adapting to any situation.",
        "bonus": {"all": 1},
        "languages": ["Common", "one extra"],
        "darkvision": False
    },
    "Elf": {
        "description": "Graceful and magical, elves are known for their long lifespans and keen senses.",
        "bonus": {"dexterity": 2},
        "languages": ["Common", "Elvish"],
        "darkvision": True
    },
    "Dwarf": {
        "description": "Stout and hardy, dwarves are skilled miners and warriors.",
        "bonus": {"constitution": 2},
        "languages": ["Common", "Dwarvish"],
        "darkvision": True
    },
    "Halfling": {
        "description": "Small and nimble, halflings are lucky and quick-witted.",
        "bonus": {"dexterity": 2},
        "languages": ["Common", "Halfling"],
        "darkvision": False
    },
    "Dragonborn": {
        "description": "Proud and strong, dragonborn possess draconic ancestry and breath weapons.",
        "bonus": {"strength": 2, "charisma": 1},
        "languages": ["Common", "Draconic"],
        "darkvision": False
    },
    "Gnome": {
        "description": "Inventive and curious, gnomes are known for their intellect and trickery.",
        "bonus": {"intelligence": 2},
        "languages": ["Common", "Gnomish"],
        "darkvision": True
    },
    "Half-Elf": {
        "description": "Blending human versatility and elven grace, half-elves are charismatic and adaptable.",
        "bonus": {"charisma": 2, "choice": 1},
        "languages": ["Common", "Elvish", "one extra"],
        "darkvision": False
    },
    "Half-Orc": {
        "description": "Strong and intimidating, half-orcs excel in battle and endurance.",
        "bonus": {"strength": 2, "constitution": 1},
        "languages": ["Common", "Orc"],
        "darkvision": True
    },
    "Tiefling": {
        "description": "Marked by infernal heritage, tieflings are charismatic and mysterious.",
        "bonus": {"charisma": 2, "intelligence": 1},
        "languages": ["Common", "Infernal"],
        "darkvision": False
    },
    "Aasimar": {
        "description": "Touched by celestial power, aasimar are noble and radiant beings.",
        "bonus": {"charisma": 2, "choice": 1},
        "languages": ["Common", "Celestial"],
        "darkvision": True
    },
    "Genasi": {
        "description": "Elemental beings with powers tied to air, earth, fire, or water.",
        "bonus": {"constitution": 2, "choice": 1},
        "languages": ["Common", "Primordial"],
        "darkvision": False
    },
    "Goliath": {
        "description": "Towering and powerful, goliaths thrive in mountainous regions.",
        "bonus": {"strength": 2, "constitution": 1},
        "languages": ["Common", "Giant"],
        "darkvision": False
    },
    "Tabaxi": {
        "description": "Cat-like wanderers, tabaxi are curious and agile explorers.",
        "bonus": {"dexterity": 2, "charisma": 1},
        "languages": ["Common", "one extra"],
        "darkvision": False
    },
    "Firbolg": {
        "description": "Gentle giants with a strong connection to nature and fey magic.",
        "bonus": {"wisdom": 2, "strength": 1},
        "languages": ["Common", "Elvish"],
        "darkvision": True
    },
    "Kenku": {
        "description": "Crow-like mimics, kenku are clever and resourceful but lack their own voices.",
        "bonus": {"dexterity": 2, "wisdom": 1},
        "languages": ["Common", "Auran"],
        "darkvision": False
    },
    "Triton": {
        "description": "Aquatic guardians, tritons are noble and protective of the seas.",
        "bonus": {"strength": 1, "constitution": 1, "charisma": 1},
        "languages": ["Common", "Primordial", "Aquan"],
        "darkvision": False
    },
    "Orc": {
        "description": "Savage and strong, orcs are fierce warriors with a brutal reputation.",
        "bonus": {"strength": 2, "constitution": 1},
        "languages": ["Common", "Orc"],
        "darkvision": True
    },
    "Yuan-ti": {
        "description": "Serpentine and cunning, yuan-ti are mysterious and magically gifted.",
        "bonus": {"charisma": 2, "intelligence": 1},
        "languages": ["Common", "Abyssal"],
        "darkvision": False
    }
}

name_box = r'''
 | / |                                     | \ |
'''

frame_one = r'''
 __^__                                      __^__
( ___ )------------------------------------( ___ )
 | / |                                      | \ |
 | / |                                      | \ |
 |___|                                      |___|
(_____)------------------------------------(_____)
'''

lines = frame_one.splitlines()

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def input_centered(prompt="", start_row=10, start_col=10):
    chars = []

    box_height = len(lines)
    box_width = max(len(l) for l in lines)

    middle_row = start_row + box_height // 2
    middle_col = start_col + box_width // 2

    last_len = 0

    while True:
        text = prompt + "".join(chars)

        # Start so text is centered
        col = middle_col - len(text)//2
        padded = text + " " * max(0, last_len - len(text))

        clear_width = box_width - 14
        print(f"\033[{middle_row - 1};{start_col+7}H{' ' * clear_width}", end="")
        print(f"\033[{middle_row - 1};{col}H{text}", end="", flush=True)

        last_len = len(text)
        ch = msvcrt.getch()

        if ch in {b'\r', b'\n'}:
            break
        elif ch == b'\x08':
            if chars:
                chars.pop()
        else:
            try:
                if chars and len(chars) >= clear_width - len(prompt):
                    continue
                chars.append(ch.decode())
            except:
                pass

    return "".join(chars)


def roll_stat():
    rolls = [randint(1, 6) for _ in range(4)]
    return sum(sorted(rolls)[1:])  # Drop lowest roll

def roll_stats():
    return [roll_stat() for _ in range(6)]

def point_buy():
    points = 27
    costs = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}
    stats = {stat: 8 for stat in ["STR", "DEX", "CON", "INT", "WIS", "CHA"]}
    # Example: stats["STR"] = 15; points -= costs[15]
    return stats, points, costs


class npc:
    def __init__(self, name, npc_type, level, health, stats: dict):
        self.name = name
        self.npc_type = npc_type
        self.level = level
        self.health = health

        self.armor_class = 10
        self.initiative = 0

        self.status_conditions = []

        self.active_effects = []

        self.inventory = []

        self.equipment = []

        self.equipped_slots = {
            "head": None,
            "torso": None,
            "back": None,
            "waist": None,
            "legs": None,
            "feet": None,
            "offhand": None,
            "main hand": None
        }

        
        self.locX = 0
        self.locY = 0

        self.head = self.equipped_slots['head']
        self.torso = self.equipped_slots['torso']
        self.back = self.equipped_slots['back']
        self.waist = self.equipped_slots['waist']
        self.legs = self.equipped_slots['legs']
        self.feet = self.equipped_slots['feet']
        self.offhand = self.equipped_slots['offhand']
        self.main_hand = self.equipped_slots['main hand']

        self.stats = stats



class player:
    def __init__(self, name, char_class, char_race, level):
        from items import Items
        self.name = name
        self.char_class = char_class
        self.char_race = char_race
        self.level = level

        self.stats = {
            "strength": 0,
            "dexterity": 0,
            "constitution": 0,
            "intelligence": 0,
            "wisdom": 0,
            "charisma": 0
        }

        self.skills = {
            "Athletics": {"ability": "strength", "description": "Climbing, jumping, and swimming.", "proficient": False},
            "Acrobatics": {"ability": "dexterity", "description": "Balancing, tumbling, and avoiding attacks.", "proficient": False},
            "Stealth": {"ability": "dexterity", "description": "Hiding and sneaking.", "proficient": False},
            "Arcana": {"ability": "intelligence", "description": "Knowledge of magic and lore.", "proficient": False},
            "Religion": {"ability": "intelligence", "description": "Knowledge of deities and religious practices.", "proficient": False},
            "History": {"ability": "intelligence", "description": "Knowledge of past events.", "proficient": False},
            "Investigation": {"ability": "intelligence", "description": "Finding hidden objects and clues.", "proficient": False},
            "Insight": {"ability": "wisdom", "description": "Understanding motives and emotions.", "proficient": False},
            "Medicine": {"ability": "wisdom", "description": "Diagnosing and treating injuries.", "proficient": False},
            "Nature": {"ability": "wisdom", "description": "Knowledge of plants, animals, and the environment.", "proficient": False},
            "Perception": {"ability": "wisdom", "description": "Noticing details and changes in the environment.", "proficient": False},
            "Survival": {"ability": "wisdom", "description": "Tracking, hunting, and foraging.", "proficient": False},
            "Performance": {"ability": "charisma", "description": "Acting, singing, and entertaining.", "proficient": False},
            "Persuasion": {"ability": "charisma", "description": "Influencing others through speech.", "proficient": False},
            "Deception": {"ability": "charisma", "description": "Lying and misleading others.", "proficient": False},
            "Intimidation": {"ability": "charisma", "description": "Forcing others to act through threats.", "proficient": False},
            "Animal Handling": {"ability": "wisdom", "description": "Calming and controlling animals.", "proficient": False}
        }



        self.player_x = 0
        self.player_y = 0

        self.prof_skills = classes[char_class]["skills"]

        for skill in self.prof_skills:
            if skill in self.skills:
                self.skills[skill]["proficient"] = True

        self.languages = races[char_race]["languages"]
        self.bonus_stats = races[char_race]["bonus"]

        for stat, bonus in self.bonus_stats.items():
            if stat != 'all':
                self.stats[stat] += bonus
            else:
                for key in self.stats:
                    self.stats[key] += bonus

        self.experience = 0

        self.hit_points = classes[char_class]["hit_points"]

        self.max_hit_points = self.hit_points

        self.mana_points = classes[char_class]["mana_points"]

        self.armor_class = 10

        self.status_conditions = []

        self.active_effects = []

        self.inventory = []
        self.equipment = []
        self.equipped_slots = {
            "head": None,
            "torso": None,
            "back": None,
            "waist": None,
            "legs": None,
            "feet": None,
            "offhand": None,
            "main hand": None
        }

        self.head = self.equipped_slots['head']
        self.torso = self.equipped_slots['torso']
        self.back = self.equipped_slots['back']
        self.waist = self.equipped_slots['waist']
        self.legs = self.equipped_slots['legs']
        self.feet = self.equipped_slots['feet']
        self.offhand = self.equipped_slots['offhand']
        self.main_hand = self.equipped_slots['main hand']


        if char_class == "Barbarian":
            greataxe = Items("Greataxe", "weapon", 1, equipment_slot="main hand")
            handaxe = Items("Handaxe", "weapon", 1, equipment_slot="offhand")
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([greataxe, handaxe, explorer_pack])
            self.add_equipment(greataxe)
            self.add_equipment(handaxe)
        elif char_class == "Bard":
            rapier = Items("Rapier", "weapon", 1, equipment_slot="main hand")
            lute = Items("Lute", "unique", 1)
            entertainer_pack = Items("Entertainer's Pack", "unique", 1)
            self.inventory.extend([rapier, lute, entertainer_pack])
            self.add_equipment(rapier)
        elif char_class == "Cleric":
            mace = Items("Mace", "weapon", 1, equipment_slot="main hand")
            chain_mail = Items("Chain Mail", "equipment", 1, equipment_slot="torso", ac=4)
            holy_symbol = Items("Holy Symbol", "unique", 1)
            priest_pack = Items("Priest's Pack", "unique", 1)
            self.inventory.extend([mace, chain_mail, holy_symbol, priest_pack])
            self.add_equipment(chain_mail)
            self.add_equipment(mace)
        elif char_class == "Druid":
            scimitar = Items("Scimitar", "weapon", 1, equipment_slot="main hand")
            leather_armor = Items("Leather Armor", "equipment", 1, equipment_slot="torso", ac=2)
            druidic_focus = Items("Druidic Focus", "unique", 1)
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([scimitar, leather_armor, druidic_focus, explorer_pack])
            self.add_equipment(leather_armor)
            self.add_equipment(scimitar)
        elif char_class == "Fighter":
            longsword = Items("Longsword", "weapon", 1, equipment_slot="main hand")
            chain_mail = Items("Chain Mail", "equipment", 1, equipment_slot="torso", ac=4)
            shield = Items("Shield", "equipment", 1, equipment_slot="offhand", ac=2)
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([longsword, chain_mail, shield, explorer_pack])
            self.add_equipment(chain_mail)
            self.add_equipment(shield)
            self.add_equipment(longsword)
        elif char_class == "Monk":
            shortsword = Items("Shortsword", "weapon", 1, equipment_slot="main hand")
            dart = Items("Dart", "weapon", 10)
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([shortsword, dart, explorer_pack])
            self.add_equipment(shortsword)
        elif char_class == "Paladin":
            warhammer = Items("Warhammer", "weapon", 1, equipment_slot="main hand")
            chain_mail = Items("Chain Mail", "equipment", 1, equipment_slot="torso", ac=4)
            holy_symbol = Items("Holy Symbol", "unique", 1)
            priest_pack = Items("Priest's Pack", "unique", 1)
            self.inventory.extend([warhammer, chain_mail, holy_symbol, priest_pack])
            self.add_equipment(chain_mail)
            self.add_equipment(warhammer)
        elif char_class == "Ranger":
            shortsword = Items("Shortsword", "weapon", 1, equipment_slot="main hand")
            longbow = Items("Longbow", "weapon", 1, equipment_slot="offhand")
            leather_armor = Items("Leather Armor", "equipment", 1, equipment_slot="torso", ac=2)
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([shortsword, longbow, leather_armor, explorer_pack])
            self.add_equipment(leather_armor)
            self.add_equipment(shortsword)
        elif char_class == "Rogue":
            dagger = Items("Dagger", "weapon", 1, equipment_slot="main hand")
            shortbow = Items("Shortbow", "weapon", 1, equipment_slot="offhand")
            leather_armor = Items("Leather Armor", "equipment", 1, equipment_slot="torso", ac=2)
            thieves_tools = Items("Thieves' Tools", "unique", 1)
            burglar_pack = Items("Burglar's Pack", "unique", 1)
            self.inventory.extend([dagger, shortbow, leather_armor, thieves_tools, burglar_pack])
            self.add_equipment(leather_armor)
            self.add_equipment(dagger)
        elif char_class == "Sorcerer":
            dagger = Items("Dagger", "weapon", 1, equipment_slot="main hand")
            arcane_focus = Items("Arcane Focus", "unique", 1)
            component_pouch = Items("Component Pouch", "tool", 1)
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([dagger, arcane_focus, component_pouch, explorer_pack])
            self.add_equipment(dagger)
        elif char_class == "Warlock":
            light_crossbow = Items("Light Crossbow", "weapon", 1, equipment_slot="main hand")
            arcane_focus = Items("Arcane Focus", "unique", 1)
            scholar_pack = Items("Scholar's Pack", "unique", 1)
            self.inventory.extend([light_crossbow, arcane_focus, scholar_pack])
            self.add_equipment(light_crossbow)
        elif char_class == "Wizard":
            staff = Items("Staff", "weapon", 1, equipment_slot="main hand")
            hat = Items("Wizard Hat", "equipment", 1, equipment_slot="head", ac=1)
            spellbook = Items("Spellbook", "unique", 1)
            self.inventory.extend([staff, spellbook])
            self.add_equipment(hat)
            self.add_equipment(staff)
        elif char_class == "Artificer":
            light_hammer = Items("Light Hammer", "weapon", 1, equipment_slot="main hand")
            tinkers_tools = Items("Tinker's Tools", "unique", 1)
            leather_armor = Items("Leather Armor", "equipment", 1, equipment_slot="torso", ac=2)
            explorer_pack = Items("Explorer's Pack", "unique", 1)
            self.inventory.extend([light_hammer, tinkers_tools, leather_armor, explorer_pack])
            self.add_equipment(leather_armor)
            self.add_equipment(light_hammer)
            spellbook = Items("Spellbook", "unique", 1)
            self.inventory.extend([staff, spellbook])
            self.add_equipment(hat)
            self.add_equipment(staff)
        elif char_class == "Rogue":
            dagger = Items("Dagger", "weapon", 1, equipment_slot="main hand")
            cloak = Items("Cloak", "equipment", 1, equipment_slot="torso", ac=1)
            tools = Items("Thieves' Tools", "unique", 1)
            self.inventory.extend([dagger, tools])
            self.add_equipment(cloak)
            self.add_equipment(dagger)


        # Basic items for all classes
        self.add_item(Items("Health Potion", "consumable", 3))
        self.add_item(Items("Food Ration", "consumable", 5))
        self.add_item(Items("Water Flask", "consumable", 2))
        self.add_item(Items("Torch", "tool", 1, equipment_slot="offhand"))
        self.add_item(Items("Copper Coin", "currency", 50))
        self.add_item(Items("Silver Coin", "currency", 20))
        self.add_item(Items("Gold Coin", "currency", 10))

    def updateAC(self):
        self.armor_class = 10
        dex_mod = (self.stats["dexterity"] - 10) // 2
        self.armor_class += dex_mod

        for item in self.equipment:
            item.armor_class = item.armor_class if item.armor_class is not None else 0
            self.armor_class += item.armor_class

    def updateInitiative(self):
        self.initiative = (self.stats["dexterity"] - 10) // 2

    def add_item(self, item):
        if item in self.equipment:
            self.remove_equipment(item)
        self.inventory.append(item)

    def remove_item(self, item):
        if item in self.inventory:
            self.inventory.remove(item)
        
    def add_equipment(self, item):
        self.equipment.append(item)
        if item in self.inventory:
            self.update_equipment(item)
            self.remove_item(item)

    def update_equipment(self, item):
        if item in self.equipment:
            equipSlot = item.getEquipmentSlot()

            if self.equipped_slots[equipSlot] == 'None' or self.equipped_slots[equipSlot] == None:
                self.equipped_slots[equipSlot] = item
                self.updateAC()
            else:
                self.unequip_item(self.equipped_slots[equipSlot])

                self.equipped_slots[equipSlot] = item


    def unequip_item(self, item):
        if self.equipped_slots.get(item.getEquipmentSlot()).name == item.name:

            self.equipped_slots[item.getEquipmentSlot()] = 'None'
            if item.armor_class != None:
                self.armor_class -= item.armor_class

            if item.type == "weapon" or item.type == "tool":
                self.add_item(item)

    def show_info(self, class_name, width, height):
        print(f"{'Showing info for ' + class_name}")
        info = { class_name: classes.get(class_name, {}).get("description", None) }
        races_selected = False
        if info.get(class_name) is None:
            info = { class_name: races.get(class_name, {}).get("description", None) }
            races_selected = True

        if races_selected:
            os.system("cls" if os.name == "nt" else "clear")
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
            os.system("cls" if os.name == "nt" else "clear")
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

    def create_new_game(self, width, height):
        class_selected = 0
        race_selected = 0
        race_confirmed, class_confirmed = False, False
        class_names = list(classes.keys())
        race_names = list(races.keys())
        clear_screen()
        box_width = 40
        box_x = (width - box_width) // 2
        box_y = height // 4
        print("\n" * box_y)
        print(" " * box_x + "+" + "-" * (box_width - 2) + "+")
        print(" " * box_x + "|{:^{w}}|".format("Character Creation", w=box_width-2))
        print(" " * box_x + "|{:^{w}}|".format("Enter your name:", w=box_width-2))
        print(" " * box_x + "+" + "-" * (box_width - 2) + "+")

        start_row = box_y + 7  
        start_col = box_x - 4

        for i, line in enumerate(lines):
            print(f"\033[{start_row+i};{start_col}H{line}")

        name = input_centered("", start_row + 2, start_col)

        while not race_confirmed:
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
                self.show_info(self, race_names[race_selected], width, height)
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

        while not class_confirmed:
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
                self.show_info(self, class_names[class_selected], width, height)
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
            
            break
            
        plr.updateAC()

        clear_screen()
        qlines = quest_frame_one.splitlines()

        start_row = box_y
        start_col = (width - 31) // 2

        height = len(qlines)
        width = max(len(l) for l in qlines)

        text_row = height // 2

        animate_meet_in_middle(
            qlines,
            start_row,
            start_col,
            text_row=text_row,
            delay=0.045
        )

        animate_text_meet_middle(
            "A New Start",
            width,
            start_row + text_row,
            start_col,
            delay=0.02
        )

        time.sleep(2.5)
        return plr


    def remove_equipment(self, item): 
        self.equipment.remove(item)

    
    def level_up(self):
        self.level += 1
    
    def gain_experience(self, amount):
        self.experience += amount
        if self.experience >= 100:
            self.level_up()
    
    def set_status_condition(self, condition):
        self.status_conditions.append(condition)

    def remove_status_condition(self, condition):
        if condition in self.status_conditions:
            self.status_conditions.remove(condition)

    def clear_status_conditions(self):
        self.status_conditions.clear()

    def add_active_effect(self, effect):
        self.active_effects.append(effect)

    def remove_active_effect(self, effect):
        if effect in self.active_effects:
            self.active_effects.remove(effect)

    def clear_active_effects(self):
        self.active_effects.clear()

    def heal(self, amount):
        if self.hit_points < self.max_hit_points:
            heal_amount = min(amount, self.max_hit_points - self.hit_points)
            self.hit_points += randint(heal_amount * 0.5, heal_amount)

    def getSelectedStat(self, num):
        for i, stat in enumerate(self.stats):
            if i == num:
                return stat
        return None

    def attack(self, target):
        if not target:
            print("No target to attack.")
            return

        damage = self.getSelectedStat(0)  # Assuming 0 is the index for attack damage
        target.take_damage(damage)
        print(f"{self.name} attacks {target.name} for {damage} damage.")


def open_inventory(character, width, height):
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

        

if __name__ == "__main__":
    plr = player("Player", "Rogue", "Human", 1)
    plr.stats["strength"] = 16
    plr.stats["dexterity"] = 14
    plr.stats["constitution"] = 12
    Item = Items("Short Sword", "weapon", 1, equipment_slot="main hand")
    Sword = Items("Long Sword", "weapon", 1, equipment_slot="main hand", ac=2)
    wooden_shield = Items("Wooden Shield", "equipment", 1, equipment_slot="offhand", ac=2)
    plr.add_equipment(Item)
    plr.update_equipment(Item)
    running = True
    import os 
    while running:
        print("PLAYER TESTING SCRIPT")
        print("1. Add Item")
        print("2. Equip Item")
        print("3. Unequip Item")
        print("4. Show Equipped Items")
        print("5. Exit")

        print()
        print("Equipped Items:")
        for item in plr.equipped_slots.values():
            if item is not None and item != 'None':
                print(f"{item.name} in {item.equipment_slot}")
                if hasattr(item, 'armor_class') and item.armor_class is not None:
                    print(f"  Armor Class: {item.armor_class}")
                print(plr.armor_class)
            else:
                print("Empty Slot")

        print(len(plr.stats) )
        choice = input("Choose an option: ")

        if choice == "1":
            plr.updateAC()
        elif choice == "2":
            plr.add_equipment(Item)
        elif choice == "3":
            plr.unequip_item(Item)
        elif choice == "4":
            plr.updateAC()
            input("Press Enter to continue...")
        elif choice == "5":
            running = False
        else:
            print("Invalid choice. Please try again.")

        os.system('cls' if os.name == 'nt' else 'clear')

