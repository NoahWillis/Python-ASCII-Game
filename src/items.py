

from random import randint


class Items:
    def __init__(self, name, type, ms, equipment_slot=None, ac=None, hitDie=None):
        self.name = name
        self.type = type
        self.max_stack = ms
        self.min_stack = 1
        self.current_stack = 1
        self.equipment_slot = equipment_slot
        self.armor_class = ac 
        
        if (type == "currency"):
            self.max_stack = 9999
            self.current_stack = ms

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
        if self.current_stack > 0:
            self.current_stack -= 1

            if self.type == "consumable" and self.current_stack <= 0:
                if self.name == "Health Potion":
                    character.heal(randint(5, 10))
                elif self.name == "Food Ration":
                    character.heal(randint(2, 5))
                elif self.name == "Water Flask":
                    character.drink(randint(1, 3))


        else:
            raise ValueError("No items left to consume")
        
    def getName(self):
        return self.name.strip()

    def getEquipmentSlot(self):
        return self.equipment_slot

