# Tile colors
ANSI_RESET = "\033[0m"
ANSI_YELLOW = "\033[33m"
ANSI_GREEN = "\033[32m"
ANSI_DARK_GREEN = "\033[38;5;22m"
ANSI_BLUE = "\033[34m"
ANSI_RED = "\033[31m"
ANSI_WHITE = "\033[97m"
ANSI_MAGENTA = "\033[35m"
ANSI_CYAN = "\033[36m"
ANSI_ORANGE = "\033[38;5;208m"
ANSI_GRAY = "\033[90m"

# Background colors
ANSI_BG_GREEN = "\033[42m"
ANSI_BG_DARK_GREEN = "\033[48;5;22m"
ANSI_BG_BLUE = "\033[44m"
ANSI_BG_RED = "\033[41m"
ANSI_BG_WHITE = "\033[47m"
ANSI_BG_MAGENTA = "\033[45m"
ANSI_BG_CYAN = "\033[46m"
ANSI_BG_ORANGE = "\033[38;5;208m"
ANSI_BG_GRAY = "\033[48;5;235m"
ANSI_BG_YELLOW = "\033[43m"
ANSI_BG_DARK_YELLOW = "\033[48;5;136m"

class Tile:
   def __init__(self, symbol: str, color: str = '', bg_color: str = ''):
      self.id = symbol
      self.symbol = f"{bg_color}{color}{symbol}{ANSI_RESET}"


plains = Tile(" ", ANSI_GREEN, bg_color=ANSI_BG_GREEN)
forest = Tile("♣", ANSI_GREEN, bg_color=ANSI_BG_DARK_GREEN)
pines = Tile("Y", ANSI_GREEN, bg_color=ANSI_BG_GREEN)
mountain = Tile("▲", ANSI_WHITE, bg_color=ANSI_BG_GRAY)
water = Tile("≈", ANSI_CYAN, bg_color=ANSI_BG_BLUE)
village = Tile("⌂", ANSI_WHITE, bg_color=ANSI_BG_GRAY)
cave = Tile("▣", ANSI_WHITE)
dungeon = Tile("•", ANSI_MAGENTA)
ruins = Tile("♦", ANSI_MAGENTA)
city = Tile("C", ANSI_WHITE)
valley = Tile("▲", ANSI_WHITE)  
desert = Tile(" ", ANSI_YELLOW, bg_color=ANSI_BG_YELLOW)
snow = Tile(" ", ANSI_WHITE, bg_color=ANSI_BG_WHITE)
beach = Tile(".", ANSI_YELLOW, bg_color=ANSI_BG_YELLOW)  # Beach tile

lava = Tile('≈', ANSI_RED)
ice = Tile('░', ANSI_CYAN)
swamp = Tile('~', ANSI_DARK_GREEN)
bridge = Tile('=', ANSI_YELLOW)
road = Tile('·', ANSI_GRAY)
portal = Tile('☼', ANSI_MAGENTA)
trap = Tile('^', ANSI_RED)
treasure = Tile('$', ANSI_YELLOW)
shrine = Tile('†', ANSI_WHITE)
ruined_wall = Tile('#', ANSI_GRAY)
dense_forest = Tile('♣', ANSI_DARK_GREEN, bg_color=ANSI_BG_DARK_GREEN)
tall_grass = Tile('"', ANSI_GREEN, bg_color=ANSI_BG_GREEN)
sand_dune = Tile(' ', ANSI_YELLOW, bg_color=ANSI_BG_DARK_YELLOW)
crystal = Tile('♦', ANSI_BLUE, bg_color=ANSI_BG_BLUE)
grave = Tile('☠', ANSI_GRAY, bg_color=ANSI_BG_GRAY)
magic_circle = Tile('✦', ANSI_MAGENTA, bg_color=ANSI_BG_MAGENTA)
waterfall = Tile('‖', ANSI_BLUE, bg_color=ANSI_BG_BLUE)
mushroom_patch = Tile('♠', ANSI_YELLOW, bg_color=ANSI_BG_YELLOW)
campfire = Tile('*', ANSI_ORANGE, bg_color=ANSI_BG_ORANGE)
castle = Tile('♜', ANSI_WHITE, bg_color=ANSI_BG_WHITE)
obelisk = Tile('▐', ANSI_WHITE, bg_color=ANSI_BG_WHITE)
fog = Tile(' ', ANSI_GRAY, bg_color=ANSI_BG_GRAY)


