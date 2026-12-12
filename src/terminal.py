"""Line-oriented interface. No ANSI, cursor positioning or shell clears required."""
import random
import shutil
import sys
import textwrap
import time

from archive import SAVE, load, save, import_classic
from battle import TRAITS, max_mana
from healthbar import HealthBar
import cartography
import depths
from campaign import Game, initialize, STORY, JOBS, SHOP
from character import classes, races, player, roll_stats, point_buy
from vale import TOWNS, DIRECTIONS, DEPTHS, PLACES, LEGEND

HOSTS = {"Reedwick": "Fen, reed innkeeper", "Latchford": "Captain Moss, toll guard",
         "Highglass": "Siv, glasswright"}
MERCHANTS = ("Kit the peddler", "Orr the ferryman", "Vera the smith")


def dungeon_hint(g):
    if g.inside == g.dungeon.centers["gate"]:
        return "< Stairs  |  Enter to return"
    if g.room == "riddle":
        return "Seal open" if g.site+"/riddle" in g.flags else "? Inscription  |  Enter to read"
    if g.room == "key":
        if g.site+"/key" not in g.flags:
            return "k  Step onto the brass key."
        if g.site+"/secret" not in g.flags:
            return "A loose hook. R to search."
    if g.room == "vault" and g.site+"/vault" not in g.flags:
        return "$  Step onto the chest to collect its contents."
    for key, (dx, dy) in DIRECTIONS.items():
        pos = g.inside[0]+dx, g.inside[1]+dy
        enemy = g.room_enemy(g.dungeon.features.get(pos))
        if enemy:
            return f"[{key.upper()}] Fight {enemy}"
        if g.locked(pos):
            return "+  Locked passage. Walk toward it for a clue."
    return f"{g.site}  /  {g.room.title()}  |  ? legend"


def say(message):
    if message:
        for line in message.splitlines():
            print(textwrap.fill(line, width=max(20, min(76, shutil.get_terminal_size().columns-1))))


def ask(prompt="> "):
    return input(prompt).strip().lower()


def pick(options, prompt="Choose"):
    options = list(options)
    for index, label in enumerate(options, 1):
        say(f"{index}. {label}")
    answer = ask(prompt + " [number, Enter cancels] ")
    if answer.isdecimal() and len(answer) <= 4 and 1 <= int(answer) <= len(options):
        return options[int(answer)-1]


def create():
    name = input("Name [Rowan] ").strip()[:24] or "Rowan"
    c = pick(classes, "Class") or "Fighter"
    say(classes[c]["description"])
    race = pick(races, "Ancestry") or "Human"
    say(races[race]["description"])
    p = player(name, c, race, 1)
    if "choice" in p.bonus_stats:
        stat = pick(p.stats, "Extra ancestry bonus [default dexterity]") or "dexterity"
        p.stats[stat] += p.bonus_stats["choice"]
    say("Assign in this order: " + ", ".join(p.stats) + f". Racial bonuses {p.stats}.")
    method = ask("Roll / point buy / standard [Enter] ")
    if method.startswith("p"):
        budget, _, costs = point_buy()
        say("Scores 8-15 cost 0,1,2,3,4,5,7,9. Spend up to 27 points.")
        pool = None
    else:
        pool = roll_stats() if method.startswith("r") else [15, 14, 13, 12, 10, 8]
        say(f"Arrange {pool} in any order.")
    while True:
        raw = ask("Six scores separated by spaces [Enter auto] ")
        if not raw:
            scores = sorted(pool or [15, 14, 13, 12, 10, 8], reverse=True)
            if p.mana_points >= 6:
                scores[0], scores[3] = scores[3], scores[0]
            break
        try:
            scores = list(map(int, raw.split()))
            if pool and sorted(scores) == sorted(pool):
                break
            if not pool and len(scores) == 6 and sum(costs[s] for s in scores) <= budget:
                break
        except (KeyError, ValueError):
            pass
        say("Invalid allocation. Try again.")
    for stat, score in zip(p.stats, scores):
        p.stats[stat] += score
    initialize(p)
    p.hit_points = p.max_hit_points
    while True:
        try:
            seed = int(ask("World seed [random] ") or random.randrange(10**9))
            return Game(p, seed)
        except ValueError:
            say("Enter a whole number.")


def stat_rows(p, arrow='>'):
    effects = {"strength": "Strike", "dexterity": "AC / hit", "constitution": "HP",
               "intelligence": "Spark", "wisdom": "Spark", "charisma": "Spark"}
    for stat, effect in effects.items():
        score = p.stats[stat]
        mod = (score-10)//2
        value = f"{score}{arrow}{score+1}" if p.stat_points else str(score)
        bonus = f"{mod:+}{arrow}{(score-9)//2:+}" if p.stat_points else f"{mod:+}"
        yield stat, value, bonus, effect


