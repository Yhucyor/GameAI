import sys
import os
import time

# Thêm thư mục 'src' vào sys.path để import
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from ui.renderer import Renderer

def test_renderer_manual():
    # 1. Khởi tạo một trạng thái GameState mô phỏng (Map 10x10)
    walls = frozenset([
        (1, 1), (1, 2), (2, 1), (2, 2),
        (5, 5), (5, 6), (5, 7), (6, 5),
        (8, 2), (8, 3), (8, 4)
    ])
    
    state = GameState(
        tom_pos=(0, 9),      # Tom ở góc phải trên
        jerry_pos=(0, 0),    # Jerry ở góc trái trên
        walls=walls,
        cheese_pos=(9, 9),   # Pho mát ở góc phải dưới
        grid_size=10
    )
    
    # 2. Khởi tạo giao diện hiển thị
    # cell_size=50 (mỗi ô 50x50 pixel), grid_size=10 (lưới 10x10 ô)
    renderer = Renderer(cell_size=50, grid_size=state.grid_size)
    
    print("Đang hiển thị cửa sổ Pygame... (Đóng cửa sổ để kết thúc)")
    
    # 3. Vòng lặp chính của ứng dụng
    running = True
    clock = __import__('pygame').time.Clock()
    
    while running:
        # Xử lý các sự kiện (ví dụ: người dùng nhấn nút X để tắt)
        running = renderer.handle_events()
        
        # Vẽ lại màn hình dựa trên state hiện tại
        renderer.draw_state(state)
        
        # Giới hạn 30 FPS để không tốn CPU
        clock.tick(30)
        
    renderer.quit()
    print("Đã đóng giao diện Pygame.")

if __name__ == "__main__":
    test_renderer_manual()
