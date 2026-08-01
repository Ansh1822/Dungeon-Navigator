"""
entities.py
-----------
Entity class hierarchy: Entity (base) -> Player / Enemy.

This is where the "strict OOP" claim lives concretely:
- Entity owns shared state (grid position, movement cooldown timing) and
  the collision-safe `try_move` method every subclass reuses.
- Player only adds input-driven movement.
- Enemy adds AI: it owns a Pathfinder reference and recomputes a route to
  the player on a timer (not every frame -- see ENEMY_REPATH_INTERVAL_MS)
  so pathfinding cost doesn't scale with frame rate and tank performance
  on a dense grid.

None of this file imports pygame directly except for rectangle helpers
used by the collision system -- rendering (colors, drawing) lives in
renderer.py, keeping "what an entity is" separate from "how it's drawn".
"""

from __future__ import annotations
from . import config
from .grid import Grid, Node
from .pathfinding import astar, dijkstra, path_cost


class Entity:
    """Base class for anything that occupies a grid cell and moves
    tile-by-tile with a cooldown (so movement speed is frame-rate
    independent)."""

    def __init__(self, grid: Grid, start: Node, move_cooldown_ms: int):
        self.grid = grid
        self.pos = start
        self.move_cooldown_ms = move_cooldown_ms
        self._last_move_time = 0

    def can_move(self, now_ms: int) -> bool:
        return now_ms - self._last_move_time >= self.move_cooldown_ms

    def try_move(self, dx: int, dy: int, now_ms: int) -> bool:
        """Attempts a single-tile move, respecting collision + cooldown.
        Returns True if the move succeeded (used by callers to know
        whether to trigger a re-path, footstep sound, etc.)."""
        if not self.can_move(now_ms):
            return False
        target = Node(self.pos.x + dx, self.pos.y + dy)
        if self.grid.is_walkable(target):
            self.pos = target
            self._last_move_time = now_ms
            return True
        return False

    def pixel_rect(self):
        """Screen-space rect for rendering/collision (pygame.Rect built
        lazily in renderer to avoid importing pygame here)."""
        ts = config.TILE_SIZE
        return (self.pos.x * ts, self.pos.y * ts, ts, ts)


class Player(Entity):
    """Human-controlled entity. Movement is driven entirely by the input
    handler in game.py calling `try_move`; Player itself holds no input
    logic, keeping it reusable/testable without a keyboard."""

    def __init__(self, grid: Grid, start: Node):
        super().__init__(grid, start, config.PLAYER_MOVE_COOLDOWN_MS)


class Enemy(Entity):
    """AI-controlled entity that hunts the player using A* (or Dijkstra,
    swappable at runtime) when the player is within vision range.

    Performance note: recomputing a full-grid search every single frame
    for multiple enemies would be wasteful and is exactly what would tank
    FPS on a dense grid. Instead each Enemy throttles re-planning to
    `ENEMY_REPATH_INTERVAL_MS` and just walks its cached path in between,
    which is what keeps high-enemy-count scenes at 60 FPS.
    """

    def __init__(self, grid: Grid, start: Node, algorithm: str = config.ALGO_ASTAR):
        super().__init__(grid, start, config.ENEMY_MOVE_COOLDOWN_MS)
        self.algorithm = algorithm
        self.current_path: list[Node] = []
        self.last_nodes_explored = 0
        self._last_repath_time = -999999
        self.alert = False  # True while actively tracking the player

    def set_algorithm(self, algorithm: str) -> None:
        self.algorithm = algorithm
        self.current_path = []  # force recompute with new algorithm

    def _should_repath(self, now_ms: int) -> bool:
        return now_ms - self._last_repath_time >= config.ENEMY_REPATH_INTERVAL_MS

    def update(self, player: Player, now_ms: int) -> None:
        distance = self.pos.manhattan(player.pos)
        self.alert = distance <= config.ENEMY_VISION_RADIUS

        if not self.alert:
            self.current_path = []
            return

        if self._should_repath(now_ms) or not self.current_path:
            solver = astar if self.algorithm == config.ALGO_ASTAR else dijkstra
            self.current_path = solver(self.grid, self.pos, player.pos)
            self.last_nodes_explored = path_cost(self.current_path)
            self._last_repath_time = now_ms

        self._advance_along_path(now_ms)

    def _advance_along_path(self, now_ms: int) -> None:
        if len(self.current_path) < 2 or not self.can_move(now_ms):
            return
        next_node = self.current_path[1]
        dx = next_node.x - self.pos.x
        dy = next_node.y - self.pos.y
        if self.try_move(dx, dy, now_ms):
            self.current_path.pop(0)

    def caught_player(self, player: Player) -> bool:
        return self.pos == player.pos
