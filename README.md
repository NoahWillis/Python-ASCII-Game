# Python-ASCII-Game
A open world DND inspired game with ascii characters made in python.

              ______________                  
        ,===:'.,            `-._                
            `:.`---.__         `-._             
            `:.     `--.         `.             
               \.        `.         `.         
        (,,(,   \.         `.   ____,-`.,                           ____   _   _   ____ 
    (,'     `/   \.   ,--.___`.'                                   |  _ \ | \ | | |  _ \
,  ,'  ,--.  `,   \.;'         `                                   | | | ||  \| | | | | |
` {D, {    \  :    \;                                              | |_| || |\  | | |_| |
    V,,'   /  /    //                                              |____/ |_| \_| |____/ 
    j;    /  ,' ,-//.    ,---.      ,
    f\;' /  ,' /  _  \  /  _  \   / /
         \   `'  / \  `'  / \  `.' /
          `.___,'   `.__,'   `.__,'  

# Character Creation
# Python-ASCII-Game

A open world DND inspired game with ASCII characters made in Python.

              ______________                  
        ,===:'.,            `-._                
            `:.`---.__         `-._              
            `:.     `--.         `.             
               \.        `.         `.         
        (,,(,   \.         `.   ____,-`.,                           ____   _   _   ____ 
    (,'     `/   \.   ,--.___`.'                                   |  _ \ | \ | | |  _ \
,  ,'  ,--.  `,   \.;'         `                                   | | | ||  \| | | | | |
` {D, {    \  :    \;                                              | |_| || |\  | | |_| |
    V,,'   /  /    //                                              |____/ |_| \_| |____/ 
    j;    /  ,' ,-//.    ,---.      ,
    f\;' /  ,' /  _  \  /  _  \   / /
         \   `'  / \  `'  / \  `.' /
          `.___,'   `.__,'   `.__,'  

## Character Creation

_See the in-game character creation screens or `src/character.py` for details._

---

## About this project

This repository contains an open-world, D&D-inspired ASCII game written in Python. The world is procedurally generated (large worlds are supported), with different biomes, landmasses, caves/dungeons, and simple NPC behavior. The code focuses on being easy to read and extend while keeping runtime performance reasonable for very large maps.

The README below documents how to run the project, the available controls, the save system (including fast-save options), and tips for contributors.

## Features

- Procedural world generation with multiple landmasses (plains, desert, snow) and beaches.
- Viewport-based rendering and keyboard-driven movement.
- Caves and dungeons generated separately from the overworld.
- Simple NPC/enemy systems and basic interactions (enter caves, enemies that move toward the player).
- Multiple save/load implementations are included in `src/saving.py` (JSON world saves, and faster binary/RLE variants).

## Requirements

- Python 3.10+ (the project has been tested with Python 3.11/3.13 on Windows)
- Standard library only for the default code. Optional packages (lz4 / zstandard / numpy) can be used to speed up compression and IO.

## How to run

1. Open a terminal (PowerShell on Windows is fine).
2. From the workspace root run:

```powershell
# Recommended (Windows): run the bundled batch wrapper
.\play.bat

# Alternatively run directly with Python:
python -m src.start_main
```

3. Use the main menu to start a new game or load an existing save.

Notes:

- The game prints ASCII art and uses ANSI escape sequences for coloring and cursor movement. On Windows, a recent terminal (Windows Terminal or the native console on modern Windows) gives the best experience.
- Large worlds (e.g., 4000×4000) may take a couple of seconds to generate depending on CPU and features enabled.

## Controls

- Movement: WASD
- Open inventory: I
- Interact / enter: Enter
- Quit (in-game): Q
- Main menu: navigate with W/S and press Enter

## Save system (summary)

The project historically saved individual region files under `mapSave/`. Recent changes consolidate saves into a world-level directory: `worldSave/`.

Available save/load functions are in `src/saving.py`:

- `save_maps(maps, folder='worldSave')` / `load_maps(folder='worldSave')` — plain JSON world save, human-readable and easy to debug.
- `save_world_fast(...)` / `load_world_fast(...)` — binary + RLE + zlib compressed saves for much faster IO and smaller files. Supports atomic writes and optional background (threaded) saving.

Where `maps` is the in-memory dict mapping region coordinates (x,y) to tuples of `(Map, player_x, player_y[, enemies])`.

If you prefer portability/debugging, use the JSON world save. For runtime performance on large worlds use the fast binary variant.

## Making saving faster (practical tips)

If saving is a bottleneck, try these options (ordered from easiest to most effective):

1. Switch to the binary fast saver: `save_world_fast` uses integer tile IDs, run-length encoding (RLE), and zlib compression. It is much faster and produces smaller files than JSON.
2. Use a low compression level (zlib level 1) — it reduces CPU time while still cutting file size. Best for frequent saves.
3. Save asynchronously: call the fast saver with `async_write=True` so the game thread continues while save runs in the background.
4. Implement dirty-region saves: split your world into fixed-size chunks (e.g., 256×256) and only save chunks that changed since the last checkpoint.
5. Use a faster compressor (optional): install `lz4` or `zstandard` and replace zlib for much faster compression/decompression.
6. Stream or chunk writes to avoid building very large in-memory buffers.

These techniques are already supported or demonstrated in `src/saving.py`. If you want, we can wire `start_main.save_game()` to call the fast saver asynchronously by default.

## Development notes

- Map generation and world size: `src/map.py` creates landmasses and supports adjustable parameters (landmass sizes, number of landmasses). The Map class stores `landmasses` metadata used for player spawning.
- Viewport rendering: `start_main.py` uses viewport-relative rendering and cursor movement to reduce full-screen prints. Further optimization can redraw only changed rows/tiles.
- Tests & verification: a small smoke test that generates a small map, saves with `save_world_fast`, then loads it back is a good first unit test to add.

## Contributing

Contributions are welcome. Good first issues:

- Add automated tests for save/load round-trip (JSON and fast binary).
- Implement dirty-chunk tracking and partial save logic.
- Add more biomes, village placement logic, and small QoL for the main menu.

When contributing:

1. Create a branch from `main` with a descriptive name.
2. Keep changes focused and include tests where appropriate.
3. Run the project locally and verify generation and saving before opening a PR.

## Troubleshooting

- If the terminal shows garbled colors or escape codes, try a different terminal (Windows Terminal or ConEmu) or enable VT processing on older Windows builds.
- If a push fails because a save file is large, add `worldSave/` to `.gitignore` (it already exists in this repo). If a large file is already committed, remove it from history (use `git filter-branch` or `git rm --cached`) with care.

## License

This project is provided under the MIT License — add a `LICENSE` file or set your preferred license.

---

If you'd like, I can:
- Wire `start_main.save_game()` to call the fast async saver by default.
- Add a small smoke-test script that generates a 128×128 world, saves it using the fast saver, and verifies a load round-trip.

Tell me which of those you'd like next and I'll implement it.

