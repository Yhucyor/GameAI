import sys
import os

# Đồng bộ hệ thống path giống các file test trước của bạn
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
# Import IDSAgent vừa viết
from agents.algorithms.ids_agent import IDSAgent 
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_ids_visualizer():
    # Khởi tạo bản đồ 11x11 để dễ quan sát các tầng lặp của IDS
    walls = set()
    
    # Tạo một bức tường chắn ngang, chỉ để hở 2 lối:
    # Lối 1 (Gần): Ở vị trí cột 3 (chỉ tốn vài bước là tới đích)
    # Lối 2 (Xa): Ở tận góc biên cột 10
    for c in range(0, 11):
        if c != 3 and c != 10:
            walls.add((5, c)) # Bức tường nằm ngang ở hàng số 5
        
    state = GameState(
        tom_pos=None,       # Hoặc cat_pos tùy cấu trúc GameState
        jerry_pos=(2, 3),   # Jerry ở phía trên bức tường
        walls=frozenset(walls),
        cheese_pos=(8, 3), # Pho mát ở ngay phía dưới, đối diện qua lối đi gần
        grid_size=11
    )
    
    # Khởi tạo IDSAgent
    agent = IDSAgent()
    
    # Gọi hàm core xử lý IDS
    path = agent._ids(state)
    visited_log = agent.get_visited_log()
    
    renderer = Renderer(cell_size=50, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Iterative Deepening Search (IDS)...")
    print("Mẹo quan sát: Bạn sẽ thấy Chuột quét đi quét lại các ô xung quanh và rộng dần ra!")
    print(f"IDS đã chạy qua tổng cộng: {len(visited_log)} lượt ô (bao gồm cả các lượt lặp tầng).")
    
    if path:
        print(f"Đường đi tối ưu ngắn nhất tìm thấy: {len(path)} bước.")
    else:
        print("IDS không tìm thấy đường đi!")
    
    # Chạy animation của Visualizer
    # Để speed thấp một chút (0.08) để bạn kịp nhìn thấy các "lần lặp" (nhấp nháy làm mới của các tầng depth)
    visualizer.animate_search(state, visited_log, path, speed=0.08)
    
    # Vòng lặp giữ cửa sổ Pygame
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_ids_visualizer()