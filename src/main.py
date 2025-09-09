
import os
import sys
import glob

from src.auth import register, login
from src.ui_forms import login_screen, register_screen

import pygame
TILE = 48
FPS = 60

# Colors
BG = (20, 22, 24)
WALL = (110, 110, 110)
GOAL = (230, 200, 40)
BOX = (210, 130, 30)
BOX_ON_GOAL = (30, 180, 80)
PLAYER = (70, 130, 255)
TEXT = (235, 235, 235)

LEVELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "levels")


class Button:
    def __init__(self, text, x, y, w, h, font, callback):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.callback = callback
        self.color_idle = (60, 60, 60)
        self.color_hover = (100, 100, 100)

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        color = self.color_hover if self.rect.collidepoint(mouse_pos) else self.color_idle
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        label = self.font.render(self.text, True, (255, 255, 255))
        screen.blit(label, (self.rect.x + (self.rect.w - label.get_width()) // 2,
                            self.rect.y + (self.rect.h - label.get_height()) // 2))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.callback()

def boarding_screen(screen):
    font = pygame.font.Font(None, 40)
    clock = pygame.time.Clock()

    choice = {"selected": None}

    def set_choice(opt):
        choice["selected"] = opt

    buttons = [
        Button("Play as Anonymous", 200, 150, 300, 60, font, lambda: set_choice("anonymous")),
        Button("Login",             200, 230, 300, 60, font, lambda: set_choice("login")),
        Button("Register",          200, 310, 300, 60, font, lambda: set_choice("register")),
        Button("Admin Login",       200, 390, 300, 60, font, lambda: set_choice("admin")),
        Button("Quit",              200, 470, 300, 60, font, lambda: set_choice("quit")),
    ]

    while choice["selected"] is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            for b in buttons:
                b.handle_event(event)

        screen.fill((30, 30, 40))
        title = font.render("Welcome to Sokoban", True, (200, 200, 50))
        screen.blit(title, (200, 60))
        for b in buttons:
            b.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    return choice["selected"]

def load_level(path):
    """Parse ASCII level -> (walls, goals, boxes, player, width, height)."""
    with open(path, "r", encoding="utf-8") as f:
        raw_lines = [line.rstrip("\n") for line in f.readlines()]
    width = max(len(line) for line in raw_lines) if raw_lines else 0
    height = len(raw_lines)
    # Pad rows to uniform width
    grid = [line.ljust(width, " ") for line in raw_lines]

    walls = set()
    goals = set()
    boxes = set()
    player = None

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "#":
                walls.add((x, y))
            elif ch == ".":
                goals.add((x, y))
            elif ch == "$":
                boxes.add((x, y))
            elif ch == "*":
                goals.add((x, y))
                boxes.add((x, y))
            elif ch == "@":
                player = (x, y)
            elif ch == "+":
                goals.add((x, y))
                player = (x, y)
            # space -> floor (implicit)

    return {
        "walls": walls,
        "goals": goals,
        "boxes": boxes,
        "player": player,
        "width": width,
        "height": height,
        "grid": grid,  # raw grid kept for reference
    }


def discover_levels():
    paths = sorted(glob.glob(os.path.join(LEVELS_DIR, "*.txt")))
    return paths


def draw_level(screen, level, font, moves_count, won):
    screen.fill(BG)

    walls = level["walls"]
    goals = level["goals"]
    boxes = level["boxes"]
    player = level["player"]
    width = level["width"]
    height = level["height"]

    # Draw floor grid (subtle)
    for y in range(height):
        for x in range(width):
            r = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
            pygame.draw.rect(screen, (28, 30, 33), r, 1)

    # Walls
    for (x, y) in walls:
        r = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
        pygame.draw.rect(screen, WALL, r, border_radius=8)

    # Goals
    for (x, y) in goals:
        cx = x * TILE + TILE // 2
        cy = y * TILE + TILE // 2
        pygame.draw.circle(screen, GOAL, (cx, cy), TILE // 6)

    # Boxes
    for (x, y) in boxes:
        r = pygame.Rect(x * TILE + 6, y * TILE + 6, TILE - 12, TILE - 12)
        color = BOX_ON_GOAL if (x, y) in goals else BOX
        pygame.draw.rect(screen, color, r, border_radius=6)
        pygame.draw.rect(screen, (0, 0, 0), r, width=2, border_radius=6)

    # Player
    if player is not None:
        cx = player[0] * TILE + TILE // 2
        cy = player[1] * TILE + TILE // 2
        pygame.draw.circle(screen, PLAYER, (cx, cy), TILE // 2 - 4)

    # UI overlay
    ui_y = height * TILE + 8
    label = f"Moves: {moves_count}   {'Level Complete! Press N for next.' if won else 'U:Undo  R:Reset  N/P:Next/Prev  Esc:Quit'}"
    surf = font.render(label, True, TEXT)
    screen.blit(surf, (8, ui_y))


def try_move(level, dx, dy):
    """Attempt to move player by (dx, dy).
    Return True if state changed (for moves count/undo)."""
    px, py = level["player"]
    target = (px + dx, py + dy)

    # Blocked by wall?
    if target in level["walls"]:
        return False

    # Pushing a box?
    if target in level["boxes"]:
        beyond = (target[0] + dx, target[1] + dy)
        # Blocked beyond?
        if beyond in level["walls"] or beyond in level["boxes"]:
            return False
        # Move box
        level["boxes"].remove(target)
        level["boxes"].add(beyond)
        # Move player
        level["player"] = target
        return True

    # Normal move
    level["player"] = target
    return True


def is_win(level):
    # Win when every goal has a box on it
    return all(g in level["boxes"] for g in level["goals"]) and len(level["boxes"]) == len(level["goals"])


def deep_copy_state(level):
    return (
        level["player"],
        frozenset(level["boxes"]),
    )


def restore_state(level, saved):
    player, boxes_frozen = saved
    level["player"] = player
    level["boxes"] = set(boxes_frozen)

def admin_menu(screen, font):
    options = ["Create New Puzzle", "Back to Main Menu", "Quit"]
    selected = 0
    while True:
        screen.fill((30, 30, 30))
        for i, opt in enumerate(options):
            color = (255, 255, 0) if i == selected else (200, 200, 200)
            text = font.render(opt, True, color)
            rect = text.get_rect(center=(screen.get_width() // 2, 150 + i * 40))
            screen.blit(text, rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    return options[selected].lower()

def puzzle_editor(screen, font):
    input_lines = [""]
    current_line = 0

    editing = True
    while editing:
        screen.fill((0, 0, 0))
        instructions = font.render("Type puzzle map. ENTER=new line, F2=save, ESC=cancel", True, (255, 255, 255))
        screen.blit(instructions, (20, 20))

        # Draw current text
        for i, line in enumerate(input_lines):
            text = font.render(line, True, (200, 200, 200))
            screen.blit(text, (20, 60 + i * 25))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key == pygame.K_RETURN:
                    input_lines.append("")
                    current_line += 1
                elif event.key == pygame.K_BACKSPACE:
                    if input_lines[current_line]:
                        input_lines[current_line] = input_lines[current_line][:-1]
                    elif current_line > 0:
                        input_lines.pop(current_line)
                        current_line -= 1
                elif event.key == pygame.K_F2:
                    # Save to levels/ folder
                    if not os.path.exists(LEVELS_DIR):
                        os.makedirs(LEVELS_DIR)
                    filename = f"levels/custom_{int(pygame.time.get_ticks())}.txt"
                    with open(filename, "w") as f:
                        f.write("\n".join(input_lines))
                    print(f"✅ Puzzle saved to {filename}")
                    return filename
                else:
                    input_lines[current_line] += event.unicode


def main():
    pygame.init()
    screen = pygame.display.set_mode((700, 600))
    font = pygame.font.Font(None, 28)
    pygame.display.set_caption("Sokoban Platform")
    
    role = boarding_screen(screen)
    print("User selected:", role)

    if role == "anonymous":
        # load game without login
        pass
    elif role == "login":
            success, msg, username = login_screen(screen)
            print(msg)
            if success:
                current_user = username
            pass
    elif role == "register":
        success, msg, username = register_screen(screen)
        print(msg)
        if success:
            current_user = username
    elif role == "admin":
        choice = admin_menu(screen, font)

        if choice == "create new puzzle":
            # optional: resize for editing
            screen = pygame.display.set_mode((800, 600))

            result = puzzle_editor(screen, font)

            # After editing, restore menu screen size
            screen = pygame.display.set_mode((640, 480))

            if result:
                print("Puzzle created:", result)
    # Go back into admin menu again without restarting

    elif role == "quit":
        pygame.quit(); return

    pygame.display.set_caption("Sokoban (Starter)")

    # Discover levels
    level_paths = discover_levels()
    if not level_paths:
        raise SystemExit(f"No levels found in {LEVELS_DIR}. Add some .txt files!")
    level_index = 0

    # Load first level
    current_level = load_level(level_paths[level_index])
    initial_state = deep_copy_state(current_level)
    undo_stack = []
    moves = 0
    level_completed = False

    # Window size
    width_px = current_level["width"] * TILE
    height_px = current_level["height"] * TILE + 40  # extra for UI text
    screen = pygame.display.set_mode((width_px, height_px))
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)

    run = True
    while run:
        dt = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False

                elif event.key in (pygame.K_r,):  # reset
                    restore_state(current_level, initial_state)
                    undo_stack.clear()
                    moves = 0

                elif event.key in (pygame.K_u,):  # undo
                    if undo_stack:
                        restore_state(current_level, undo_stack.pop())
                        moves = max(0, moves - 1)

                elif event.key in (pygame.K_n, pygame.K_p):
                    # next or previous level
                    if event.key == pygame.K_n and level_index < len(level_paths) - 1:
                        level_index += 1
                    elif event.key == pygame.K_p and level_index > 0:
                        level_index -= 1
                    # load
                    current_level = load_level(level_paths[level_index])
                    # reset move counter and state
                    moves = 0
                    undo_stack.clear()
                    initial_state = [row[:] for row in current_level["grid"]]  # ✅ fresh copy
                    level_completed = False  # reset so new win will count
                    # Resize window
                    width_px = current_level["width"] * TILE
                    height_px = current_level["height"] * TILE + 40
                    screen = pygame.display.set_mode((width_px, height_px))

                else:
                    # Movement
                    dx, dy = 0, 0
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        dx = -1
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        dx = 1
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        dy = -1
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        dy = 1

                    if (dx, dy) != (0, 0) and current_level["player"] is not None:
                        # Save state for undo
                        before = deep_copy_state(current_level)
                        changed = try_move(current_level, dx, dy)
                        if changed:
                            undo_stack.append(before)
                            moves += 1

        won = is_win(current_level)
        draw_level(screen, current_level, font, moves, won)

        if won and current_user and not level_completed:  # ✅ only first time per level
            level_completed = True  # prevent repeated updates
            from src.auth import load_users, save_users
            users = load_users()
            if current_user in users:
                # update best score or total score
                old_score = users[current_user].get("score", 0)
                new_score = old_score + 1   # simple: +1 per win
                users[current_user]["score"] = new_score
                save_users(users)
                print(f"🎉 {current_user} won! Score = {new_score}")

        pygame.display.flip()


    pygame.quit()


if __name__ == "__main__":
    main()
