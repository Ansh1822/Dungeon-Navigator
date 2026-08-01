"""
AI-Powered Pathfinding & Dungeon Navigator
--------------------------------------------
Entry point. Run with:  python main.py

Controls:
  Arrow keys / WASD   - move player
  1                   - switch enemy AI to A*
  2                   - switch enemy AI to Dijkstra
  R                   - restart with a new dungeon
  Esc                 - quit
"""

from src.game import GameEngine

if __name__ == "__main__":
    engine = GameEngine()
    engine.run()
