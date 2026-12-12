"""One command resolves one round. No terminal I/O here."""
from npcs import enemy_npcs
from character import classes

FOES = dict(enemy_npcs, **{"Bell Saint": dict(hit_points=38, armor_class=15, attack="2d4")})
TRAITS = {
    "Bandit": "Heavy blade. Guard halves damage.",
    "Spider": "Venom burns next round. Guard cleanses it.",
    "Wolf": "Swift. Wins initiative ties.",
    "Orc": "Charges every third round. Guard to counter.",
    "Skeleton": "Brittle against spells and hammers.",
    "Witch": "Drains life on hit. Interrupt with a spell.",
    "Bandit Leader": "Charges every third round. Guard to counter.",
    "Bell Saint": "Every third toll doubles damage. Guard reflects it.",
}
CHARGERS = {"Orc", "Bandit Leader", "Bell Saint"}


def modifier(p, stat):
    return (p.stats[stat] - 10) // 2


def enemy_hp(name, level):
    return FOES[name]["hit_points"] + min(6, level-1)


def max_mana(p):
    return classes[p.char_class]["mana_points"] + p.level - 1


def dice(rng, expression):
    count, sides = map(int, expression.split("d"))
    return sum(rng.randint(1, sides) for _ in range(count))


def consume(p, item):
    item.consume_item(p)
    if not item.current_stack:
        p.remove_item(item)


class Battle:
    def __init__(self, p, name, rng, ally=False):
        self.p, self.name, self.rng = p, name, rng
        self.foe = FOES[name]
        self.max_hp = enemy_hp(name, p.level)
        self.hp = self.max_hp
        self.ally = ally
        self.poison = self.exposed = False
        self.turn = 1
        self.outcome = None
        p.updateInitiative()
        hero = self.roll() + p.initiative
        enemy = self.roll() + (3 if name == "Wolf" else 0)
        self.first = hero > enemy or (hero == enemy and name != "Wolf")
        self.log = [f"Initiative {hero} vs {enemy}. {'You' if self.first else name} act first."]

    def roll(self):
        return self.rng.randint(1, 20)

    @property
    def charged(self):
        return self.name in CHARGERS and self.turn % 3 == 0

    def round(self, action):
        if self.outcome:
            return
        p = self.p
        potion = next((i for i in p.inventory if i.name == "Health Potion"), None)
        if action not in ("a", "g", "p", "f", "m", "b"):
            return "Choose a listed move."
        if action == "p" and (not potion or p.hit_points == p.max_hit_points):
            return "Need a potion and missing HP."
        if action == "m" and p.mana_points < 2:
            return "Need 2 MP. Guard restores 1."
        self.log = []
        if action == "g":
            self.poison = False
            p.mana_points = min(max_mana(p), p.mana_points + 1)
            self.log.append("Guard raised. Venom cleared.")
        if self.poison:
            p.hit_points -= 1
            self.poison = False
            self.log.append("Venom -1 HP.")
        moves = (self.hero, self.enemy) if self.first else (self.enemy, self.hero)
        for move in moves:
            if self.hp <= 0 or p.hit_points <= 0 or self.outcome:
                break
            move(action)
        if self.hp <= 0:
            self.outcome = "won"
        elif p.hit_points <= 0:
            self.outcome = "lost"
        self.exposed = action == "b"
        self.turn += 1

    def hero(self, action):
        p = self.p
        if action == "f":
            if self.roll() + p.initiative >= 9:
                self.outcome = "fled"
            else:
                self.log.append("Escape failed.")
            return
        if action == "p":
            consume(p, next(i for i in p.inventory if i.name == "Health Potion"))
            self.log.append("Drank a potion.")
            return
        if action == "g":
            return
        weapon = p.equipped_slots["main hand"]
        offhand = p.equipped_slots["offhand"]
        if offhand and "bow" in offhand.name.lower():
            weapon = offhand
        if action == "m":
            p.mana_points -= 2
            power = max(modifier(p, k) for k in ("wisdom", "intelligence", "charisma"))
            damage = max(2, dice(self.rng, "1d6") + power + p.level + 1)
            label = "Spark"
        else:
            roll = self.roll()
            skill = max(modifier(p, "strength"), p.initiative)
            score = roll + skill + 2 + p.level - (2 if action == "b" else 0)
            if roll == 1 or (roll != 20 and score < self.foe["armor_class"]):
                self.log.append(f"You miss (d20 {roll}).")
                return
            die = weapon.hitDie if weapon and weapon.hitDie else "1d4"
            damage = dice(self.rng, die) + skill + p.level
            if action == "b":
                damage += 7 if p.char_class == "Barbarian" else 5
            if p.char_class in ("Rogue", "Ranger") and self.turn == 1:
                damage += dice(self.rng, "1d4")
            if offhand and offhand.type == "weapon" and offhand is not weapon:
                damage += 1
            if roll == 20:
                damage += dice(self.rng, die)
            label = f"{'CRIT' if roll == 20 else 'Hit'} (d20 {roll})"
        if self.name == "Skeleton" and (action == "m" or (weapon and weapon.name in ("Mace", "Warhammer"))):
            damage += 3
        damage = max(1, damage) + int(self.ally)
        self.hp -= damage
        self.log.append(f"{label} deals {damage}.")

    def enemy(self, action):
        if action == "g" and self.charged:
            self.hp -= 7
            self.log.append("Counter! 7 reflected.")
            return
        if self.name == "Witch" and action == "m":
            self.log.append("Drain interrupted.")
            return
        roll = self.roll()
        defense = self.p.armor_class + (5 if action == "g" else 0) - 2 * self.exposed
        bonus = 3 + self.foe["hit_points"] // 12
        if roll == 1 or (roll < 20 and roll + bonus < defense):
            self.log.append(f"{self.name} misses ({roll}).")
            return
        damage = dice(self.rng, self.foe["attack"])
        if self.charged or roll == 20:
            damage *= 2
        if action == "g":
            damage //= 2
        elif self.name == "Spider":
            self.poison = True
        if self.name == "Witch":
            self.hp = min(self.max_hp, self.hp + damage // 2)
        self.p.hit_points -= damage
        self.log.append(f"{self.name} rolls {roll} for {damage} damage.")
