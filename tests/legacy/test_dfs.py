import sys
import os

# Thêm thư mục 'src' vào sys.path để import
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_1_2_search.dfs_agent import DFSAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_dfs_visualizer():
    # Khởi tạo bản đồ 10x10 có tường chắn
    walls = frozenset([
        (1, 1), (1, 2), (2, 1), (2, 2),
        (5, 5), (5, 6), (5, 7), (6, 5),
        (8, 2), (8, 3), (8, 4)
    ])
    state = GameState(
        tom_pos=None,
        jerry_pos=(0, 0),    # Jerry ở góc trên bên trái
        walls=walls,
        cheese_pos=(9, 9),   # Pho mát ở góc dưới bên phải
        grid_size=10
    )
    
    # 1. Chạy thuật toán DFS (tính toán ngầm trước)
    agent = DFSAgent()
    path = agent._dfs(state)
    visited_log = agent.get_visited_log()
    
    # 2. Khởi tạo Renderer và Visualizer
    renderer = Renderer(cell_size=50, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh DFS loang màu...")
    print(f"DFS đã duyệt: {len(visited_log)} ô.")
    print(f"Độ dài đường đi tìm thấy: {len(path)} ô.")
    
    # 3. Chạy hoạt ảnh
    visualizer.animate_search(state, visited_log, path, speed=0.08)
    
    print("Hoạt ảnh hoàn tất. Vui lòng đóng cửa sổ.")
    
    # 4. Giữ cửa sổ mở để xem kết quả cuối cùng
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_dfs_visualizer()
