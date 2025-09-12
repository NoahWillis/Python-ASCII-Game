from random import randint

from items import Items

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
            "Intimidation": {"ability": "charisma", "description": "Forcing others to act through threats.", "proficient": False}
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

