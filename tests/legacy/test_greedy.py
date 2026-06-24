import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_1_2_search.greedy_agent import GreedyAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_greedy_visualizer():
    walls = frozenset([
        (1, 1), (1, 2), (2, 1), (2, 2),
        (5, 5), (5, 6), (5, 7), (6, 5),
        (8, 2), (8, 3), (8, 4), (9, 1)
    ])
    state = GameState(
        tom_pos=None,
        jerry_pos=(0, 0),    # Jerry ở góc trên bên trái
        walls=walls,
        cheese_pos=(9, 9),   # Pho mát ở góc dưới bên phải
        grid_size=10
    )

    agent = GreedyAgent()
    path = agent._greedy(state)
    visited_log = agent.get_visited_log()

    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)

    print("Đang hiển thị hoạt ảnh Greedy Best-First Search...")
    print(f"Tham lam (Greedy) đã duyệt: {len(visited_log)} ô.")

    visualizer.animate_search(state, visited_log, path, speed=0.08)

    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)

    renderer.quit()

if __name__ == "__main__":
    test_greedy_visualizer()
