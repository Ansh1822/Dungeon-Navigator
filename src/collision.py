"""
collision.py
------------
Collision detection, kept as its own module so neither the game engine
(game.py) nor the renderer needs to know *how* overlap/wall checks work --
they just call CollisionManager.

Wall-vs-entity collision is already guaranteed by Grid.is_walkable() (an
entity physically cannot request a move onto a wall tile), so this module
focuses on the two runtime checks that matter for gameplay: entity-vs-entity
overlap (enemy catches player) and path validity checks used to short-circuit
AI re-planning when a cached path has been invalidated by dynamic obstacles.
"""

from __future__ import annotations
from .grid import Grid, Node
from .entities import Player, Enemy


class CollisionManager:
    """Stateless-ish collision queries over the current grid/entity set."""

    def __init__(self, grid: Grid):
        self.grid = grid

    def enemy_caught_player(self, enemy: Enemy, player: Player) -> bool:
        return enemy.pos == player.pos

    def any_enemy_caught_player(self, enemies: list[Enemy], player: Player) -> Enemy | None:
        for enemy in enemies:
            if self.enemy_caught_player(enemy, player):
                return enemy
        return None

    def path_still_valid(self, path: list[Node]) -> bool:
        """Checks a cached AI path is still fully walkable. Used so an
        enemy doesn't need to re-run A* every frame just to confirm its
        existing plan is fine -- only when something invalidates it."""
        return all(self.grid.is_walkable(n) for n in path)

    def is_blocked(self, node: Node) -> bool:
        return not self.grid.is_walkable(node)
