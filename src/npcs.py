from items import Items

enemy_npcs = {
    "Goblin": {
        "hit_points": 6,
        "armor_class": 15,
        "attack": '1d6',
        "experience": 50,
        "aggro_level": 2,
        "drops": [
            Items("Goblin Dagger", "weapon", 1, equipment_slot="main hand", ac=1),
            Items("Copper Coin", "currency", 1),
            Items("Goblin Ear", "unique", 1)
        ]
    },
    "Orc": {
        "hit_points": 12,
        "armor_class": 13,
        "attack": '1d8',
        "experience": 100,
        "aggro_level": 3,
        "drops": [
            Items("Orcish Greataxe", "weapon", 1, equipment_slot="two handed", ac=2),
            Items("Silver Coin", "currency", 1),
            Items("Orc Tooth", "unique", 1)
        ]
    },
    "Troll": {
        "hit_points": 30,
        "armor_class": 12,
        "attack": '2d6',
        "experience": 200,
        "aggro_level": 4,
        "drops": [
            Items("Troll Club", "weapon", 1, equipment_slot="two handed", ac=3),
            Items("Silver Coin", "currency", 1),
            Items("Troll Fat", "unique", 1)
        ]
    },
    "Skeleton": {
        "hit_points": 8,
        "armor_class": 13,
        "attack": '1d6',
        "experience": 60,
        "aggro_level": 1,
        "drops": [
            Items("Rusty Sword", "weapon", 1, equipment_slot="main hand", ac=1),
            Items("Bone Fragment", "unique", 1),
            Items("Copper Coin", "currency", 1)
        ]
    },
    "Bandit": {
        "hit_points": 10,
        "armor_class": 12,
        "attack": '1d8',
        "experience": 80,
        "aggro_level": 2,
        "drops": [
            Items("Bandit Knife", "weapon", 1, equipment_slot="main hand", ac=1),
            Items("Leather Hood", "equipment", 1, equipment_slot="head", ac=1),
            Items("Silver Coin", "currency", 1)
        ]
    },
    "Wolf": {
        "hit_points": 14,
        "armor_class": 11,
        "attack": '1d6',
        "experience": 70,
        "aggro_level": 3,
        "drops": [
            Items("Wolf Pelt", "unique", 1),
            Items("Wolf Fang", "unique", 1),
            Items("Copper Coin", "currency", 1)
        ]
    },
    "Zombie": {
        "hit_points": 16,
        "armor_class": 8,
        "attack": '1d8',
        "experience": 90,
        "aggro_level": 1,
        "drops": [
            Items("Rotten Flesh", "unique", 1),
            Items("Zombie Tooth", "unique", 1),
            Items("Copper Coin", "currency", 1)
        ]
    },
    "Bandit Leader": {
        "hit_points": 22,
        "armor_class": 14,
        "attack": '2d6',
        "experience": 150,
        "aggro_level": 3,
        "drops": [
            Items("Bandit Sword", "weapon", 1, equipment_slot="main hand", ac=2),
            Items("Bandit Cloak", "equipment", 1, equipment_slot="torso", ac=2),
            Items("Gold Coin", "currency", 1)
        ]
    },
    "Spider": {
        "hit_points": 6,
        "armor_class": 12,
        "attack": '1d4',
        "experience": 40,
        "aggro_level": 2,
        "drops": [
            Items("Spider Silk", "unique", 1),
            Items("Spider Venom", "unique", 1),
            Items("Copper Coin", "currency", 1)
        ]
    },
    "Slime": {
        "hit_points": 10,
        "armor_class": 7,
        "attack": '1d6',
        "experience": 50,
        "aggro_level": 1,
        "drops": [
            Items("Slime Core", "unique", 1),
            Items("Slime Residue", "unique", 1),
            Items("Copper Coin", "currency", 1)
        ]
    },
    "Bandit Archer": {
        "hit_points": 12,
        "armor_class": 12,
        "attack": '1d8',
        "experience": 100,
        "aggro_level": 2,
        "drops": [
            Items("Shortbow", "weapon", 1, equipment_slot="main hand", ac=1),
            Items("Arrow", "unique", 5),
            Items("Silver Coin", "currency", 1)
        ]
    },
    "Witch": {
        "hit_points": 18,
        "armor_class": 10,
        "attack": '2d4',
        "experience": 120,
        "aggro_level": 4,
        "drops": [
            Items("Witch Hat", "equipment", 1, equipment_slot="head", ac=1),
            Items("Magic Potion", "consumable", 2),
            Items("Silver Coin", "currency", 1)
        ]
    },
    "Minotaur": {
        "hit_points": 28,
        "armor_class": 15,
        "attack": '2d8',
        "experience": 250,
        "aggro_level": 5,
        "drops": [
            Items("Minotaur Axe", "weapon", 1, equipment_slot="two handed", ac=4),
            Items("Minotaur Horn", "unique", 1),
            Items("Gold Coin", "currency", 1)
        ]
    }
}