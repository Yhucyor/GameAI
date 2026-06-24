import sys
import os
import time

# Định vị thư mục root của project và thêm vào sys.path để import các module từ src
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_3_local_search.simple_hill_climbing_agent import HillClimbingAgent

# Import trực tiếp pygame để tự vẽ giao diện hình khối không cần icon
try:
    import pygame
except ImportError:
    print("Vui long cai dat pygame bang lenh: pip install pygame")
    sys.exit(1)

def run_simple_gui(state, visited_log, path):
    """Hàm khởi tạo cửa sổ đồ họa đơn giản tự vẽ bằng Pygame (Không cần icon)"""
    pygame.init()
    
    # Cấu hình kích thước
    CELL_SIZE = 40
    GRID_SIZE = state.grid_size
    WINDOW_SIZE = GRID_SIZE * CELL_SIZE
    
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    # Dòng chuẩn sau khi sửa:
    pygame.display.set_caption("Simple Hill Climbing Visualizer (No Icons)")
    clock = pygame.time.Clock()
    
    # Định nghĩa bảng màu cơ bản
    COLOR_BG = (245, 245, 245)       # Màu nền lưới (Xám nhạt)
    COLOR_GRID = (210, 210, 210)     # Đường kẻ ô
    COLOR_WALL = (60, 64, 67)        # Màu tường (Đen xám)
    COLOR_JERRY = (33, 150, 243)     # Vị trí xuất phát của Jerry (Xanh lam)
    COLOR_CHEESE = (255, 193, 7)     # Miếng Pho mát (Vàng)
    COLOR_VISITED = (178, 223, 219)  # Các ô thuật toán lướt qua (Xanh ngọc nhạt)
    COLOR_PATH = (76, 175, 80)       # Đường đi chốt cuối cùng (Xanh lá)

    # Khởi tạo danh sách các ô sẽ vẽ animation theo thời gian
    animated_visited = []
    
    # Vòng lặp chính của giao diện
    running = True
    log_index = 0
    show_final_path = False
    
    while running:
        # 1. Xử lý sự kiện tắt cửa sổ
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        # 2. Cập nhật logic Animation (Đưa từng ô đã duyệt vào danh sách hiển thị theo thời gian)
        if log_index < len(visited_log):
            animated_visited.append(visited_log[log_index])
            log_index += 1
            time.sleep(0.1) # Tốc độ chạy animation (giây/ô)
        else:
            show_final_path = True # Chạy xong animation duyệt thì hiện đường đi chốt

        # 3. Vẽ toàn bộ giao diện lên màn hình
        screen.fill(COLOR_BG)
        
        # Vẽ các ô đã duyệt qua trong quá trình tìm kiếm (Animation)
        for pos in animated_visited:
            rect = pygame.Rect(pos[1] * CELL_SIZE, pos[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, COLOR_VISITED, rect)

        # Vẽ đường đi thành công cuối cùng (Nếu thuật toán tìm tới đích)
        if show_final_path and path and path[-1] == state.cheese_pos:
            for pos in path:
                rect = pygame.Rect(pos[1] * CELL_SIZE, pos[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, COLOR_PATH, rect)

        # Vẽ các lưới ô vuông
        for x in range(0, WINDOW_SIZE, CELL_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (x, 0), (x, WINDOW_SIZE))
        for y in range(0, WINDOW_SIZE, CELL_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (0, y), (WINDOW_SIZE, y))

        # Vẽ Tường (Walls)
        for r, c in state.walls:
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, COLOR_WALL, rect)
            
        # Vẽ miếng Pho mát (Đích - Khối màu Vàng)
        cr, cc = state.cheese_pos
        cheese_rect = pygame.Rect(cc * CELL_SIZE + 4, cr * CELL_SIZE + 4, CELL_SIZE - 8, CELL_SIZE - 8)
        pygame.draw.rect(screen, COLOR_CHEESE, cheese_rect)

        # Vẽ Jerry (Vị trí xuất phát - Khối màu Xanh lam)
        jr, jc = state.jerry_pos
        jerry_rect = pygame.Rect(jc * CELL_SIZE + 8, jr * CELL_SIZE + 8, CELL_SIZE - 16, CELL_SIZE - 16)
        pygame.draw.rect(screen, COLOR_JERRY, jerry_rect)

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

def test_hill_climbing_simple_gui():
    # Bản đồ 10x10 có chướng ngại vật cố định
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

    # Chạy thuật toán lấy log
    agent = HillClimbingAgent()
    _ = agent.get_action(state)
    
    visited_log = agent.get_visited_log()
    path = getattr(agent, '_current_path', [])

    print("📊 KẾT QUẢ THUẬT TOÁN:")
    print(f"-> Số ô đã khảo sát: {len(visited_log)}")
    if path and path[-1] == state.cheese_pos:
        print("-> Trạng thái: THÀNH CÔNG tìm được Pho mát!")
    else:
        print("-> Trạng thái: THẤT BẠI (Bị kẹt ở cực trị cục bộ do vướng tường).")

    # Gọi giao diện đồ họa tự vẽ bằng khối màu không cần icon hình ảnh bên ngoài
    run_simple_gui(state, visited_log, path)

if __name__ == "__main__":
    test_hill_climbing_simple_gui()