def allocate(p):
    while True:
        say(f"Level {p.level} | {p.stat_points} points | score / modifier")
        choices = {f"{stat.title():14} {value:7} {bonus:8} {effect}": stat
                   for stat, value, bonus, effect in stat_rows(p)}
        label = pick(choices, "Stat")
        if not label or not p.stat_points:
            return
        stat = choices[label]
        if ask(f"+1 {stat}? [y/N] ") == "y":
            p.increase_stat(stat)
            if not p.stat_points:
                return


def status(g):
    p = g.p
    say(f"{p.name} L{p.level} {p.char_class} | HP {p.hit_points}/{p.max_hit_points} "
        f"MP {p.mana_points}/{max_mana(p)} AC {p.armor_class} | {g.gold}g XP {p.experience}/{100*p.level} | [l] stats +{p.stat_points}")


def journal_lines(g):
    if g.stage < len(STORY):
        place, objective = STORY[g.stage]
        yield f"THE HOLLOW BELL [{g.stage+1}/7] {place} {g.world.sites[place]} - {objective}"
    else:
        yield "THE HOLLOW BELL complete - voices " + ("returned" if "returned" in g.flags else "bound")
    for name, (giver, objective, gold, xp) in JOBS.items():
        state = g.jobs.get(name, "available at " + giver)
        yield f"{name} [{state}] {objective} ({gold}g, {xp} XP)"
    yield "Evidence and allies: " + ", ".join(sorted(f for f in g.flags if "/" not in f))
    yield f"Seed {g.world.seed} | x east, y south | + visited"
    sites = [f"{'+' if name in g.seen else '-'} {name} {pos}" for name, pos in g.world.sites.items()]
    for index in range(0, len(sites), 2):
        yield "   ".join(sites[index:index+2])


def journal(g):
    for line in journal_lines(g):
        say(line)


def view(g):
    status(g)
    say(g.clock + ("  |  Torch" if g.torch else ""))
    width, height = shutil.get_terminal_size()
    w, h = min(54, max(10, width-2)), min(17, max(3, height-10))
    print("\n".join(cartography.rows(g.world, g.pos, w, h, game=g, plain=True)))
    if g.room:
        say(dungeon_hint(g))
        if g.room == "riddle" and g.site+"/riddle" not in g.flags:
            say(DEPTHS[g.site][2] + " Type answer.")
        say("wasd move | . wait | e stairs | x leave | ? legend")
        return
    label = g.site or ("Campfire" if g.pos in g.camps else "Wilderness")
    say(f"{g.pos} {label}" + ("  [e] enter" if g.site or g.pos in g.camps else ""))
    if g.site:
        say(PLACES[g.site][3])
    say(g.adjacent_enemy())
    say("wasd move | . wait | e enter | j journal | i pack | t travel | ? help | q save & quit")


def pack(g):
    p = g.p
    say(f"{p.char_race} {p.stats} / " + ", ".join(p.prof_skills))
    items = p.equipment + p.inventory
    for n, item in enumerate(items, 1):
        if item.type == "currency":
            detail = f"{item.name} x{item.current_stack}"
        else:
            detail = " | ".join(item.details(p)).replace("  |  Enter to unequip", "")
        say(f"{n} {'*' if item in p.equipment else '-'} {detail}")
    raw = ask("Use/equip/unequip (*) by number [Enter back] ")
    if raw.isdecimal() and len(raw) <= 4 and 1 <= int(raw) <= len(items):
        say(g.use(items[int(raw)-1]))


def town(g):
    index = TOWNS.index(g.site)
    while True:
        status(g)
        say(f"[{g.site}] {HOSTS[g.site]} | {MERCHANTS[index]}")
        fee = 0 if index == 0 or "returned" in g.flags else 2
        cmd = ask(f"talk / jobs / buy / sell / rest {fee}g / Enter back > ")
        if cmd in ("", "x", "q"):
            return
        if cmd == "talk":
            say(g.talk())
            if g.stage == 6 and index == 2:
                say(g.talk(ask("return / bind > ")))
        elif cmd == "jobs":
            choices = {f"{name} [{g.jobs.get(name, 'new')}]": name for name, job in JOBS.items()
                       if job[0] == g.site or (name == "Post" and index == 1 and name in g.jobs)}
            name = choices.get(pick(choices))
            if name:
                msg = g.job(name)
                say(msg)
                if msg.endswith("hide?"):
                    say(g.job(name, ask("expose / hide > ")))
        elif cmd == "rest":
            say(g.rest())
        elif cmd == "buy":
            stock = {}
            for name in g.stock():
                item = SHOP[name][1]
                detail = item.summary()
                stock[f"{name} {detail} / {g.price(name)}g"] = name
            selected = pick(stock)
            if selected:
                say(g.buy(stock[selected]))
        elif cmd == "sell":
            offers = {f"{n} {i.label()} / {SHOP.get(i.name, (4,))[0]//2}g each": i
                      for n, i in enumerate(g.p.inventory) if i.type in ("weapon", "equipment", "consumable")}
            selected = pick(offers)
            if selected:
                say(g.sell(offers[selected]))
        else:
            say("Type a listed word.")


