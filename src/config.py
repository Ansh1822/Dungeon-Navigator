"""
config.py
---------
Centralized configuration for the dungeon simulation.

Keeping every tunable constant in one place is part of the OOP/engineering
discipline this project demonstrates: game systems (rendering, AI, grid)
read from this module instead of hard-coding "magic numbers" inline, which
makes balancing/debugging fast and keeps modules decoupled from each other.
"""

# ---- Window / Grid ---------------------------------------------------
TILE_SIZE = 32
GRID_COLS = 25
GRID_ROWS = 18
SCREEN_WIDTH = TILE_SIZE * GRID_COLS
SCREEN_HEIGHT = TILE_SIZE * GRID_ROWS + 60  # extra strip for HUD text
FPS = 60

# ---- Colors (R, G, B) --------------------------------------------------
COLOR_BG = (18, 18, 24)
COLOR_FLOOR = (46, 46, 58)
COLOR_WALL = (90, 40, 40)
COLOR_WALL_EDGE = (130, 60, 60)
COLOR_PLAYER = (70, 200, 255)
COLOR_ENEMY = (230, 70, 90)
COLOR_ENEMY_ALERT = (255, 170, 40)
COLOR_PATH = (90, 220, 140)
COLOR_VISITED = (60, 90, 110)
COLOR_TEXT = (230, 230, 235)
COLOR_HUD_BG = (10, 10, 14)
COLOR_GOAL_FLASH = (255, 255, 120)

# ---- Gameplay tuning ----------------------------------------------------
PLAYER_MOVE_COOLDOWN_MS = 120     # min ms between player grid-steps
ENEMY_MOVE_COOLDOWN_MS = 220      # min ms between enemy grid-steps
ENEMY_REPATH_INTERVAL_MS = 300    # how often enemies recompute A* (perf control)
ENEMY_VISION_RADIUS = 6           # tiles; beyond this, enemy "loses" the player
NUM_ENEMIES = 3

# Algorithms available to enemies, toggle at runtime with keys 1/2
ALGO_ASTAR = "astar"
ALGO_DIJKSTRA = "dijkstra"
