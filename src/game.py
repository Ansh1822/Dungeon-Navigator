"""
game.py
-------
GameEngine: the orchestrator. It owns the main loop and wires the other
decoupled systems together each frame:

    input -> Player.try_move -> CollisionManager -> Enemy.update (A*/Dijkstra)
          -> CollisionManager (catch check) -> Renderer.draw_*

GameEngine itself contains no drawing calls and no pathfinding math -- it
only sequences calls into grid.py, entities.py, pathfinding.py (indirectly,
via Enemy), collision.py, and renderer.py. That sequencing-only role is
what "engineered a 2D grid-based dungeon simulation... decoupling engine
logic, rendering, and collision detection" refers to concretely.
"""

from __future__ import annotations
import random
import pygame

from . import config
from .grid import Grid, Node
from .entities import Player, Enemy
from .collision import CollisionManager
from .renderer import Renderer


class GameEngine:
    def __init__(self, seed: int | None = None):
        pygame.init()
        pygame.display.set_caption("AI Dungeon Navigator — A* Enemy AI Demo")
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)

        self.rng = random.Random(seed)
        self.algorithm = config.ALGO_ASTAR
        self.running = True

        self._new_game()

    # -- setup -------------------------------------------------------
    def _new_game(self) -> None:
        self.grid = Grid(config.GRID_COLS, config.GRID_ROWS)
        self.grid.generate_dungeon(seed=self.rng.random())
        self.collisions = CollisionManager(self.grid)

        player_start = self.grid.random_walkable_node(self.rng)
        self.player = Player(self.grid, player_start)

        self.enemies: list[Enemy] = []
        occupied = {player_start}
        for _ in range(config.NUM_ENEMIES):
            spot = self.grid.random_walkable_node(self.rng, exclude=occupied)
            occupied.add(spot)
            self.enemies.append(Enemy(self.grid, spot, algorithm=self.algorithm))

        self.caught = False
        self.start_ticks = pygame.time.get_ticks()
        self.elapsed_s = 0.0

    # -- main loop ---------------------------------------------------
    def run(self) -> None:
        while self.running:
            now_ms = pygame.time.get_ticks()
            self._handle_events()
            if not self.caught:
                self._handle_input(now_ms)
                self._update_enemies(now_ms)
                self._check_catch()
                self.elapsed_s = (now_ms - self.start_ticks) / 1000.0
            self._draw()
            self.clock.tick(config.FPS)
        pygame.quit()

    # -- input -----------------------------------------------------------
    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r:
                    self._new_game()
                elif event.key == pygame.K_1:
                    self._set_algorithm(config.ALGO_ASTAR)
                elif event.key == pygame.K_2:
                    self._set_algorithm(config.ALGO_DIJKSTRA)

    def _set_algorithm(self, algo: str) -> None:
        self.algorithm = algo
        for enemy in self.enemies:
            enemy.set_algorithm(algo)

    def _handle_input(self, now_ms: int) -> None:
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        elif keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1

        if dx or dy:
            self.player.try_move(dx, dy, now_ms)

    # -- update -----------------------------------------------------------
    def _update_enemies(self, now_ms: int) -> None:
        for enemy in self.enemies:
            enemy.update(self.player, now_ms)

    def _check_catch(self) -> None:
        if self.collisions.any_enemy_caught_player(self.enemies, self.player):
            self.caught = True

    # -- render -------------------------------------------------------------
    def _draw(self) -> None:
        self.renderer.clear()
        self.renderer.draw_grid(self.grid)
        for enemy in self.enemies:
            if enemy.alert:
                self.renderer.draw_enemy_path(enemy)
        for enemy in self.enemies:
            self.renderer.draw_enemy(enemy)
        self.renderer.draw_player(self.player)
        self.renderer.draw_hud(
            fps=self.clock.get_fps(),
            algorithm=self.algorithm,
            caught=self.caught,
            elapsed_s=self.elapsed_s,
        )
        pygame.display.flip()
