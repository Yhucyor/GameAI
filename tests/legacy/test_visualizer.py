import sys
import os

# Thêm thư mục 'src' vào sys.path để import
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_1_2_search.bfs_agent import BFSAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_visualizer_manual():
    # Khởi tạo bản đồ 10x10 giống hệt như test_renderer.py
    walls = frozenset([
        (1, 1), (1, 2), (2, 1), (2, 2),
        (5, 5), (5, 6), (5, 7), (6, 5),
        (8, 2), (8, 3), (8, 4)
    ])
    state = GameState(
        tom_pos=None,        # Chặng 1 chưa có mèo
        jerry_pos=(0, 0),    # Xuất phát góc trên trái
        walls=walls,
        cheese_pos=(9, 9),   # Đích góc dưới phải
        grid_size=10
    )
    
    # 1. Chạy thuật toán BFS (tính toán ngầm trước)
    agent = BFSAgent()
    # BFS trong file bfs_agent.py đang trả về 1 list các bước đi (path) cho hàm _bfs()
    # Chúng ta phải lấy ra trực tiếp thông qua _bfs() thay vì get_action() để lấy toàn bộ path
    path = agent._bfs(state)
    visited_log = agent.get_visited_log()
    
    # 2. Khởi tạo Renderer và Visualizer
    renderer = Renderer(cell_size=50, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Visualizer loang màu...")
    
    # 3. Chạy hoạt ảnh
    # Animation sẽ tự block (sleep) giữa các khung hình
    visualizer.animate_search(state, visited_log, path, speed=0.03)
    
    print("Hoạt ảnh hoàn tất. Vui lòng đóng cửa sổ.")
    
    # 4. Giữ cửa sổ mở để xem kết quả cuối cùng
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_visualizer_manual()
