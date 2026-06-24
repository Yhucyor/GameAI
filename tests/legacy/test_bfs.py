import sys
import os

from ui.renderer import Renderer
from ui.visualizer import Visualizer

# Thêm thư mục 'src' vào sys.path để Python nhận diện được các thư mục con 'agents', 'core'
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from agents.algorithms.group_1_2_search.bfs_agent import BFSAgent
from core.game_state import GameState

def test_bfs_manual():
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
    
    agent = BFSAgent()
    path = agent._bfs(state)
    visited_log = agent.get_visited_log()

    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)

    visualizer.animate_search(state, visited_log, path, speed=0.08)

    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)

    renderer.quit()

if __name__ == "__main__":
    test_bfs_manual()