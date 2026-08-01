"""
grid.py
-------
Defines the dungeon's spatial data structure, fully decoupled from Pygame.

Design notes (why it's built this way):
- `Node` is a lightweight value object representing one tile.
- `Grid` owns the 2D layout, neighbor lookups, and collision queries.
  Nothing in this file imports pygame -- it's pure data/logic, which means
  it can be unit tested headlessly and reused by both the renderer and the
  pathfinding module without any coupling between them.
"""

from __future__ import annotations
import random
from dataclasses import dataclass
from typing import Iterator


@dataclass(frozen=True)
class Node:
    """A single grid cell. Immutable + hashable so it can live in sets/dicts
    (used heavily by A*/Dijkstra for visited-sets and cost maps)."""
    x: int
    y: int

    def __iter__(self):
        yield self.x
        yield self.y

    def manhattan(self, other: "Node") -> int:
        return abs(self.x - other.x) + abs(self.y - other.y)


class Grid:
    """Owns tile layout (floor/wall) and answers spatial questions.

    This is the single source of truth for "can an entity stand here" --
    both the collision system and the pathfinder query this class rather
    than duplicating wall logic, which is what keeps them decoupled from
    each other per the OOP separation the project is built around.
    """

    def __init__(self, cols: int, rows: int):
        self.cols = cols
        self.rows = rows
        # True = walkable floor, False = wall
        self._walkable = [[True for _ in range(cols)] for _ in range(rows)]

    # -- construction --------------------------------------------------
    def generate_dungeon(self, seed: int | None = None, wall_density: float = 0.22) -> None:
        """Procedurally scatter walls, then guarantee connectivity by
        carving a flood-fill and knocking down any wall that would
        isolate a region. Deterministic if a seed is provided."""
        rng = random.Random(seed)

        for y in range(self.rows):
            for x in range(self.cols):
                # keep a clear 1-tile border so entities can't spawn walled-in
                if x in (0, self.cols - 1) or y in (0, self.rows - 1):
                    self._walkable[y][x] = True
                else:
                    self._walkable[y][x] = rng.random() > wall_density

        self._ensure_connectivity()

    def _ensure_connectivity(self) -> None:
        """Flood-fill from (1,1); any unreachable walkable tile gets a
        wall carved toward the reachable region so the dungeon never
        contains an unreachable pocket that would break pathfinding."""
        start = Node(1, 1)
        self._walkable[start.y][start.x] = True
        reachable = self._flood_fill(start)

        for y in range(self.rows):
            for x in range(self.cols):
                if self._walkable[y][x] and Node(x, y) not in reachable:
                    self._carve_corridor_to(Node(x, y), start)
                    reachable = self._flood_fill(start)

    def _flood_fill(self, start: Node) -> set[Node]:
        stack = [start]
        seen = {start}
        while stack:
            cur = stack.pop()
            for n in self.walkable_neighbors(cur):
                if n not in seen:
                    seen.add(n)
                    stack.append(n)
        return seen

    def _carve_corridor_to(self, frm: Node, to: Node) -> None:
        """Simple L-shaped corridor carve, used only as a connectivity
        repair tool during generation (not part of runtime pathfinding)."""
        x, y = frm.x, frm.y
        while x != to.x:
            x += 1 if to.x > x else -1
            self._walkable[y][x] = True
        while y != to.y:
            y += 1 if to.y > y else -1
            self._walkable[y][x] = True

    # -- queries ---------------------------------------------------------
    def in_bounds(self, node: Node) -> bool:
        return 0 <= node.x < self.cols and 0 <= node.y < self.rows

    def is_walkable(self, node: Node) -> bool:
        return self.in_bounds(node) and self._walkable[node.y][node.x]

    def walkable_neighbors(self, node: Node) -> Iterator[Node]:
        """4-directional neighbors (no diagonal cutting through wall
        corners, which keeps A* paths visually clean on a square grid)."""
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = Node(node.x + dx, node.y + dy)
            if self.is_walkable(n):
                yield n

    def random_walkable_node(self, rng: random.Random | None = None,
                              exclude: set[Node] | None = None) -> Node:
        rng = rng or random.Random()
        exclude = exclude or set()
        candidates = [
            Node(x, y)
            for y in range(self.rows)
            for x in range(self.cols)
            if self._walkable[y][x] and Node(x, y) not in exclude
        ]
        return rng.choice(candidates)
