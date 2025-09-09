# Sokoban Starter (Python + Pygame)

A minimal, clean Sokoban clone with **no external art assets**—just colored shapes.
Perfect for learning, quick prototyping, or extending with your own graphics.

## Quick Start

```bash
# 1) Create & activate a virtual environment (recommended)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Run
python -m src.main
```

## Controls
- **Arrows / WASD**: move/push
- **U**: undo last move
- **R**: restart level
- **N / P**: next / previous level
- **Esc**: quit

## Level Format (ASCII)
Use these characters in `levels/*.txt`:
```
# wall
@ player
$ box
. goal
* box on goal
+ player on goal
(space) floor
```
Each line is a row; rows can be different lengths—the loader pads with spaces.

## Add your own levels
Add `levels/level3.txt` etc. The game auto-discovers them in alphanumeric order.

## Exporting a gameplay video
- Easiest: record your screen with **OBS** or **Xbox Game Bar (Win + G on Windows)**.
- Or save frames each step (advanced): capture the screen surface in Pygame and encode with `ffmpeg`.

Have fun!
-----------------------------------------------------------------------------------------
                                        --challenges & methodology--
# Sokoban Platform

A Python/Pygame implementation of the classic Sokoban puzzle game.  
The project supports user login/registration, score tracking, admin tools to create new puzzles, and multiple level files.

---

## 🚀 Features
- **Player Accounts**
  - Login / Register with persistence in JSON.
  - Score saving (per level completion).
- **Gameplay**
  - Multiple levels stored in `levels/`.
  - Undo and Reset moves.
  - Keyboard controls (WASD/Arrow Keys).
  - Win detection with scoring.
- **Admin**
  - Admin login with an **ASCII puzzle editor**.
  - Create new levels and save them directly into the `levels/` folder.
- **UI**
  - Boarding screen with buttons (Anonymous, Login, Register, Admin).
  - Simple in-game overlay (moves counter, undo/reset hints).

---

## 🛠 Methodology

The project was built step by step, following a modular structure:

1. **Core Game Loop**
   - Implemented movement mechanics (`try_move`) and state handling with `deep_copy_state` + `restore_state`.
   - Used `is_win` to detect level completion.
   - Built `draw_level` to render walls, goals, boxes, and player with Pygame primitives.

2. **Authentication**
   - JSON-based `auth.py` to manage `register`, `login`, `load_users`, and `save_users`.
   - Integrated into boarding screen for user flow.

3. **Level Handling**
   - ASCII map parsing in `load_level`.
   - Discovered `.txt` maps in the `levels/` folder dynamically with `glob`.

4. **Admin Puzzle Editor**
   - Custom text editor (`puzzle_editor`) inside Pygame.
   - ASCII maps saved on **F2** keypress to `levels/`.
   - Ensured proper directory handling with `LEVELS_DIR`.

5. **Scoring System**
   - Increment score only once per level completion using a `level_completed` flag.
   - Saved progress back to user JSON.

---

## ⚡ Challenges Faced

1. **Level Persistence**
   - At first, puzzles saved from the admin editor weren’t appearing because paths were relative.
   - ✅ Fixed by introducing `LEVELS_DIR` with absolute paths.

2. **Repeated Score Increment**
   - Early versions kept incrementing score every frame after a win.
   - ✅ Solved by adding `level_completed` flag.

3. **Dynamic Resizing**
   - Different levels had different sizes.
   - ✅ Used `pygame.display.set_mode` to resize window per level load.

4. **Admin Buttons**
   - Initially, admin menu buttons didn’t trigger puzzle editor correctly due to input loop conflicts.
   - ✅ Fixed by properly returning from `admin_menu` and calling `puzzle_editor`.

5. - **Level Design Difficulty**
    - Creating solvable and fun Sokoban levels was harder than expected.  
    - It required iteration, testing different layouts, balanced frame , and ensuring the puzzles weren’t too easy or impossible.
---

## 🎮 Controls

- **Arrows / WASD** → Move player  
- **U** → Undo last move  
- **R** → Reset level  
- **N / P** → Next / Previous level  
- **ESC** → Quit  
- **F2 (Admin)** → Save custom puzzle  