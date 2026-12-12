"""Display-only tiles for the Windows campaign map. World IDs stay ASCII."""
from dataclasses import dataclass
from functools import lru_cache
from math import hypot

import tile
from vale import PLACES, HOSTILES


@dataclass(frozen=True)
class Ink:
    glyph: str
    foreground: str
    background: str
    texture: str = ""

    def style(self):
        def rgb(color):
            return ";".join(str(channel) for channel in bytes.fromhex(color))
        return f"\033[38;2;{rgb(self.foreground)};48;2;{rgb(self.background)}m"


# Subdued ground colors keep roads, destinations and the player easy to pick out.
PALETTE = {
    ".": Ink("·", "799e66", "203323", " ·  ˙   "),
    "t": Ink(tile.forest.id, "67ba80", "102b23", "♣ ·♣ ♣  "),
    "'": Ink("·", "a7bfcf", "283846", "  · *  ·"),
    ":": Ink("∿", "c89d58", "423321", "· ∿  ·  "),
    ",": Ink("″", "70b6a3", "193739", "″ · ″  ·"),
    "^": Ink("X", "b8bac4", "303441"),
    "X": Ink("X", "b8bac4", "303441"),
    "!": Ink("!", "ffd381", "843e21"),
    "~": Ink(tile.water.id, "72d4ff", "103e61"),
    "=": Ink("─", "f1c279", "48361f"),
    "+": Ink("═", "ffdf92", "154065"),
    "V": Ink(tile.village.id, "ffe89a", "694625"),
    "T": Ink("▤", "ffe89a", "694625"),
    "H": Ink("♜", "ffe89a", "694625"),
    "F": Ink("F", "94eaff", "154065"),
    "*": Ink("✦", "fff2b6", "51411e"),
    "C": Ink("∩", "f5bdff", "50305d"),
    "R": Ink("╥", "f5bdff", "50305d"),
    "D": Ink("♦", "f5bdff", "50305d"),
    "enemy": Ink("\u263b", "ffad93", "651c28"),
    "@": Ink("@", "ffffff", "ab343a"),
}
PALETTE.update({
    "stone": Ink("\u2593", "81879b", "222331"),
    "floor": Ink("\u00b7", "777489", "252330"),
    "stairs": Ink("<", "92d9ff", "1c4563"),
    "lock": Ink("+", "ffaf67", "673820"),
    "treasure": Ink("$", "ffe673", "584218"),
    "riddle": Ink("?", "e6bbff", "523365"),
    "memory": Ink(" ", "505361", "14141c"),
    "hidden": Ink(" ", "000000", "000000"),
})
DUNGEON_STYLE = {"#": "stone", ".": "floor", "<": "stairs", "+": "lock",
                 "E": "enemy", "B": "enemy", "^": "enemy", "?": "riddle",
                 "k": "treasure", "$": "treasure"}
STYLES = {key: ink.style() for key, ink in PALETTE.items()}
LEGEND = (
    "\u263bB Bandit    \u263bW Wolf    \u263bS Spider    Step onto a foe to fight.\n"
    "@ You     ─ │ Road     ═ Bridge\n"
    "♣ Forest    · Grass    ″ Marsh    ∿ Dunes    * Frost\n"
    "X Wall    \u2248 River    ! Campfire (Enter to rest)\n\n"
    "⌂ Village    ▤ Town    ♜ City    F Ferry    ✦ Cairn\n"
    "∩ Cave       ╥ Ruins   ♦ Spire"
)

# North, east, south and west contribute one bit each.
ROAD_GLYPHS = "·│─└││┌├─┘─┴┐┤┬┼"
ROUTES = {"=", "+"} | {data[0] for data in PLACES.values()}


def road_mask(world, x, y):
    return sum(bit for bit, dx, dy in ((1, 0, -1), (2, 1, 0), (4, 0, 1), (8, -1, 0))
               if world.tile(x+dx, y+dy).id in ROUTES)


