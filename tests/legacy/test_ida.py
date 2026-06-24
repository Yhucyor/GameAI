import sys
import os

# Đồng bộ hệ thống path trong dự án của bạn
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
# Import IDAStarAgent vừa triển khai
from agents.algorithms.group_1_2_search.idastar_agent import IDAStarAgent 
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_idastar_visualizer():
    # Khởi tạo bản đồ 13x13 để dễ dàng quan sát các bước nhảy ngưỡng (Threshold)
    walls = set()
    
    # Tạo một bức tường chữ L ngược chắn đường đi thẳng của Chuột
    # Buộc thuật toán phải tìm đường đi vòng qua phía trên hoặc phía dưới
    for c in range(2, 10):
        walls.add((6, c)) # Tường ngang ở giữa bản đồ
    for r in range(3, 7):
        walls.add((r, 9)) # Tường dọc chặn lối bên phải
        
    state = GameState(
        tom_pos=None,       # Hoặc cat_pos tùy cấu trúc GameState hiện tại
        jerry_pos=(8, 3),   # Jerry ở góc dưới bên trái bức tường
        walls=frozenset(walls),
        cheese_pos=(2, 11), # Pho mát ở góc trên bên phải, phía sau bức tường
        grid_size=13
    )
    
    agent = IDAStarAgent()
    
    # Gọi hàm xử lý tìm đường IDA*
    path = agent._ida_star(state)
    visited_log = agent.get_visited_log()
    
    renderer = Renderer(cell_size=45, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Iterative Deepening A* (IDA*)...")
    print(f"IDA* đã duyệt tổng cộng: {len(visited_log)} lượt ô (bao gồm các lượt reset ngưỡng).")
    
    if path:
        print(f"Đường đi tối ưu tìm thấy: {len(path)} bước.")
    else:
        print("IDA* không tìm thấy đường đi đến miếng phô mai!")
        
    # Chạy animation vẽ tiến trình tìm kiếm
    # Để speed = 0.06 để bạn nhìn thấy rõ các đợt "quét hướng đích" rồi nhấp nháy reset khi đổi ngưỡng
    visualizer.animate_search(state, visited_log, path, speed=0.06)
    
    # Vòng lặp giữ cửa sổ Pygame hiển thị sau khi chạy xong animation
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_idastar_visualizer()