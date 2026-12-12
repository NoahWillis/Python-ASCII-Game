"""Campaign state and transitions shared by the console and tests."""
from copy import copy
from random import Random
from battle import FOES, Battle, enemy_hp, modifier, max_mana, consume
from character import races
from items import Items
from vale import Vale, TOWNS, DEPTHS, DIRECTIONS
from depths import floor, field_of_view

STORY = [
    ("Reedwick", "Talk to Fen about the bell that stole your voice."),
    ("Salt Cave", "Defeat the salt keeper and recover the clapper."),
    ("Latchford", "Show the clapper to Captain Moss."),
    ("Choir Ruins", "Break the witch's hold on the choir."),
    ("Highglass", "Bring the stolen notes to Siv."),
    ("Mute Spire", "Silence the Bell Saint."),
    ("Highglass", "Decide the fate of the voices with Siv."),
]
# giver, objective, gold, XP
JOBS = {
    "Post": ("Reedwick", "Carry Pip's letter to Moss in Latchford.", 5, 30),
    "Strike": ("Latchford", "Inspect Old Ferry, then report to Moss.", 8, 45),
    "Salvage": ("Highglass", "Search the Salt Cave vault. Return Siv's lens.", 12, 60),
    "Hunt": ("Reedwick", "Hunt the wolf at Star Cairn. Return to Fen.", 9, 45),
}
SHOP = {
    "Health Potion": (4, Items("Health Potion", "consumable", 3)),
    "Oak Shield": (9, Items("Oak Shield", "equipment", 1, "offhand", 2)),
    "River Mail": (16, Items("River Mail", "equipment", 1, "torso", 4)),
    "Chime Blade": (22, Items("Chime Blade", "weapon", 1, "main hand", hitDie="2d6")),
}


def initialize(p):
    p.max_hit_points += max(0, modifier(p, "constitution")) + 5 + 4 * (p.level - 1)
    p.updateAC()
    p.updateInitiative()


