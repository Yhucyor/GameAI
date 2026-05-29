import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.greedy_agent import GreedyAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_greedy_visualizer():
    # Khởi tạo bản đồ 15x15 phức tạp hơn một chút để thấy điểm yếu của Greedy
    # Cố tình tạo một bức tường cản đường thẳng (U-shape)
    walls = set()
    # Tường ngang chắn giữa
    for c in range(2, 13):
        walls.add((8, c))
    # Tường dọc hai bên tạo thành hình chữ U hở đáy
    for r in range(4, 9):
        walls.add((r, 2))
        walls.add((r, 12))
        
    state = GameState(
        tom_pos=None,
        jerry_pos=(5, 7),    # Jerry ở trong lòng chữ U
        walls=frozenset(walls),
        cheese_pos=(2, 7),   # Pho mát ở ngay phía trên tường chữ U
        grid_size=15
    )
    
    agent = GreedyAgent()
    path = agent._greedy(state)
    visited_log = agent.get_visited_log()
    
    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Greedy Best-First Search...")
    print(f"Tham lam (Greedy) đã duyệt: {len(visited_log)} ô.")
    
    visualizer.animate_search(state, visited_log, path, speed=0.05)
    
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_greedy_visualizer()
