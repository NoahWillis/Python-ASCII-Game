"""Campaign interactions in the original Windows viewport and HUD."""
from contextlib import contextmanager, redirect_stdout
from io import StringIO
import random
import sys
import textwrap
import time

import map as ui
import cartography
import depths
import duel
from character import open_inventory, player, clear_screen
from archive import SAVE, load, import_classic, save
from campaign import Game, initialize, JOBS, SHOP, STORY
from vale import PLACES, DIRECTIONS, DEPTHS, TOWNS
from terminal import HOSTS, MERCHANTS, dungeon_hint, journal_lines, stat_rows
from battle import max_mana


def write(x, y, message):
    ui.move_cursor(x, y)
    sys.stdout.write(message)


@contextmanager
def frame():
    """Send each finished screen in one write, including the blank areas."""
    with redirect_stdout(StringIO()) as buffer:
        yield
    sys.stdout.write(buffer.getvalue())
    ui.flush()


class Menu:
    def __init__(self, game=None):
        self.game = game

    def choose(self, title, options, detail="", cancel=True, *, heading=None):
        options = list(options)
        pane = ui.MAP_WIDTH if self.game else ui.VIEW_WIDTH
        width = min(64, pane-6)
        left = (pane-width)//2
        lines = []
        for line in detail.splitlines():
            lines.extend(textwrap.wrap(line, width) or [""])

        if heading:
            lines.append(heading.center(width))
        visible = min(10, len(options))
        space = ui.MAP_HEIGHT - visible - 6
        scroll = max(0, len(lines) - space)
        if scroll and len(options) > 1:
            # Show long introductory text before a decision, never hide options.
            self.notice(detail, title)
            lines, scroll = [], 0
        selected = offset = 0
        top = max(2, (ui.MAP_HEIGHT - min(space, len(lines)) - visible - 2)//2)
        first_option = top + min(space, len(lines)) + (2 if lines else 0)
        help_text = "Enter continue" if len(options) == 1 else "W/S select    Enter confirm"
        if scroll:
            help_text = "W/S scroll    " + help_text
        if cancel and len(options) > 1:
            help_text += "    Backspace return"

        def render(redraw):
            ui.hide_cursor()
            if redraw:
                if self.game:
                    sidebar(self.game)
                ui.draw_box(0, 0, pane, ui.MAP_HEIGHT, f" {title} ")
                ui.draw_status_bar(help_text)
            if scroll:
                write(2, ui.VIEW_HEIGHT-2, f"Lines {offset+1}-{offset+space} of {len(lines)}")
            for n, text in enumerate(lines[offset:offset+space]):
                write(left, top+n, text.ljust(width))
            if lines:
                write(left, first_option-1, ui.ANSI_GRAY + "\u2500" * width + ui.ANSI_RESET)
            start = max(0, selected-visible+1)
            for n, label in enumerate(options[start:start+visible]):
                line = label[:width].center(width)
                if n+start == selected:
                    line = "\033[47m\033[30m" + line + ui.ANSI_RESET
                write(left, first_option+n, line)

        redraw = True
        while True:
            with frame():
                render(redraw)
            redraw = False
            key = ui.get_key()
            if key in ("\r", "\n"):
                return options[selected]
            if cancel and key in ("\x08", "\x1b", "q"):
                return None
            if key in ("w", "s"):
                step = 1 if key == "s" else -1
                if scroll:
                    offset = min(scroll, max(0, offset+step))
                else:
                    selected = (selected+step) % len(options)

    def notice(self, message, title="The Hollow Bell"):
        self.choose(title, ["Continue"], message)


# Settings and creation have no active game or sidebar.
standalone = Menu()
choose = standalone.choose
notice = standalone.notice


def visit(g):
    menu = Menu(g)
    index = TOWNS.index(g.site)
    while True:
        fee = 0 if not index or "returned" in g.flags else 2
        action = menu.choose(
            g.site, ["Talk", "Jobs", "Buy", "Sell", f"Rest ({fee}g)", "Leave"],
            f"{PLACES[g.site][3]}\n\n{HOSTS[g.site]}  /  {MERCHANTS[index]}",
        )
        if not action or action == "Leave":
            return
        if action == "Talk":
            msg = g.talk()
            if g.stage == 6 and index == 2:
                answer = menu.choose("The final toll", ["Return", "Bind"], msg)
                if not answer:
                    continue
                msg = g.talk(answer.lower())
            speaker = HOSTS[g.site].split(",")[0]
            menu.notice(msg.removeprefix(speaker + ": "), HOSTS[g.site])
        elif action == "Jobs":
            jobs = {f"{name} [{g.jobs.get(name, 'new')}]": name for name, job in JOBS.items()
                    if job[0] == g.site or (name == "Post" and index == 1 and name in g.jobs)}
            name = jobs.get(menu.choose("Local jobs", jobs))
            if name:
                msg = g.job(name)
                if msg.endswith("hide?"):
                    answer = menu.choose("Two ledgers", ["Expose", "Hide"], msg)
                    if not answer:
                        continue
                    msg = g.job(name, answer.lower())
                menu.notice(msg, name)
        elif action == "Buy":
            offers = {}
            for name in g.stock():
                item = SHOP[name][1]
                stat = item.summary()
                offers[f"{name}  {stat}  {g.price(name)}g"] = name
            name = offers.get(menu.choose(MERCHANTS[index], offers, f"Purse: {g.gold}g"))
            if name:
                menu.notice(g.buy(name))
        elif action == "Sell":
            offers = {f"{n+1}. {i.label()} / {SHOP.get(i.name, (4,))[0]//2}g each": i
                      for n, i in enumerate(g.p.inventory) if i.type in ("weapon", "equipment", "consumable")}
            if offers:
                item = offers.get(menu.choose("Sell from pack", offers))
                if item:
                    menu.notice(g.sell(item))
            else:
                menu.notice("Nothing to sell.")
        else:
            menu.notice(g.rest())


def effect(enabled, frames):
    if enabled:
        for step in frames:
            write(2, ui.VIEW_HEIGHT-2, step.ljust(ui.VIEW_WIDTH-4))
            ui.flush()
            time.sleep(.045)


def combat(g, enabled):
    b = g.fight
    changes = (0, 0)
    selected = 0
    error = ""
    while not b.outcome:
        with frame():
            sidebar(g)
            duel.draw_turn(b, selected, error, changes)
        key = ui.get_key()
        if key in DIRECTIONS:
            if key in ("a", "d"):
                selected = (selected+3) % 6
            else:
                selected = selected//3*3 + (selected + DIRECTIONS[key][1]) % 3
            continue
        if key == "?":
            Menu(g).notice("\n".join(b.log), "Round details")
            continue
        if key in ("1", "2", "3", "4", "5", "6"):
            selected = int(key)-1
        elif key not in ("\r", "\n"):
            continue
        before = g.p.hit_points, b.hp
        error = b.round(duel.ACTIONS[selected]) or ""
        if not error:
            changes = (max(0, g.p.hit_points)-before[0], max(0, b.hp)-before[1])
            effect(enabled, ["*", "* ~", "* ~ *"] if selected == 3 else ["-", "--", "-->"])
            selected = 0
    with frame():
        duel.result(g, changes)
        sidebar(g)
    ui.get_key()


def allocate(g):
    menu = Menu(g)
    p = g.p
    while True:
        choices = {}
        for stat, score, mod, effect in stat_rows(p, "\u2192"):
            value = p.stats[stat]
            blocks = max(0, min(8, round(value*8/20)))
            bar = "\u2588"*blocks + "\u2591"*(8-blocks)
            effect = effect.replace("AC / hit", "AC/Hit")
            choices[f"{stat.title():12} {bar} {score:6} {mod:6} {effect:6}"] = stat
        unit = "point" if p.stat_points == 1 else "points"
        label = menu.choose(f"Level {p.level}  /  {p.stat_points} {unit}", choices,
                            heading=f"{'Ability':12} {'Base':8} {'Score':6} {'Mod':6} {'Effect':6}")
        if not label or not p.stat_points:
            return
        stat = choices[label]
        value = p.stats[stat]
        if menu.choose("Spend one point", ["Apply", "Cancel"],
                       f"{stat.title()}   {value} -> {value+1}") == "Apply":
            p.increase_stat(stat)
            if not p.stat_points:
                return


def sidebar(g):
    ui.draw_hud(g.p, status=False, mana_max=max_mana(g.p))
    place = g.site or ("Camp" if g.pos in g.camps else "Wilderness")
    objective = STORY[g.stage][1] if g.stage < len(STORY) else "The Hollow Bell - complete"
    write(ui.MAP_WIDTH+2, 9, (g.clock + ("  *Torch" if g.torch else ""))[:28])
    write(ui.MAP_WIDTH+2, 12, f"Gold {g.gold}"[:28])
    location = f"{g.room.title()} {g.inside}" if g.room else f"{place} {g.pos}"
    info = [location, f"Seed {g.world.seed}"]
    if g.stage < len(STORY):
        target = STORY[g.stage][0]
        x, y = g.world.sites[target]
        dx, dy = x-g.pos[0], y-g.pos[1]
        bearing = " ".join(f"{positive if dist > 0 else negative}{abs(dist)}"
                           for dist, positive, negative in ((dy, "S", "N"), (dx, "E", "W")) if dist)
        if ui.MAP_HEIGHT >= 23:
            info.append("")
        elif ui.MAP_HEIGHT == 20:
            info.pop()  # Seed is always available in the journal.
        info.append(f"{target}  {bearing}" if bearing else "Current objective")
    info.extend(textwrap.wrap(objective, 28))
    for n, line in enumerate(info[:ui.MAP_HEIGHT-16]):
        write(ui.MAP_WIDTH+2, 15+n, line[:28])


def draw(g, message="", enabled=True):
    sidebar(g)
    ui.draw_map_border()
    if g.room:
        write(2, 0, f" {g.site}  /  {g.room.title()} ")
        controls = "WASD | Enter | R search | X exit | I pack | . wait | ? help | Q save/quit"
        message = message or dungeon_hint(g)
    else:
        controls = "WASD | Enter | I pack | L stats | J log | T travel | . wait | ? | Q quit"
    for row, line in enumerate(cartography.rows(g.world, g.pos, ui.MAP_INNER_WIDTH,
                                                ui.MAP_INNER_HEIGHT, game=g, animate=enabled)):
        write(1, row+1, line)
    ui.draw_status_bar(controls[:ui.VIEW_WIDTH-4])
    if not g.room and not message:
        message = g.adjacent_enemy()
    if not message and g.pos in g.camps:
        message = "Campfire [Enter]  +HP  +MP"
    if not message and g.site:
        message = PLACES[g.site][3]
        if len(message) > ui.VIEW_WIDTH-4:
            message = message.partition(". ")[0].rstrip(".") + "."
    write(2, ui.VIEW_HEIGHT-2, textwrap.shorten(message, ui.VIEW_WIDTH-4, placeholder="..."))


def play(g, enabled):
    menu = Menu(g)
    clear_screen()
    ui.hide_cursor()
    message = ""
    try:
        while True:
            with frame():
                draw(g, message, enabled)
            message = ""
            key = ui.get_key()
            if key in DIRECTIONS:
                message = g.move(key)
                if message.startswith("Discovered"):
                    effect(enabled, [".", " * ", "<*>"])
            elif key in ("\r", "\n", "e"):
                if g.room == "riddle":
                    question = DEPTHS[g.site][2]
                    options = question.split(". ")[-1].rstrip("?").split(" or ")
                    word = menu.choose("The inscription", options, question)
                    if word:
                        message = g.solve(word.lower())
                elif g.site in TOWNS:
                    visit(g)
                else:
                    message = g.enter()
            elif key == ".":
                g.advance()
            elif key == "r" and g.room:
                message = g.search()
            elif key == "x" and g.room:
                message = g.leave()
            elif key == "l":
                allocate(g)
            elif key == "i":
                open_inventory(g.p, ui.VIEW_WIDTH, ui.VIEW_HEIGHT)
            elif key == "j":
                menu.notice("\n".join(journal_lines(g)), "Quest Journal")
            elif key == "t" and not g.room:
                site = menu.choose("Travel", g.destinations())
                if site:
                    effect(enabled, ["@ .", ". @ .", ". . @"])
                    g.travel(site)
            elif key == "?":
                legend = depths.LEGEND if g.room else cartography.LEGEND
                menu.notice(legend + "\n. wait 5 minutes | K save | M toggle effects\n"
                            "I equip an offhand torch for light. Outdoors, T revisits a site.",
                            "Map legend")
            elif key == "m":
                enabled = not enabled
                message = f"Animations {'on' if enabled else 'off'}"
            elif key in ("q", "k"):
                try:
                    save(g)
                    if key == "q":
                        return
                    message = "Campaign saved."
                except OSError as exc:
                    menu.notice(str(exc), "Save failed")
            if g.fight:
                combat(g, enabled)
                message = ""
    finally:
        ui.show_cursor()
        ui.flush()


def launch(new, enabled):
    if not new:
        option = choose("Load Game", ["The Hollow Bell", "Import character_save.txt"])
        if not option:
            return
        if option == "The Hollow Bell":
            try:
                game = load()
            except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError, RecursionError) as exc:
                notice(str(exc), "Cannot load campaign")
                return
            play(game, enabled)
            return
    if SAVE.exists() and choose("Campaign slot", ["Cancel", "Continue"], "Saving this adventure will replace the campaign slot.") != "Continue":
        return
    if new:
        p = player.create_new_game(player, ui.VIEW_WIDTH, ui.VIEW_HEIGHT, enabled)
        initialize(p)
        p.hit_points = p.max_hit_points
        game = Game(p, random.randrange(10**9))
    else:
        try:
            game = import_classic()
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError) as exc:
            notice(str(exc), "Cannot import character")
            return
    notice("At midnight a bell rings underwater. You try to scream. Your voice answers from the tower.\n"
           "Press Enter in Reedwick and talk to Fen. J opens your journal.")
    play(game, enabled)
