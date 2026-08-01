"""
renderer.py
-----------
Owns every pixel drawn to screen. GameEngine (game.py) hands this class
the current state each frame and never touches pygame.draw / pygame.font
itself -- that separation is the "decoupled sprite rendering" half of the
resume bullet: game rules can change without touching drawing code, and
the visuals can be re-skinned without touching game rules.
"""

from __future__ import annotations
import pygame
from . import config
from .grid import Grid, Node
from .entities import Player, Enemy


class Renderer:
    def __init__(self, screen: "pygame.Surface"):
        self.screen = screen
        self.font = pygame.font.SysFont("consolas", 18)
        self.font_small = pygame.font.SysFont("consolas", 14)

    # -- world -------------------------------------------------------
    def draw_grid(self, grid: Grid) -> None:
        ts = config.TILE_SIZE
        for y in range(grid.rows):
            for x in range(grid.cols):
                rect = pygame.Rect(x * ts, y * ts, ts, ts)
                if grid.is_walkable(Node(x, y)):
                    pygame.draw.rect(self.screen, config.COLOR_FLOOR, rect)
                    pygame.draw.rect(self.screen, config.COLOR_BG, rect, 1)
                else:
                    pygame.draw.rect(self.screen, config.COLOR_WALL, rect)
                    pygame.draw.rect(self.screen, config.COLOR_WALL_EDGE, rect, 1)

    def draw_enemy_path(self, enemy: Enemy) -> None:
        ts = config.TILE_SIZE
        for node in enemy.current_path:
            cx = node.x * ts + ts // 2
            cy = node.y * ts + ts // 2
            pygame.draw.circle(self.screen, config.COLOR_PATH, (cx, cy), 3)

    # -- entities ------------------------------------------------------
    def draw_player(self, player: Player) -> None:
        ts = config.TILE_SIZE
        rect = pygame.Rect(player.pos.x * ts + 4, player.pos.y * ts + 4, ts - 8, ts - 8)
        pygame.draw.rect(self.screen, config.COLOR_PLAYER, rect, border_radius=6)

    def draw_enemy(self, enemy: Enemy) -> None:
        ts = config.TILE_SIZE
        color = config.COLOR_ENEMY_ALERT if enemy.alert else config.COLOR_ENEMY
        cx = enemy.pos.x * ts + ts // 2
        cy = enemy.pos.y * ts + ts // 2
        pygame.draw.circle(self.screen, color, (cx, cy), ts // 2 - 4)

    # -- HUD -------------------------------------------------------------
    def draw_hud(self, fps: float, algorithm: str, caught: bool, elapsed_s: float) -> None:
        y0 = config.GRID_ROWS * config.TILE_SIZE
        hud_rect = pygame.Rect(0, y0, config.SCREEN_WIDTH, config.SCREEN_HEIGHT - y0)
        pygame.draw.rect(self.screen, config.COLOR_HUD_BG, hud_rect)

        status = "CAUGHT! Press R to restart" if caught else f"Survived: {elapsed_s:.1f}s"
        lines = [
            f"FPS: {fps:.0f}   Algorithm: {algorithm.upper()} (press 1=A*  2=Dijkstra)",
            f"{status}    Arrow keys / WASD to move    Esc to quit",
        ]
        for i, line in enumerate(lines):
            surf = self.font_small.render(line, True, config.COLOR_TEXT)
            self.screen.blit(surf, (10, y0 + 8 + i * 20))

    def clear(self) -> None:
        self.screen.fill(config.COLOR_BG)
