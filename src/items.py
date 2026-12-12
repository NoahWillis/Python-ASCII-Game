from random import randint


HEALING = {"Health Potion": (5, 10), "Food Ration": (2, 5), "Water Flask": (1, 3)}
CONSUMABLE_LIMIT = 99


class Items:
    def __init__(self, name, type, ms, equipment_slot=None, ac=None, hitDie=None):
        self.name = name
        self.hitDie = hitDie
        if type == "weapon" and not hitDie:
            self.hitDie = {"Greataxe": "1d12", "Longsword": "1d8", "Warhammer": "1d8",
                           "Longbow": "1d8", "Light Crossbow": "1d8", "Rapier": "1d8",
                           "Dagger": "1d4"}.get(name, "1d6")
        self.type = type
        self.max_stack = CONSUMABLE_LIMIT if type == 'consumable' else ms
        self.min_stack = 1
        self.current_stack = 1
        self.equipment_slot = equipment_slot
        self.armor_class = ac 
        
        if (type == "currency"):
            self.max_stack = 9999
            self.current_stack = ms

    def summary(self):
        if self.type == "consumable":
            low, high = HEALING[self.name]
            return f"+{low}-{high} HP"
        if self.name == "Torch":
            return "+5 sight"
        parts = []
        if self.hitDie:
            parts.append(f"{self.hitDie} DMG")
        if self.armor_class or self.type == "equipment":
            parts.append(f"{self.armor_class or 0:+} AC")
        return " / ".join(parts)

    def label(self):
        if self.type == "consumable":
            return f"{self.name} x{self.current_stack}"
        return f"{self.name}  {self.summary()}".rstrip()

    def details(self, player):
        if self.type == "consumable":
            return self.label(), f"Heals {self.summary()}  |  1 per use"
        if not self.equipment_slot:
            return self.label(), self.type.title()
        slot = self.equipment_slot
        current = player.equipped_slots.get(slot)
        heading = f"{self.label()}  |  {slot.title()}"
        if current is self:
            return heading, "Equipped  |  Enter to unequip"
        other = current.label() if isinstance(current, Items) else "Empty"
        delta = (self.armor_class or 0) - (getattr(current, "armor_class", 0) or 0)
        comparison = f"Equipped: {other}"
        if delta:
            comparison += f"  |  AC {player.armor_class} -> {player.armor_class + delta}"
        return heading, comparison

    def get_type(self):
        return [self.type]

    def set_current_stack(self, amount):
        if amount <= self.max_stack and amount >= self.min_stack:
            self.current_stack = amount
        else:
            raise ValueError("Invalid stack amount")

    def get_current_stack(self):
        return self.current_stack
    
    def consume_item(self, character):
        if self.type != "consumable" or self.current_stack <= 0:
            raise ValueError("No usable item")
        character.heal(randint(*HEALING[self.name]))
        self.current_stack -= 1

    def getName(self):
        return self.name.strip()

    def getEquipmentSlot(self):
        return self.equipment_slot

