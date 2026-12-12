"""Combat screen drawn inside the map pane."""
import sys
import textwrap

import map as ui
from battle import TRAITS
from healthbar import HealthBar


PORTRAITS = {
    "Hero": (
        "    .---.    ",
        "    |===|  / ",
        "  /\\|_T_| /  ",
        " |+ | : |X   ",
        "  \\/ / \\     ",
    ),
    "Spider": (
        "   _   _   ",
        " /\\ ( ) /\\ ",
        "/ /\\oOo/\\ \\",
        " / / V \\ \\ ",
        "  /     \\  ",
    ),
    "Wolf": (
        " /\\     /\\ ",
        "/  '---'  \\",
        "\\ >     < /",
        " \\  (v)  / ",
        "  'v---v'  ",
    ),
    "Orc": (
        "   _____   ",
        " <( o o )> ",
        "  | ^^^ |  ",
        " /|v===v|\\ ",
        "(_/-----\\_)",
    ),
    "Skeleton": (
        "   .---.   ",
        "  ( O O )  ",
        "   |###|   ",
        "  /-===-\\  ",
        " /  =|=  \\ ",
    ),
    "Witch": (
        "     /\\_   ",
        "   _/  \\   ",
        "  /_____\\  ",
        " * (o.o) * ",
        "  \\/___\\/  ",
    ),
    "Bandit": (
        "   _____   ",
        "  /_____\\  ",
        "  | > < |  ",
        "  /#####\\  ",
        " /|___|\\   ",
    ),
    "Bandit Leader": (
        "   __,._   ",
        "  /____/\\  ",
        "  | - o |  ",
        " /|#####|\\ ",
        "/  \\___/  \\",
    ),
    "Bell Saint": (
        "   .-O-.   ",
        " ((_____)) ",
        " / |o o| \\ ",
        "/  | + |  \\",
        "===\\___/===",
    ),
}
ACTIONS = "abgmpf"
HINTS = (
    "Weapon strike",
    "+5 damage    -2 hit    -2 AC next turn",
    "+5 AC    half damage    cleanse    +1 MP",
    "2 MP    always hits",
    "+5 to 10 HP",
    "Escape check",
)


def write(x, y, text):
    ui.move_cursor(x, y)
    sys.stdout.write(text)


def draw_fighters(b, changes):
    pane = ui.MAP_WIDTH
    mid = pane // 2
    width = min(24, mid-6)
    y = max(1, (ui.MAP_HEIGHT-18)//2)
    p = b.p
    title = {"won": "VICTORY", "lost": "DEFEAT", "fled": "ESCAPED"}.get(b.outcome, f"Round {b.turn}")
    ui.draw_box(0, 0, pane, ui.MAP_HEIGHT, f" Battle  /  {title} ")
    for i, (name, art, hp, maximum, ac, color) in enumerate((
        (p.name, "Hero", p.hit_points, p.max_hit_points, p.armor_class, "green"),
        (b.name, b.name, b.hp, b.max_hp, b.foe["armor_class"], "red"),
    )):
        center = mid//2 + mid*i
        ink = HealthBar.colors[color]
        label = name[:width]
        write(center-len(label)//2, y, ink + label + ui.ANSI_RESET)
        write(center-(width+2)//2, y+1, HealthBar.meter(hp, maximum, width, color))
        stats = f"HP {max(0, hp)}/{maximum}  AC {ac}"
        write(center-len(stats)//2, y+2, stats)
        for n, line in enumerate(PORTRAITS[art]):
            write(center-len(line)//2, y+3+n, ink + line + ui.ANSI_RESET)
        delta = changes[i]
        if delta:
            change = f"{delta:+} HP"
            tint = HealthBar.colors["red" if delta < 0 else "green"]
            write(center-len(change)//2, y+8, tint + change + ui.ANSI_RESET)
    write(mid-1, y+5, "VS")
    return y+9


def draw_turn(b, selected, error, changes):
    y = draw_fighters(b, changes)
    width = ui.MAP_WIDTH
    effects = []
    if b.charged:
        effects.append("!! CHARGE > GUARD")
    if b.poison:
        effects.append("VENOM")
    if b.exposed:
        effects.append("-2 AC")
    if b.ally:
        effects.append("NIX +1")
    event = "   ".join(effects) or ("You first" if b.first else "Enemy first")
    write(1, y, "\033[93m" + event.center(width-2) + ui.ANSI_RESET)
    write(1, y+1, "─" * (width-2))
    count = sum(i.current_stack for i in b.p.inventory if i.name == "Health Potion")
    labels = ["Attack", "Bash", "Guard", "Spark", f"Potion x{count}", "Flee"]
    size = (width-6)//2
    for n, label in enumerate(labels):
        line = f"{n+1}  {label}".center(size)
        if n == selected:
            line = "\033[47m\033[30m" + line + ui.ANSI_RESET
        write(2+(size+2)*(n//3), y+2+n%3, line)
    hint = HINTS[selected]
    if selected == 1 and b.p.char_class == "Barbarian":
        hint = hint.replace("+5", "+7")
    write(1, y+6, hint.center(width-2))
    ui.draw_status_bar("WASD select   Enter act   1-6 quick action   ? details")
    write(2, ui.VIEW_HEIGHT-2, (error or TRAITS[b.name])[:ui.VIEW_WIDTH-4])


def result(g, changes):
    y = draw_fighters(g.fight, changes)
    message = g.finish()
    for n, line in enumerate(textwrap.wrap(message, ui.MAP_WIDTH-6)):
        write(1, y+n, line.center(ui.MAP_WIDTH-2))
    ui.draw_status_bar("Enter continue")