ocean = Tile("░", ANSI_BLUE, bg_color=ANSI_BG_BLUE)  # Ocean tile
exit_tile = Tile("E", ANSI_MAGENTA, bg_color=ANSI_BG_MAGENTA)  # Exit tile for enterables

enemy_skeleton = Tile("S", ANSI_WHITE)
enemy_bandit = Tile("B", ANSI_YELLOW)
enemy_wolf = Tile("W", ANSI_RED)
enemy_zombie = Tile("Z", ANSI_GREEN)
enemy_bandit_leader = Tile("L", ANSI_YELLOW)
enemy_spider = Tile("s", ANSI_CYAN)
enemy_slime = Tile("m", ANSI_GREEN)
enemy_bandit_archer = Tile("A", ANSI_YELLOW)
enemy_witch = Tile("W", ANSI_MAGENTA)
enemy_minotaur = Tile("M", ANSI_WHITE)

npc_villager = Tile("☺", ANSI_WHITE)
npc_blacksmith = Tile("☻", ANSI_WHITE)

village_building_1 = """
   _________
  /        /|
 /________/ |
 | Tavern | |
 |  _   _ | |
 | | | | || |
 | |_|_|_|| |
 |   _     |/
 |__|_|____|
 """

village_building_2 = """
  _________
 /        /|
/________/ |
|         | |
|   __    | |
|  |  |   |/
|__|__|__/
"""

village_building_3 = """
  ___________
 /         /|
/_________/ |
|  _____  | |
| |     | | |
| |     | |/
|_|_____|_/
"""

village_building_4 = """
   _________
  /       /|
 /_______/ |
 |  ___  | |
 | |   | |/
 |_|___|_/
 """

castle_building = r""" 
               T~~    
               |      
              /"\
      T~~     |'| T~~
  T~~ |    T~ WWWW|    
  |  /"\   |  |  |/\T~~
 /"\ WWW  /"\ |' |WW|
WWWWW/\| /   \|'/\|/"\
|   /__\/]WWW[\/__\WWWW
|"  WWWW'|I_I|'WWWW'  |
|   |  |/  -  \|' |'  |
|'  |  |LI=H=LI|' |   |
|   |' | |[_]| |  |'  |
|   |  |_|###|_|  |   |
'───'──'─/___\─'──'───'
"""

village_building_interior_1 = """
┏┅┅┅┅┅┅┅┅┯┅┅┅┅┅┅┅┅┯┅┅┅┅┅┅┅┅┅┅┅┅┓
┋           ☺  ☺               |
┋
┋                              
┋                              |
┋                              |
┖┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┅┛
"""

village_building_interior_2 = """
#--------+--------+------------#
|        |  INN   |            |
|        |________|            |
|                              
|                              |
|                              |
#------------------------------#
"""

quest_frame_one = r'''
              /\
 _            \/             _
(___________/\/\/\____________)


 ___________      ____________
(_          \/\/\/           _)
              /\      
              \/
'''

import time

def animate_meet_in_middle(lines, start_row=5, start_col=5, text_row=None, delay=0.02):

    width = max(len(line) for line in lines)
    norm_lines = [line.ljust(width) for line in lines]

    left = 0
    right = width - 1

    while left <= right:

        for row, line in enumerate(norm_lines):

            # Skip text row if provided
            if text_row is not None and row == text_row:
                continue

            print(f"\033[{start_row+row};{start_col+left}H{line[left]}")

            if right != left:
                print(f"\033[{start_row+row};{start_col+right}H{line[right]}")

        time.sleep(delay)

        left += 1
        right -= 1

def animate_text_meet_middle(text, width, row, start_col, delay=0.02):

    text = text.center(width)

    left = 0
    right = len(text) - 1

    while left <= right:

        print(f"\033[{row};{start_col+left}H{text[left]}")

        if right != left:
            print(f"\033[{row};{start_col+right}H{text[right]}")

        time.sleep(delay)

        left += 1
        right -= 1
