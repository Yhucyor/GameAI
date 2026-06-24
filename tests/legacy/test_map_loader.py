import os
import sys
import time

# Sửa lỗi in tiếng Việt trên console Windows
sys.stdout.reconfigure(encoding='utf-8')

# Thêm thư mục gốc và thư mục src vào biến môi trường để Python có thể import được các module
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
src_dir = os.path.join(root_dir, 'src')
sys.path.insert(0, root_dir)
sys.path.insert(0, src_dir)

import pygame
from maps.map_loader import GameMap
from core.game_state import GameState
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_rendering():
    # 1. Đọc file level_1.json thông qua GameMap
    map_path = os.path.join(src_dir, 'maps', 'levels', 'level_1.json')
    print(f"Đang tải map từ: {map_path}")
    game_map = GameMap(map_path)
    
    # 2. Bóc tách dữ liệu từ GameMap ra
    # Lưu ý: Trong UI, hệ trục tọa độ thường dùng (hàng=y, cột=x)
    jerry = game_map.get_entity_by_type('jerry')[0]
    jerry_pos = (jerry.y, jerry.x)
    
    cheese = game_map.get_entity_by_type('cheese')[0]
    cheese_pos = (cheese.y, cheese.x)
    
    tom_list = game_map.get_entity_by_type('enemy_adversarial')
    tom_pos = (tom_list[0].y, tom_list[0].x) if tom_list else None
    
    # Lấy danh sách các bức tường / vật cản (ô có walkable = False)
    walls = set()
    for y, row in enumerate(game_map.grid):
        for x, tile in enumerate(row):
            if not tile.walkable:
                walls.add((y, x))
                
    # 3. Khởi tạo đối tượng GameState (Dữ liệu tĩnh) mà Renderer/Visualizer yêu cầu
    state = GameState(
        tom_pos=tom_pos,
        jerry_pos=jerry_pos,
        walls=frozenset(walls),
        cheese_pos=cheese_pos,
        grid_size=game_map.width
    )
    
    print("Khởi tạo GameState thành công!")
    print(f"Bản đồ: {game_map.info['name']} - {game_map.width}x{game_map.height}")
    
    # 4. Khởi tạo Giao diện đồ họa
    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    
    print("Mở cửa sổ Pygame để vẽ bản đồ...")
    # Vẽ ngay trạng thái tĩnh của lưới
    renderer.draw_state(state, flip=True)
    
    # 5. Vòng lặp chính để giữ cửa sổ không bị tắt ngay lập tức
    running = True
    print("Hãy xem cửa sổ Pygame. Bấm nút [X] trên cửa sổ đồ họa để thoát.")
    while running:
        # Nhận sự kiện từ người dùng (ví dụ: tắt cửa sổ)
        running = renderer.handle_events()
        pygame.time.wait(50) # Giảm tải CPU
        
    renderer.quit()
    print("Đã tắt Visualizer.")

if __name__ == "__main__":
    test_rendering()