def animate(enabled, frames):
    if enabled and sys.stdout.isatty():
        for frame in frames:
            print("\r" + frame, end="", flush=True)
            time.sleep(.045)
        print()


def combat(g, enabled):
    b = g.fight
    while True:
        length = max(5, min(24, shutil.get_terminal_size().columns-18))
        for name, hp, total in [(g.p.name, g.p.hit_points, g.p.max_hit_points),
                                (b.name, b.hp, b.max_hp)]:
            print(f"{name[:12]:12} {HealthBar.meter(hp, total, length, plain=True)} {max(0,hp)}/{total}")
        if b.outcome:
            break
        say(f"R{b.turn} | MP {g.p.mana_points} | AC {g.p.armor_class} vs {b.foe['armor_class']}"
            + (" | CHARGE > GUARD" if b.charged else "") + (" | VENOM" if b.poison else "")
            + (" | -2 AC" if b.exposed else ""))
        if b.turn == 1:
            say(TRAITS[b.name])
        cmd = ask("a attack / b bash / g guard / m spark / p potion / f flee / ? details > ")
        if cmd == "?":
            say(" ".join(b.log))
            continue
        error = b.round(cmd)
        if error:
            say(error)
        else:
            animate(enabled, ["* ", "* ~ ", "* ~ *"] if cmd == "m" else [">", ">>", ">>!"])
    say(g.finish())


def play(g, enabled):
    journal(g)
    while True:
        view(g)
        cmd = ask()
        if cmd in ("q", "save"):
            try:
                save(g)
                say("Saved in " + str(SAVE))
                if cmd == "q":
                    return
            except OSError as exc:
                say(f"Save failed. Still playing. {exc}")
        elif cmd == "j":
            journal(g)
        elif cmd == "l":
            allocate(g.p)
        elif cmd == "i":
            pack(g)
        elif cmd == "?":
            say(depths.LEGEND if g.room else LEGEND)
            say(". waits five minutes. Equip a Torch in the offhand for more light.")
            say("Enter commands then press Enter. Chain moves like dddd. Follow roads for safe travel. "
                "Use t to revisit a discovery outside. x exits a dungeon. save writes a checkpoint. "
                "anim toggles effects. At towns use e then talk or jobs.")
        elif cmd == "anim":
            enabled = not enabled
            say(f"Animation {enabled}")
        elif cmd == ".":
            g.advance()
        elif cmd == "r" and g.room:
            say(g.search())
        elif cmd == "x" and g.room:
            say(g.leave())
        elif cmd == "e":
            if g.site in TOWNS:
                town(g)
            else:
                say(g.enter())
        elif cmd == "t" and not g.room:
            site = pick(g.destinations())
            if site:
                animate(enabled, ["@ .", ". @ .", ". . @"])
                g.travel(site)
        elif cmd and all(k in DIRECTIONS for k in cmd):
            for key in cmd[:50]:
                message = g.move(key)
                if message.startswith("Discovered"):
                    animate(enabled, [" . ", " * ", "<*>"])
                say(message)
                if message or g.fight or (not g.room and g.adjacent_enemy()):
                    break
        elif g.room == "riddle":
            say(g.solve(cmd))
        else:
            say("Type ? for controls.")
        if g.fight:
            combat(g, enabled)


def main():
    enabled = "--plain" not in sys.argv
    try:
        while True:
            print("\n       /\\       _       /\\\n  /\\  /  \\    /   \\    /  \\\n /  \\/    \\  /_____\\  /    \\\n               (o)\n       THE HOLLOW BELL")
            cmd = ask("new / load / import / anim / quit > ")
            if cmd in ("q", "quit"):
                return
            if cmd == "anim":
                enabled = not enabled
                say(f"Animation {enabled}")
                continue
            if cmd not in ("new", "load", "import"):
                continue
            if cmd != "load" and SAVE.exists() and ask("Saving this run will replace the campaign slot. Continue? [y/N] ") != "y":
                continue
            try:
                g = {"new": create, "load": load, "import": import_classic}[cmd]()
            except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError, RecursionError) as exc:
                say(f"Cannot open character or save. {exc}")
                continue
            if cmd != "load":
                animate(enabled, ["(o)", "((o))", "(((o)))"])
                say("At midnight the bell rings underwater. You try to scream. Your voice answers from the tower.")
            play(g, enabled)
    except (KeyboardInterrupt, EOFError):
        say("Session closed. Last checkpoint retained.")