def cell(world, x, y, player):
    enemy = world.enemy_at(x, y)
    if enemy and (x, y) != player:
        return "enemy", PALETTE["enemy"].glyph + HOSTILES[enemy]
    key = world.tile(x, y).id
    ink = PALETTE[key]
    glyph = ink.glyph
    tail = " "
    if key in ("X", "^"):
        # Outline solid rock with the classic X border, leave its core dark.
        if all(world.tile(x+dx, y+dy).blocked for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))):
            glyph = " "
        elif world.tile(x+1, y).id in ("X", "^"):
            tail = "X"
    elif key in ROUTES:
        mask = road_mask(world, x, y)
        if key == "=":
            glyph = ROAD_GLYPHS[mask]
        if key == "+":
            glyph = "═" if mask & 10 else "║"
        if mask & 2:
            tail = "═" if key == "+" else "─"
    elif ink.texture:
        # Texture is anchored to world coordinates, independent of the game RNG.
        index = hash((world.seed, x, y))
        glyph = ink.texture[index % len(ink.texture)]
    if (x, y) == player:
        key, glyph = "@", "@"
    return key, glyph + tail


@lru_cache(maxsize=256)
def lit_style(key, warmth):
    """Blend terrain toward amber near a flame and blue at the edge of sight."""
    if warmth is None or key in ("hidden", "memory", "@"):
        return STYLES[key]
    ink = PALETTE[key]

    def blend(color, target, amount):
        return bytes(round(a*(1-amount) + b*amount) for a, b in
                     zip(bytes.fromhex(color), bytes.fromhex(target))).hex()

    if warmth > 0:
        fg = blend(ink.foreground, "ffdf92", warmth*.075)
        bg = blend(ink.background, "ff8a1e", warmth*.085)
    else:
        fg = blend(ink.foreground, "849bda", .25)
        bg = blend(ink.background, "0a1030", .45)
    return Ink("", fg, bg).style()


def rows(world, player, width, height, *, game=None, plain=False, animate=True):
    """Shared camera and light mask for both terminal layouts."""
    indoors = game is not None and game.inside is not None
    if indoors:
        player = game.inside
    visible = game.visibility() if game else None
    memory = game.explored[game.site] if indoors else set()
    torch = game and game.torch and visible is not None
    flicker = (game.turn % 3)*.18 if torch and animate else 0
    cols = width if plain else width//2
    left, top = player[0]-cols//2, player[1]-height//2
    for y in range(top, top+height):
        line = []
        last = None
        for x in range(left, left+cols):
            pos = x, y
            if visible is not None and pos not in visible:
                if pos in memory:
                    key = "memory"
                    wall = pos in game.dungeon.walls
                    text = ("# " if plain else "\u2591\u2591") if wall else ". "
                else:
                    key, text = "hidden", "  "
            elif pos == player:
                key, text = "@", "@ "
            elif indoors:
                symbol = game.dungeon_symbol(pos)
                key = DUNGEON_STYLE[symbol]
                text = symbol+" "
                if not plain:
                    if key == "stone":
                        text = PALETTE[key].glyph*2
                    elif key == "floor":
                        text = PALETTE[key].glyph+" "
                    elif symbol in ("E", "B"):
                        text = PALETTE[key].glyph + symbol
            elif plain:
                enemy = world.enemy_at(x, y)
                text = HOSTILES[enemy] if enemy else world.tile(x, y).id.replace("^", "X")
            else:
                key, text = cell(world, x, y, player)
            if plain:
                line.append(text[0])
                continue
            warmth = None if visible is None else 0
            if torch and pos in visible:
                distance = hypot(x-player[0], y-player[1])
                warmth = max(0, round(6-distance*.65+flicker))
            style = lit_style(key, warmth)
            if style != last:
                line.append(style)
                last = style
            line.append(text)
        if not plain:
            line.extend(("\033[0m", " " * (width % 2)))
        yield "".join(line)
