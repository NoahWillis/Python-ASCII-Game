# Python ASCII Game | The Hollow Bell

A bell rings under the river. Your voice answers from a tower on the far bank.
Visit three settlements, recover the stolen notes and decide what the bell should do when the next flood comes.

## Run

Use Python 3.10 or newer from the project root. The game uses only the standard library.
Tested on Windows with Python 3.13.

```powershell
python src/start_main.py
```

On Windows, the existing play.bat launcher also works. It attempts to install Python if missing.
Use Windows Terminal at 100 columns by 36 rows or larger for the full artwork.
At 80 by 24 or larger, interactive Windows sessions use the original dragon menu,
character creation, bordered map, side HUD and three-column inventory.
Choose the window size before launching.

- Start Game creates a new hero and a seeded open world. W/S selects, Enter confirms, I shows race or class details.
- Choose 1 to roll, 2 for point buy or 3 for the standard array. Select a stat, then a value. Point buy starts at 8 and F accepts unspent points.
- Press Enter at Reedwick and choose Talk. Visit Jobs for a letter from Pip the carrier pigeon.
- Head to Salt Cave. Follow the gold road east and take the first northern spur. The journal gives exact coordinates. East increases x and south increases y.
- If a battle goes badly, return to Reedwick. Fen offers free healing. Defeat costs up to three gold and sends you back there. Cleared rooms stay cleared.

## Windows controls

| Key | Action |
| --- | --- |
| W A S D | Walk one tile outdoors or underground |
| . | Wait one turn (five game minutes) |
| Enter or E | Visit, investigate, descend or answer the inscription |
| W/S, Enter, Backspace | Select, confirm or return in panels |
| I | Inventory. Use WASD to browse, Enter to use or equip, I for stats and Backspace to close |
| L | Preview and spend level-up points. Enter selects, Apply confirms and Backspace leaves points unspent. |
| J | Journal, locations, discoveries and world seed |
| ? | Map legend and help |
| T | Travel between discovered sites while outside |
| R / X | Search a dungeon room / leave the dungeon |
| M | Toggle effects. Settings also controls the opening animation |
| K / Q | Save / save and return to the title |

In the Windows campaign, the red @ marks your position. Follow gold roads to
amber settlements and purple dungeon entrances. Blue rivers and X walls block
movement. Bridges cross water. The camera scrolls across chunks of 50 by 50 tiles in
all directions, including negative coordinates. Step on ! to remember a camp
for fast travel and press Enter to refill HP and MP. The sidebar tracks the
direction and distance to your main objective. Press ? for the symbol key. Dialogues replace the map while
the sidebar stays visible. Use W/S to scroll longer journal entries.

Hostile figures on red tiles mark bandits (B), wolves (W) and spiders (S).
The plain map uses the letters alone. Approach a marker to preview the enemy's
stats, then step onto it to fight or walk around it. Fleeing leaves the enemy
on the map. Victories persist across saves. Roads, camps and towns stay clear.

## Time and exploration

The HUD shows the day, time and light conditions. Each successful step or wait
advances five minutes. You can leave a menu open without spending turns. Resting
at an inn or camp advances eight hours. Every fourth turn outdoors, nearby enemies
try to move one tile in their territory. They avoid the player and safe routes.
Stepping into an enemy still initiates combat.

| Light | Hours | Sight in open terrain |
| --- | --- | --- |
| Dawn | 05:00-07:00 | 9 tiles |
| Day | 07:00-18:00 | Full viewport |
| Dusk | 18:00-20:00 | 9 tiles |
| Night | 20:00-05:00 | 4 tiles |

Underground, sight starts at four tiles all day. Equip the Torch in your offhand
with I and Enter to add five tiles of light and a warm glow. Darkvision adds two
tiles without a torch. Solid walls and locked doors stop the light. Plain mode
uses the same sight rules without color.

Caves, ruins and the spire keep their branching room layout. Walk through the
corridors with WASD. Dim tiles show where you have already explored. Step onto
E to fight the guardian, k for the key, $ for treasure or B for the boss. A +
marks a locked door. In the ? room, press Enter to read the puzzle. Search the
key room with R. Return to the < stairs and press Enter or use X to leave early.

## Equipment and combat

In the inventory, highlight a weapon or armor piece to compare it with your
current gear. DMG shows the weapon dice and AC shows the armor bonus. Potions,
rations and water stack up to 99 per slot. Using or selling consumes one unit.
Loading an older campaign combines duplicate consumables automatically.

