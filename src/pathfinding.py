"""
pathfinding.py
---------------
A* and Dijkstra implementations used by enemy AI to compute
optimal player-tracking routes.

Both algorithms share the same interface (`find_path(grid, start, goal)
-> list[Node]`) so the enemy AI can swap between them at runtime without
caring which one is active -- a small strategy-pattern-style decoupling
that mirrors how the resume bullet frames the AI as algorithm-driven
rather than hardcoded.
"""

from __future__ import annotations
import heapq
from typing import Callable
from .grid import Grid, Node


def _reconstruct_path(came_from: dict[Node, Node], current: Node) -> list[Node]:
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def astar(grid: Grid, start: Node, goal: Node,
          heuristic: Callable[[Node, Node], int] = Node.manhattan) -> list[Node]:
    """Classic A* with a Manhattan-distance heuristic (admissible on a
    4-directional grid, so the returned path is guaranteed shortest).

    Returns [] if no path exists (e.g. goal is unreachable/walled off).
    """
    if start == goal:
        return [start]

    open_heap: list[tuple[int, int, Node]] = []
    counter = 0  # tie-breaker so heapq never tries to compare Node objects
    heapq.heappush(open_heap, (0, counter, start))

    came_from: dict[Node, Node] = {}
    g_score: dict[Node, int] = {start: 0}
    closed: set[Node] = set()

    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        if current == goal:
            return _reconstruct_path(came_from, current)
        closed.add(current)

        for neighbor in grid.walkable_neighbors(current):
            tentative_g = g_score[current] + 1
            if tentative_g < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + heuristic(neighbor, goal)
                counter += 1
                heapq.heappush(open_heap, (f_score, counter, neighbor))

    return []  # no path found


def dijkstra(grid: Grid, start: Node, goal: Node) -> list[Node]:
    """Uniform-cost search. On this grid every edge weight is 1, so this
    is equivalent to A* with a zero heuristic -- included so the enemy AI
    can demonstrate/benchmark the difference in nodes-explored between an
    uninformed search and a heuristic-guided one (a good interview talking
    point: 'A* explores fewer nodes because the heuristic prunes search
    space toward the goal')."""
    return astar(grid, start, goal, heuristic=lambda a, b: 0)


def path_cost(path: list[Node]) -> int:
    """Number of steps in a path (0 if empty/no path)."""
    return max(0, len(path) - 1)
