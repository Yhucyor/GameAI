import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_3_local_search.local_beam_search_agent import LocalBeamSearchAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_local_beam_search_visualizer():
    # Tạo bản đồ 10x10 có chướng ngại vật cố định
    walls = frozenset([
        (1, 1), (1, 2), (2, 1), (2, 2),
        (4, 5), (5, 5), (6, 5),          # Bức tường chắn ở giữa bản đồ
        (8, 2), (8, 3), (8, 4), (9, 1)
    ])
    
    state = GameState(
        tom_pos=None,
        jerry_pos=(0, 0),     # Góc xuất phát
        walls=walls,
        cheese_pos=(9, 9),   # Miếng Pho mát đích
        grid_size=10
    )
    
    agent = LocalBeamSearchAgent(k=5, max_steps=100)
    # Chạy thuật toán
    _ = agent.get_action(state)
    path = agent._current_path
    visited_log = agent.get_visited_log()
    
    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Local Beam Search...")
    print(f"Thuật toán đã duyệt tổng cộng: {len(visited_log)} ô qua các chùm.")
    if path and path[-1] == state.cheese_pos:
        print(f"Đường đi tìm thấy: {len(path)} bước.")
    else:
        print("Thuật toán thất bại trong việc tìm đường tới Pho mát!")
        
    visualizer.animate_search(state, visited_log, path, speed=0.08)
    
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_local_beam_search_visualizer()