class Game:
    def __init__(self, p, seed, layout=2):
        self.p = p
        self.world = Vale(seed, layout)
        self.rng = Random(seed)
        self.stage = 0
        self.flags = set()
        self.jobs = {}
        self.seen = set()
        self.camps = set()
        self.inside = None
        self.explored = {}
        self.turn = 0
        self.fight = None
        self.target = None
        self.encounter_pos = None
        self.travel("Reedwick")

    @property
    def pos(self):
        return self.p.player_x, self.p.player_y

    @property
    def site(self):
        return self.world.names.get(self.pos)

    @property
    def dungeon(self):
        return floor(self.world.seed, self.site)

    @property
    def room(self):
        if self.inside is not None:
            return self.dungeon.rooms.get(self.inside, "passage")

    @property
    def links(self):
        return self.dungeon.links.get(self.room, {})

    @property
    def minutes(self):
        return 8*60 + self.turn*5

    @property
    def phase(self):
        hour = self.minutes//60 % 24
        if 7 <= hour < 18:
            return "Day"
        if 18 <= hour < 20:
            return "Dusk"
        if 5 <= hour < 7:
            return "Dawn"
        return "Night"

    @property
    def clock(self):
        hour, minute = divmod(self.minutes, 60)
        return f"D{hour//24+1} {hour%24:02}:{minute:02} {self.phase}"

    @property
    def torch(self):
        return getattr(self.p.equipped_slots.get("offhand"), "name", None) == "Torch"

    @property
    def radius(self):
        if not self.room and self.phase == "Day":
            return None
        base = 4 if self.room or self.phase == "Night" else 9
        return base + (5 if self.torch else 2 if races[self.p.char_race]["darkvision"] else 0)

    def advance(self):
        self.turn += 1
        if self.inside is None and self.turn % 4 == 0:
            self.world.patrol(self.pos, self.turn)

    def locked(self, pos):
        required = self.dungeon.locks.get(pos)
        if required and self.site + "/" + required not in self.flags:
            return required

    def visibility(self):
        radius = self.radius
        if radius is None:
            return None
        if self.room:
            dungeon = self.dungeon
            visible = field_of_view(self.inside, radius,
                                    lambda pt: pt not in dungeon.tiles or self.locked(pt))
            visible.intersection_update(dungeon.tiles | dungeon.walls)
            # A ray down a narrow corridor hits the near wall. Light the facing
            # edges beside the visible floor too, without exposing rooms beyond.
            ox, oy = self.inside
            for x, y in visible & dungeon.tiles:
                for dx, dy in DIRECTIONS.values():
                    pt = x+dx, y+dy
                    if pt in dungeon.walls and (pt[0]-ox)**2 + (pt[1]-oy)**2 <= radius**2:
                        visible.add(pt)
            self.explored.setdefault(self.site, set()).update(visible)
            return visible
        return field_of_view(self.pos, radius, lambda pt: self.world.tile(*pt).id in ("X", "^"))

    def dungeon_symbol(self, pos):
        if pos not in self.dungeon.tiles:
            return "#"
        if self.locked(pos):
            return "+"
        room = self.dungeon.features.get(pos)
        if room == "gate":
            return "<"
        if room and self.site + "/" + room not in self.flags:
            return {"guard": "E", "boss": "B", "riddle": "?", "key": "k",
                    "vault": "$", "trap": "^"}[room]
        return "."

    def leave(self):
        self.inside = None
        return "Back outside."

    def destinations(self):
        return {**{name: self.world.sites[name] for name in sorted(self.seen)},
                **{f"Camp {pos}": pos for pos in sorted(self.camps)}}

    def travel(self, site):
        if site in self.world.sites:
            pos = self.world.sites[site]
            self.seen.add(site)
        else:
            pos = self.destinations()[site]
        self.inside = None
        self.p.player_x, self.p.player_y = pos

    @property
    def gold(self):
        return sum(i.current_stack for i in self.p.inventory if i.name == "Gold Coin")

    def pay(self, amount):
        if amount > self.gold:
            return False
        for coin in self.p.inventory[:]:
            if coin.name == "Gold Coin" and amount > 0:
                take = min(amount, coin.current_stack)
                coin.current_stack -= take
                amount -= take
                if not coin.current_stack:
                    self.p.remove_item(coin)
        return True

    def reward(self, gold, xp):
        old = self.p.level
        if gold:
            coin = next((i for i in self.p.inventory if i.name == "Gold Coin" and
                         i.current_stack + gold <= i.max_stack), None)
            if coin:
                coin.current_stack += gold
            else:
                self.p.add_item(Items("Gold Coin", "currency", gold))
        self.p.gain_experience(xp)
        msg = f" +{gold}g +{xp} XP."
        if old != self.p.level:
            self.p.mana_points = max_mana(self.p)
            msg += f" LEVEL {self.p.level}! +{2*(self.p.level-old)} stats [L]"
        return msg

    def stock(self):
        return list(SHOP)[:2 + TOWNS.index(self.site)]

    def price(self, name):
        return SHOP[name][0] - int("honest" in self.flags)

    def buy(self, name):
        if self.site not in TOWNS or name not in self.stock():
            return "Unavailable."
        if not self.pay(self.price(name)):
            return "Too little gold."
        self.p.add_item(copy(SHOP[name][1]))
        return "Bought " + name

    def sell(self, item):
        if self.site not in TOWNS or item not in self.p.inventory or item.type not in ("weapon", "equipment", "consumable"):
            return "No offer."
        if item.current_stack > 1:
            item.current_stack -= 1
        else:
            self.p.remove_item(item)
        return "Sold 1 " + item.name + self.reward(SHOP.get(item.name, (4,))[0] // 2, 0)

    def use(self, item):
        if item in self.p.equipment:
            self.p.unequip_item(item)
        elif item in self.p.inventory and item.equipment_slot:
            self.p.add_equipment(item)
        elif item in self.p.inventory and item.type == "consumable":
            if self.p.hit_points == self.p.max_hit_points:
                return "Already healthy."
            consume(self.p, item)
        else:
            return "Keep this in your pack."
        return item.name + " used."

    def rest(self):
        if self.site not in TOWNS:
            return "Seek an inn."
        fee = 0 if self.site == "Reedwick" or "returned" in self.flags else 2
        if not self.pay(fee):
            return "Fen offers free beds in Reedwick."
        self.p.hit_points = self.p.max_hit_points
        self.p.mana_points = max_mana(self.p)
        self.turn += 96
        return f"Rested 8 hours for {fee}g. HP and MP restored."

    def adjacent_enemy(self):
        x, y = self.pos
        for key, (dx, dy) in DIRECTIONS.items():
            name = self.world.enemy_at(x+dx, y+dy)
            if name:
                foe = FOES[name]
                hp = enemy_hp(name, self.p.level)
                return f"[{key.upper()}] Fight {name}  |  HP {hp}  AC {foe['armor_class']}  DMG {foe['attack']}"
        return ""

    def room_enemy(self, room):
        if room in ("guard", "boss") and self.site + "/" + room not in self.flags:
            return DEPTHS[self.site][int(room == "boss")]

    def move(self, key):
        if self.room:
            return self.cross(key)
        dx, dy = DIRECTIONS[key]
        x, y = self.pos
        tile = self.world.tile(x+dx, y+dy)
        if tile.blocked:
            return "Blocked. Look for a road or bridge."
        enemy = self.world.enemy_at(x+dx, y+dy)
        if enemy:
            self.encounter_pos = x+dx, y+dy
            return self.challenge(enemy)
        self.p.player_x, self.p.player_y = x+dx, y+dy
        self.advance()
        if self.site:
            fresh = self.site not in self.seen
            self.seen.add(self.site)
            return ("Discovered " if fresh else "Welcome to ") + self.site
        if tile.id == "!":
            fresh = self.pos not in self.camps
            self.camps.add(self.pos)
            return ("Discovered " if fresh else "") + "Campfire [Enter]  +HP  +MP"
        if tile.id not in "=+" and "guide" not in self.flags and self.rng.randrange(60) == 2:
            self.flags.add("guide")
            return "Wandering Tern catches your sleeve. 'Watch the floor! I'll scout the traps for you.'"
        return ""

    def enter(self):
        if self.room:
            if self.inside == self.dungeon.centers["gate"]:
                return self.leave()
            return "Find the stairs (<) or press X to leave."
        if self.world.tile(*self.pos).id == "!":
            self.p.hit_points = self.p.max_hit_points
            self.p.mana_points = max_mana(self.p)
            self.turn += 96
            return "Campfire  |  8 hours  |  HP + MP full"
        if self.site in DEPTHS:
            if self.stage < 1 + 2 * list(DEPTHS).index(self.site):
                return "A seal resists. Check the journal."
            self.inside = self.dungeon.centers["gate"]
            return "You descend."
        if self.site == "Old Ferry":
            self.flags.add("ledger")
            return "Under a loose board: two toll ledgers. Moss has been charging twice!"
        if self.site == "Star Cairn":
            if "pelt" in self.flags:
                return "Only paw prints remain."
            return self.challenge("Wolf", "pelt")
        return "No entrance here."

    def cross(self, key):
        dx, dy = DIRECTIONS[key]
        x, y = self.inside
        pos = x+dx, y+dy
        if pos not in self.dungeon.tiles:
            return "Stone wall."
        required = self.locked(pos)
        if required:
            return {"key": "Locked. Find the brass key (k).",
                    "guard": "Defeat the guardian (E) first.",
                    "riddle": "Read the inscription (?) with Enter."}[required]
        room = self.dungeon.features.get(pos)
        enemy = self.room_enemy(room)
        if enemy:
            return self.challenge(enemy, self.site + "/" + room)
        self.inside = pos
        self.advance()
        if not room or room == "gate":
            return ""
        site = self.site
        marker = site + "/" + room
        if marker in self.flags or room == "riddle":
            return ""
        self.flags.add(marker)
        if room == "key":
            return "A brass key turns in your palm. It fits the vault."
        if room == "trap":
            if ("guide" in self.flags or races[self.p.char_race]["darkvision"] or
                    "Perception" in self.p.prof_skills or any(i.name == "Torch" for i in self.p.equipment)):
                return "You spot a wire and step over it."
            self.p.hit_points = max(1, self.p.hit_points - 3)
            return "Salt darts! Lost up to 3 HP. A lit torch would help."
        if room == "vault":
            loot = {"Salt Cave": "Oak Shield", "Choir Ruins": "Chime Blade", "Mute Spire": "Health Potion"}[site]
            self.p.add_item(copy(SHOP[loot][1]))
            lens = " and Siv's lens" if site == "Salt Cave" else ""
            return "Found " + loot + lens + self.reward(5, 15)
        return ""

    def search(self):
        if self.room != "key":
            return "No hidden passage here."
        if self.site + "/key" not in self.flags:
            return "Take the brass key (k) first."
        secret = self.site + "/secret"
        if secret in self.flags:
            return "An empty niche."
        self.flags.add(secret)
        self.p.add_item(copy(SHOP["Health Potion"][1]))
        return "The brass hook opens a hidden niche. Found a potion." + self.reward(2, 10)

    def solve(self, word):
        if self.room == "riddle" and word == DEPTHS[self.site][3]:
            self.flags.add(self.site + "/riddle")
            return "The stone door swings open."
        return "The door stays shut. Try again."

    def challenge(self, name, target=None):
        self.fight = Battle(self.p, name, self.rng, "ally" in self.flags)
        self.target = target
        return f"{name} blocks the way!"

    def finish(self):
        outcome, target = self.fight.outcome, self.target
        if not outcome:
            return ""
        self.fight = self.target = None
        if self.encounter_pos is not None:
            if outcome == "won":
                self.world.defeat(self.encounter_pos)
                self.p.player_x, self.p.player_y = self.encounter_pos
                self.advance()
            self.encounter_pos = None
        if outcome == "lost":
            loss = min(3, self.gold)
            self.pay(loss)
            self.travel("Reedwick")
            self.rest()
            return f"Fen fishes you out of the river. Lost {loss}g. Restored at Reedwick."
        if outcome == "fled":
            return "You slip away."
        if target:
            self.flags.add(target)
        if target and "/" in target:
            self.inside = self.dungeon.centers[target.split("/")[1]]
            self.advance()
            if self.room == "boss":
                self.stage += 1
                return {2: "The clapper beats like a heart. Moss's badge is welded to it.",
                        4: "Stolen notes spill from the witch. One sings your childhood nickname.",
                        6: "The Saint cracks. A thousand voices ask to go home."}[self.stage] + self.reward(12, 85)
        if self.rng.randrange(4) == 0:
            self.p.add_item(copy(SHOP["Health Potion"][1]))
            return "Victory! Found a potion." + self.reward(3, 35)
        return "Victory!" + self.reward(3, 35)

    def talk(self, choice=""):
        if self.stage == 0 and self.site == "Reedwick":
            self.stage = 1
            return "Fen: 'The Saint took our voices for his bell. I speak through a reed. Fetch the clapper from Salt Cave!'"
        if self.stage == 2 and self.site == "Latchford":
            self.stage = 3
            return "Moss: 'I traded that badge for safe passage. The witch keeps the notes at Choir Ruins. Take my pass.'" + self.reward(4, 25)
        if self.stage == 4 and self.site == "Highglass":
            self.stage = 5
            return "Siv: 'I forged the bell to warn of floods. Now it feeds. Take this tuning fork to Mute Spire.'" + self.reward(6, 30)
        if self.stage == 6 and self.site == "Highglass":
            if choice not in ("return", "bind"):
                return "Siv: 'Return the voices or bind them to keep the flood warning alive?'"
            self.stage = 7
            if choice == "return":
                self.flags.add("returned")
                ending = "The valley sings again. Fen trains a watch along the banks. Every inn keeps a bed for you."
            else:
                self.flags.add("bound")
                ending = "The bell warns of a midnight flood. Hundreds survive. At dawn Fen signs your name in silence."
            return "THE END - " + ending + self.reward(20 if choice == "return" else 40, 100)
        if self.stage == 7:
            return "A chorus sings your name." if "returned" in self.flags else "Hands rise in silent greeting."
        if self.site == "Latchford" and "honest" in self.flags:
            return "Moss: 'Every coin returned. They still won't let me near a boat.'"
        return {"Reedwick": "Fen: 'Pip flies faster than any horse. Ask him about the post.'",
                "Latchford": "Moss: 'Keep to the bridges. The river collects debts.'",
                "Highglass": "Siv: 'Look in the glass. See the shape your voice leaves?'"}.get(self.site)

    def job(self, name, choice=""):
        giver, objective, gold, xp = JOBS[name]
        status = self.jobs.get(name)
        if not status and self.site == giver:
            self.jobs[name] = "active"
            return {"Post": "Pip the carrier pigeon drops a sealed letter. His left wing is splinted.",
                    "Strike": "Moss: 'Find out why the ferry crew walked out. Discreetly.'",
                    "Salvage": "Siv: 'My apprentice left a lens in the salt vault. Without it I work blind.'",
                    "Hunt": "Fen: 'A wolf stalks the memorial path. We cannot bury our dead.'"}[name] + " " + objective
        if status != "active":
            return status or "Visit " + giver
        if name == "Post":
            if self.site != "Latchford":
                return objective
            self.flags.add("ally")
            msg = "Moss reads the letter. 'My son's alive!' Scout Nix joins you (+1 damage)."
        else:
            need = {"Strike": "ledger", "Hunt": "pelt", "Salvage": "Salt Cave/vault"}[name]
            if self.site != giver or need not in self.flags:
                return objective
            msg = "The memorial path is safe." if name == "Hunt" else "Siv fits the lens. Light fills the workshop."
            if name == "Strike":
                if choice not in ("expose", "hide"):
                    return "Moss offers 15g to hide his fraud. Expose or hide?"
                if choice == "hide":
                    self.jobs[name] = "failed"
                    return "The strike continues. You pocket the bribe." + self.reward(15, 0)
                self.flags.add("honest")
                msg = "The crew reopens the ferry. Merchants cut every price by 1g."
        self.jobs[name] = "done"
        return msg + self.reward(gold, xp)
