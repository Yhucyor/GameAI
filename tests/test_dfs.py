import sys
import os

# Đồng bộ hệ thống path giống file test_greedy của bạn
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
# Đổi từ GreedyAgent sang DFSAgent (đảm bảo đường dẫn import chính xác với dự án của bạn)
from agents.algorithms.dfs_agent import DFSAgent 
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_dfs_visualizer():
    # Khởi tạo bản đồ 15x15 để thấy rõ đặc tính đi sâu (thích rẽ nhánh) của DFS
    # Tạo một mê cung có các lối rẽ để DFS bộc lộ tính chất của nó
    walls = set()
    
    # Tạo một bức tường dọc chia đôi map, chỉ để hở một lối đi nhỏ ở góc dưới
    for r in range(0, 12):
        walls.add((r, 7))
        
    state = GameState(
        tom_pos=None,       # Hoặc cat_pos tùy thuộc vào tên biến trong GameState của bạn
        jerry_pos=(2, 4),   # Jerry ở phía bên trái bức tường
        walls=frozenset(walls),
        cheese_pos=(2, 10), # Pho mát ở phía bên phải bức tường
        grid_size=15
    )
    
    # Khởi tạo DFSAgent thay vì GreedyAgent
    agent = DFSAgent()
    
    # Gọi hàm core xử lý DFS
    path = agent._dfs(state)
    visited_log = agent.get_visited_log()
    
    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Depth-First Search (DFS)...")
    print(f"DFS đã duyệt qua tổng cộng: {len(visited_log)} ô trước khi tìm thấy đích.")
    if path:
        print(f"Độ dài đường đi tìm thấy: {len(path)} bước.")
    else:
        print("DFS không tìm thấy đường đi!")
    
    # Chạy animation của Visualizer
    visualizer.animate_search(state, visited_log, path, speed=0.05)
    
    # Vòng lặp giữ cửa sổ Pygame hiển thị sau khi chạy xong animation
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_dfs_visualizer()