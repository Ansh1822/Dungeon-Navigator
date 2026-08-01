"""
tests/test_pathfinding.py
---------------------------
Headless unit tests for the grid + pathfinding modules. These don't touch
pygame at all, which is exactly the payoff of decoupling game logic from
rendering: core AI/grid logic is fully testable in CI without a display.

Run with:  python -m pytest tests/ -v
or:        python tests/test_pathfinding.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.grid import Grid, Node
from src.pathfinding import astar, dijkstra, path_cost


def make_open_grid(cols=10, rows=10):
    g = Grid(cols, rows)
    # no walls at all -> fully open
    for y in range(rows):
        for x in range(cols):
            g._walkable[y][x] = True
    return g


def test_astar_open_grid_shortest_path():
    g = make_open_grid()
    start, goal = Node(0, 0), Node(9, 9)
    path = astar(g, start, goal)
    assert path[0] == start and path[-1] == goal
    assert path_cost(path) == 18  # manhattan distance on open grid
    print("PASS: test_astar_open_grid_shortest_path")


def test_astar_and_dijkstra_agree_on_cost():
    g = make_open_grid()
    g._walkable[5][3] = False
    g._walkable[5][4] = False
    g._walkable[5][5] = False
    g._walkable[5][6] = False
    # leave a gap at (5,7) so a path still exists
    start, goal = Node(0, 0), Node(9, 9)
    p1 = astar(g, start, goal)
    p2 = dijkstra(g, start, goal)
    assert path_cost(p1) == path_cost(p2), "A* and Dijkstra must agree on optimal cost"
    assert len(p1) > 0 and len(p2) > 0
    print("PASS: test_astar_and_dijkstra_agree_on_cost")


def test_no_path_when_goal_walled_in():
    g = make_open_grid()
    goal = Node(5, 5)
    for n in [(4, 5), (6, 5), (5, 4), (5, 6)]:
        g._walkable[n[1]][n[0]] = False
    path = astar(g, Node(0, 0), goal)
    assert path == [], "goal fully walled in must return empty path"
    print("PASS: test_no_path_when_goal_walled_in")


def test_start_equals_goal():
    g = make_open_grid()
    n = Node(3, 3)
    path = astar(g, n, n)
    assert path == [n]
    print("PASS: test_start_equals_goal")


def test_dungeon_generation_is_connected():
    g = Grid(25, 18)
    g.generate_dungeon(seed=42)
    # after generation, every walkable tile must be reachable from (1,1)
    reachable = g._flood_fill(Node(1, 1))
    for y in range(g.rows):
        for x in range(g.cols):
            if g._walkable[y][x]:
                assert Node(x, y) in reachable, f"unreachable tile at {(x, y)}"
    print("PASS: test_dungeon_generation_is_connected")


def test_walkable_neighbors_respects_walls():
    g = make_open_grid(5, 5)
    g._walkable[2][3] = False  # wall to the east of (2,2)
    neighbors = set(g.walkable_neighbors(Node(2, 2)))
    assert Node(3, 2) not in neighbors
    assert Node(1, 2) in neighbors
    print("PASS: test_walkable_neighbors_respects_walls")


if __name__ == "__main__":
    test_astar_open_grid_shortest_path()
    test_astar_and_dijkstra_agree_on_cost()
    test_no_path_when_goal_walled_in()
    test_start_equals_goal()
    test_dungeon_generation_is_connected()
    test_walkable_neighbors_respects_walls()
    print("\nAll tests passed.")