In battle use WASD and Enter or press 1 through 6 to act immediately.
The portraits show health, armor and each round's HP changes. Press ? for the
rolls and combat log. Guard recovers one MP and counters charged attacks.
Bash trades accuracy and defense for damage. Spark spends two MP and bypasses armor.
A natural 20 rolls extra damage. A torch in the offhand or darkvision helps against traps.
A bow in the offhand takes priority over the main weapon. Only gold is spent at shops.
XP thresholds increase by 100 each level. Leveling restores health and mana
and awards two points. Each point adds one to an ability. The L screen previews
modifier changes. Strikes use the higher of Strength and Dexterity. Spark uses
the highest of Intelligence, Wisdom and Charisma. Dexterity affects armor and
initiative. Each positive Constitution modifier adds one maximum HP.

## Plain mode

```powershell
python src/start_main.py --plain
```

Small windows, redirected streams and non-Windows terminals use this layout automatically.
Enter commands followed by Enter. Use new, load, import or quit. New accepts a numeric seed.
Use wasd or a sequence such as dddd, e to enter, j for objectives, i for items, l for stat points,
t for travel, ? for help, r to search, x to exit a dungeon, anim to toggle effects,
save for a checkpoint and q to save and quit to the menu. Type the answer to a riddle.
Use the displayed words in town and single letters during combat.

## Saves and compatibility

Both layouts share one campaign slot at saves/vale.json. Save outside combat.
Q writes the current state. Closing the window or interrupting the program can lose changes
since the last checkpoint. New and imported games prompt before starting if a slot exists.
Copy the file elsewhere before replacing a campaign you want to keep.

Load Game offers the campaign or an import from character_save.txt.
Import carries over the original hero, stats, XP, languages, proficiencies, inventory
and worn gear. The campaign starts in Reedwick at seed 12345 with recalculated armor
and maximum health. Old map coordinates and chunk edits stay in the original world.
Use python src/start_main.py --classic on Windows to play the original sandbox.
That mode uses the old files and writes to them when you quit.

Version 1 campaign saves keep their original story coordinates with new wilderness
outside the old valley. New games spread the eight story sites across multiple
chunks. Returning characters receive two points per past level above level one.
Versions 1 and 2 load at 08:00 on day one. An older dungeon save resumes at the
center of its saved room. The next save writes version 3 with the clock, patrol
locations, explored dungeon tiles and exact position, including mid-corridor saves.

Campaign saves use a versioned JSON snapshot, a checksum and a temporary file replaced on success.
The map and corridors regenerate from the seed. Discovery, quest flags, cleared rooms,
current room, pending objectives and encounter RNG state persist. A damaged file
is reported at load. Restore your copy if one is available.

## Tests and content

```powershell
python -m unittest discover -v
```

- src/cartography.py renders the shared viewport, torchlight and fog in both layouts.
- src/depths.py carves the room graph into connected tiles and calculates sight lines.
- src/vale.py contains PLACES, OPEN_SITES, DEPTHS, biome generation and the room graph.
  Keep site coordinates distinct and inside the road span. Run the route tests after changes.
- src/campaign.py contains STORY, JOBS, SHOP and the transitions that grant rewards.
  For a new job, define its giver, objective and reward, then handle its completion flag in Game.job.
- src/healthbar.py draws the shared meters. src/duel.py contains Windows combat portraits and actions.
- src/npcs.py supplies enemy statistics. Register special behavior and hints in src/battle.py.
  src/character.py and src/items.py own player and equipment data.
- src/start_main.py and src/map.py retain the original menu and HUD. src/panels.py adds Windows
  interactions. src/terminal.py supplies plain controls and shared journal text.
- src/archive.py handles imports and snapshots. Version or migrate saves before changing
  persisted field names, site identities or the seed algorithm.

The campaign has eight authored sites, four side jobs, three seven-room
dungeons and two story endings. Dungeon corridors vary by seed and use the same set
of room functions. Nix assists attacks automatically. Settlements use interaction menus.
The original sandbox remains separate.

## Continuation prompt

Extend The Hollow Bell while keeping the existing Windows menu, inventory, creation and HUD.
Add a second dungeon layout to src/vale.py, give Nix a selectable support action in
src/battle.py and both interfaces, and add multiple campaign slots with migration from
src/archive.py versions 1 through 3. Preserve old seeds and add regression tests to test_campaign.py.
