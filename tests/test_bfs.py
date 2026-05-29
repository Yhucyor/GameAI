import sys
import os

# Thêm thư mục 'src' vào sys.path để Python nhận diện được các thư mục con 'agents', 'core'
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from agents.algorithms.bfs_agent import BFSAgent
from core.game_state import GameState

def test_bfs_manual():
    # Tạo một bản đồ 5x5 đơn giản
    # Jerry ở (0, 0), Pho mát ở (4, 4)
    walls = frozenset([(1, 1), (1, 2), (2, 1), (2, 2)])
    state = GameState(
        tom_pos=(0, 4),
        jerry_pos=(0, 0),
        walls=walls,
        cheese_pos=(4, 4),
        grid_size=5
    )
    
    agent = BFSAgent()
    
    print(f"--- TEST MAP 5x5 ---")
    print(f"Jerry at: {state.jerry_pos}")
    print(f"Cheese at: {state.cheese_pos}")
    print(f"Walls at: {state.walls}")
    print("-" * 25)
    
    # Tìm kiếm đường đi
    action = agent.get_action(state)
    
    print(f"-> Next action for Jerry: {action}")
    print(f"-> BFS algorithm visited {len(agent.get_visited_log())} cells.")
    print(f"-> Visited Log order: {agent.get_visited_log()}")

if __name__ == "__main__":
    test_bfs_manual()