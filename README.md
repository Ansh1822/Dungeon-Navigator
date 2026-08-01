# AI-Powered Pathfinding & Dungeon Navigator

A 2D grid-based dungeon simulation built in Python/Pygame. Enemies hunt the
player using real-time pathfinding (A* or Dijkstra, swappable at runtime),
built on a strictly decoupled OOP architecture.

## Quick start

```bash
pip install -r requirements.txt
python main.py
```

**Controls**
| Key | Action |
|---|---|
| Arrow keys / WASD | Move player |
| `1` | Switch enemy AI to A* |
| `2` | Switch enemy AI to Dijkstra |
| `R` | Regenerate dungeon / restart |
| `Esc` | Quit |

Enemies (orange when alert, red when idle) only chase once you're within
their vision radius, and you can watch their live A*/Dijkstra route drawn
as green dots. Switching algorithms mid-game is the fastest way to *see*
the difference: Dijkstra's uninformed search noticeably re-routes less
efficiently than A*'s heuristic-guided one on the same map.

## Architecture

The project is split so each concern only knows about the layer below it —
no module reaches sideways into another's internals:

```
main.py
  └─ game.py        GameEngine — owns the loop, sequences the systems below.
       ├─ grid.py         Node/Grid — dungeon layout + collision queries. No pygame import.
       ├─ pathfinding.py  astar() / dijkstra() — pure functions, grid in / path out.
       ├─ entities.py     Entity → Player, Enemy — position + movement + AI planning.
       ├─ collision.py    CollisionManager — entity-vs-entity overlap, path validity.
       └─ renderer.py     Renderer — all pygame.draw/font calls. Only file that "knows" pixels.
```

This is what makes the performance and testability claims real, not just
resume language:

- **`grid.py` and `pathfinding.py` have zero pygame dependency** — they're
  pure data/algorithm code, so they're unit-testable without a display
  (see `tests/test_pathfinding.py`, runs headless in CI).
- **Enemies don't re-run A* every frame.** `Enemy.update()` throttles
  replanning to `ENEMY_REPATH_INTERVAL_MS` (config.py) and just walks its
  cached path in between. Re-planning 3 enemies on every one of 60 frames/sec
  is the kind of thing that visibly tanks FPS on a dense grid — throttling
  it is the actual mechanism behind the "maintained 60 FPS" claim.
- **Rendering never touches game state directly.** `Renderer` takes already-
  computed positions/paths and draws them; it has no idea what a "player"
  or "enemy" *means* semantically, just where to put pixels.

## Algorithms

- **A\*** (`pathfinding.astar`): Manhattan-distance heuristic, admissible on
  a 4-directional grid, so paths are always shortest-possible.
- **Dijkstra** (`pathfinding.dijkstra`): implemented as A* with a zero
  heuristic — same code path, so the two are directly comparable. It's
  included specifically to make an interview-ready point: A* explores
  fewer nodes than Dijkstra because the heuristic prunes search toward the
  goal, while both still guarantee the optimal path on uniform-cost grids.

## Testing

```bash
python -m pytest tests/ -v
# or, no pytest needed:
python tests/test_pathfinding.py
```

Six tests cover: shortest-path correctness, A*/Dijkstra cost agreement,
no-path-found handling, trivial start==goal case, and — importantly —
that procedural dungeon generation never produces an unreachable pocket
(which would silently break enemy AI).

## Notes for interviews / resume defense

- **Why 4-directional movement, not 8?** Keeps A* paths visually
  unambiguous on a tile grid and avoids the "cutting diagonally through a
  wall corner" bug that 8-directional grids need extra logic to prevent.
- **Why cooldown-based movement instead of pixel velocity?** Keeps entity
  speed frame-rate independent — movement feels the same at 30 FPS or 144 FPS
  since it's timed in milliseconds, not frames.
- **Known limitation to mention proactively:** dungeon generation is
  randomized-then-repaired (scatter walls, flood-fill, carve connectivity),
  not a "true" procedural algorithm like BSP room generation or cellular
  automata caves. That's an intentional scope cut, and a natural "what
  would you add next" answer.
- **Deployment note:** this is a local desktop app (Pygame needs a window,
  not a browser), so it doesn't deploy like a web project — worth having
  that distinction ready if it comes up, since your other resume projects
  target Render/Vercel.

## Project structure

```
dungeon_navigator/
├── main.py
├── requirements.txt
├── README.md
├── src/
│   ├── config.py       constants: colors, tile size, tuning knobs
│   ├── grid.py          Node, Grid, dungeon generation
│   ├── pathfinding.py   astar(), dijkstra()
│   ├── entities.py      Entity, Player, Enemy (AI)
│   ├── collision.py     CollisionManager
│   ├── game.py          GameEngine (main loop)
│   └── renderer.py      Renderer (all drawing)
└── tests/
    └── test_pathfinding.py
```
