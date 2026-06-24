import sys
import os

# Thêm thư mục 'src' vào sys.path để import
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_1_2_search.a_star_agent import AStarAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_astar_visualizer():
    # Khởi tạo bản đồ lưới 10x10
    walls = frozenset([
        (2, 0), (2, 1), (2, 2), (2, 3),
        (5, 5), (5, 6), (5, 7)
    ])
    
    # Thiết lập từ điển chi phí (costs) cho từng ô
    # Cố tình tạo một vùng đầm lầy (mud) màu xám đậm có chi phí cực cao (15.0) cản đường thẳng đi đến pho mát.
    # A* sẽ chủ động chọn đi đường vòng có chi phí thấp (1.0) thay vì đi thẳng qua đầm lầy.
    costs = {}
    for r in range(0, 2):
        for c in range(2, 6):
            costs[(r, c)] = 15.0  # Các ô bùn lầy cản đường thẳng từ (0, 0) đến (0, 8)
            
    state = GameState(
        tom_pos=None,
        jerry_pos=(0, 0),      # Xuất phát từ góc trên trái
        walls=walls,
        cheese_pos=(0, 8),     # Đích ở góc trên phải
        grid_size=10,
        costs=costs
    )
    
    # 1. Chạy thuật toán A* (tính toán ngầm trước)
    agent = AStarAgent()
    path = agent._astar(state)
    visited_log = agent.get_visited_log()
    
    # 2. Khởi tạo Renderer và Visualizer
    renderer = Renderer(cell_size=50, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh A* loang màu...")
    print(f"A* đã duyệt: {len(visited_log)} ô.")
    print(f"Số bước của đường đi: {len(path)} ô.")
    
    # Tính tổng chi phí thực tế của đường đi
    total_cost = 0.0
    if len(path) > 1:
        for pos in path[1:]:
            total_cost += state.get_cost(pos)
    print(f"Tổng chi phí đường đi tìm được: {total_cost}")
    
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
    test_astar_visualizer()
