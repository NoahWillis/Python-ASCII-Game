"""Versioned campaign snapshots. The world is rebuilt from seed + event flags."""
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from campaign import Game, initialize, JOBS
from character import player
from items import Items, HEALING
from saving import load_character
from vale import DEPTHS
from depths import floor

SAVE = Path("saves/vale.json")
FIELDS = ("name", "char_class", "char_race", "level", "experience", "stat_points", "stats",
          "prof_skills", "languages", "hit_points", "mana_points", "player_x", "player_y")


def snapshot(game):
    if game.fight:
        raise ValueError("Finish combat before saving.")
    p = game.p
    return dict(version=3, layout=game.world.layout, seed=game.world.seed, hero={k: getattr(p, k) for k in FIELDS},
                inventory=[vars(i) for i in p.inventory], equipment=[vars(i) for i in p.equipment],
                defeated=sorted(game.world.defeated), turn=game.turn, inside=game.inside,
                explored={site: sorted(points) for site, points in game.explored.items()},
                patrols=sorted(game.world.patrols.items()),
                stage=game.stage, jobs=game.jobs, flags=sorted(game.flags), room=game.room,
                seen=sorted(game.seen), camps=sorted(game.camps), random=game.rng.getstate())


def save(game, path=SAVE):
    payload = json.dumps(snapshot(game), sort_keys=True)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf8") as out:
        temp = Path(out.name)
    try:
        temp.write_text(json.dumps([digest, payload]), encoding="utf8")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def unpack(data):
    item = Items(data["name"], data["type"], data["max_stack"], data["equipment_slot"],
                 data["armor_class"], data["hitDie"])
    item.set_current_stack(data["current_stack"])
    return item


def restore(hero, bag, worn, seed, layout=2):
    p = player(hero["name"], hero["char_class"], hero["char_race"], int(hero["level"]))
    g = Game(p, seed, layout)
    for key in FIELDS:
        if key in hero:
            setattr(p, key, hero[key])
    if not isinstance(p.name, str) or p.level < 1 or not isinstance(p.stats, dict):
        raise ValueError("Invalid character")
    if type(p.stat_points) is not int or not 0 <= p.stat_points <= 2*(p.level-1):
        raise ValueError("Invalid stat points")
    for name, skill in p.skills.items():
        skill["proficient"] = name in p.prof_skills
    if bag is not None:
        for item in bag:
            if item.type == "consumable" and item.name not in HEALING:
                raise ValueError("Unrecognized consumable")
        p.restore_inventory(bag)
    if worn is not None:
        p.equipment.clear()
        p.equipped_slots = dict.fromkeys(p.equipped_slots)
        for item in worn:
            if item.equipment_slot in p.equipped_slots:
                p.add_equipment(item)
            else:
                p.add_item(item)
    initialize(p)
    p.hit_points = min(p.max_hit_points, max(1, p.hit_points))
    return g


def load(path=SAVE):
    digest, payload = json.loads(path.read_text(encoding="utf8"))
    if hashlib.sha256(payload.encode()).hexdigest() != digest:
        raise ValueError("Damaged save")
    data = json.loads(payload)
    if data["version"] == 1:
        layout = 1
    elif data["version"] in (2, 3) and data["layout"] in (1, 2) and "stat_points" in data["hero"]:
        layout = data["layout"]
    else:
        raise ValueError("Unknown save version")
    g = restore(data["hero"], list(map(unpack, data["inventory"])),
                list(map(unpack, data["equipment"])), data["seed"], layout)
    g.flags, g.seen = set(data["flags"]), set(data["seen"])
    g.world.defeated = {tuple(pos) for pos in data.get("defeated", [])}
    if any(len(pos) != 2 or any(type(v) is not int for v in pos) for pos in g.world.defeated):
        raise ValueError("Invalid encounter location")
    if data["version"] == 3:
        g.turn = data["turn"]
        if type(g.turn) is not int or g.turn < 0:
            raise ValueError("Invalid clock")
        for origin, destination in data["patrols"]:
            home, pos = tuple(origin), tuple(destination)
            if (len(home) != 2 or len(pos) != 2 or any(type(n) is not int for n in home+pos)
                    or home in g.world.defeated or not g.world.spawn_at(home)
                    or not g.world.patrol_tile(home, pos) or pos == g.pos):
                raise ValueError("Invalid patrol")
            g.world.set_patrol(home, pos)
        for site, points in data["explored"].items():
            if site not in DEPTHS:
                raise ValueError("Unknown dungeon")
            dungeon = floor(g.world.seed, site)
            g.explored[site] = {tuple(pos) for pos in points}
            if not g.explored[site] <= dungeon.tiles | dungeon.walls:
                raise ValueError("Invalid dungeon map")
    if g.world.enemy_at(*g.pos):
        # An older save may already be standing on a newly populated tile.
        g.world.defeated.add(g.pos)
    g.camps = {tuple(pos) for pos in data.get("camps", [])}
    if any(len(pos) != 2 or any(type(v) is not int for v in pos)
           or g.world.tile(*pos).id != "!" for pos in g.camps):
        raise ValueError("Invalid camp")
    g.jobs, g.stage = data["jobs"], data["stage"]
    if data["room"] is not None:
        if g.site not in DEPTHS:
            raise ValueError("Missing dungeon")
        if data["version"] == 3:
            g.inside = tuple(data["inside"])
        else:
            g.inside = g.dungeon.centers[data["room"]]
        if (g.inside not in g.dungeon.tiles or g.locked(g.inside)
                or g.room != data["room"] or any(type(n) is not int for n in g.inside)):
            raise ValueError("Invalid dungeon position")
    if (g.stage not in range(8) or not g.seen <= g.world.sites.keys()
            or not g.jobs.keys() <= JOBS.keys() or g.world.tile(*g.pos).blocked):
        raise ValueError("Invalid location or journal")
    version, state, extra = data["random"]
    g.rng.setstate((version, tuple(state), extra))
    return g


def import_classic(path="character_save.txt"):
    old = load_character(path)
    if not old:
        raise ValueError("Missing classic character")
    hero = dict(name=old["Name"], char_class=old["Class"], char_race=old["Race"],
                level=int(old["Level"]), experience=int(old.get("Experience", 0)),
                hit_points=int(old["Hit Points"]), mana_points=int(old["Mana Points"]),
                stats=old["Stats"])
    for key in ("Prof Skills", "Languages"):
        if key in old:
            hero[key.lower().replace(" ", "_")] = old[key]
    return restore(hero, old.get("Inventory"), old.get("Equipment"), 12345)
