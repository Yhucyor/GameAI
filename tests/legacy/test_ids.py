import sys
import os
import time

# Đồng bộ hệ thống path giống các file test trước của bạn
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
# Import HillClimbingAgent
from agents.algorithms.group_3_local_search.simple_hill_climbing_agent import HillClimbingAgent

# Tự tạo bộ Renderer/Visualizer bằng Pygame trực tiếp để không cần nạp file hình ảnh (icon)
try:
    import pygame
except ImportError:
    print("Vui long cai dat pygame bang lenh: pip install pygame")
    sys.exit(1)

def run_custom_gui(state, visited_log, path):
    """Hàm chạy đồ họa độc lập, tự vẽ các ô vuông màu sắc không cần icon."""
    pygame.init()
    CELL_SIZE = 50
    GRID_SIZE = state.grid_size
    WINDOW_SIZE = GRID_SIZE * CELL_SIZE
    
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Simple Hill Climbing Test Visualizer (No Icons)")
    clock = pygame.time.Clock()
    
    # Định nghĩa bảng màu trực quan
    COLOR_BG = (245, 245, 245)       # Nền lưới
    COLOR_GRID = (215, 215, 215)     # Đường kẻ lưới
    COLOR_WALL = (50, 50, 50)        # Tường chắn (Xám đậm)
    COLOR_JERRY = (33, 150, 243)     # Jerry xuất phát (Xanh lam)
    COLOR_CHEESE = (255, 193, 7)     # Pho mát đích (Vàng)
    COLOR_VISITED = (255, 138, 101)  # Ô đang duyệt/đã đi qua (Cam nhạt)
    COLOR_PATH = (76, 175, 80)       # Đường đi chốt cuối cùng (Xanh lá)

    animated_visited = []
    log_index = 0
    show_final_path = False
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        # Xử lý hoạt ảnh hiển thị từng bước đi của Leo Đồi
        if log_index < len(visited_log):
            animated_visited.append(visited_log[log_index])
            log_index += 1
            time.sleep(0.15) # Tốc độ bước đi của chuột
        else:
            show_final_path = True

        # Vẽ nền
        screen.fill(COLOR_BG)
        
        # Vẽ lịch sử các ô Jerry đã bước qua
        for pos in animated_visited:
            rect = pygame.Rect(pos[1] * CELL_SIZE, pos[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, COLOR_VISITED, rect)

        # Vẽ đường đi chốt nếu tìm tới đích
        if show_final_path and path and path[-1] == state.cheese_pos:
            for pos in path:
                rect = pygame.Rect(pos[1] * CELL_SIZE, pos[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, COLOR_PATH, rect)

        # Vẽ lưới tọa độ
        for x in range(0, WINDOW_SIZE, CELL_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (x, 0), (x, WINDOW_SIZE))
        for y in range(0, WINDOW_SIZE, CELL_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (0, y), (WINDOW_SIZE, y))

        # Vẽ tường chắn
        for r, c in state.walls:
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, COLOR_WALL, rect)
            
        # Vẽ Pho mát (Đích)
        cr, cc = state.cheese_pos
        pygame.draw.rect(screen, COLOR_CHEESE, pygame.Rect(cc * CELL_SIZE + 5, cr * CELL_SIZE + 5, CELL_SIZE - 10, CELL_SIZE - 10))

        # Vẽ Jerry (Gốc)
        jr, jc = state.jerry_pos
        pygame.draw.rect(screen, COLOR_JERRY, pygame.Rect(jc * CELL_SIZE + 10, jr * CELL_SIZE + 10, CELL_SIZE - 20, CELL_SIZE - 20))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

def test_hill_climbing_visualizer():
    # Khởi tạo bản đồ 11x11 tương tự như file test IDS
    walls = set()
    
    # KỊCH BẢN BẪY CỰC TRỊ CỤC BỘ (LOCAL OPTIMUM):
    # Tạo một bức tường hình chữ U ngược chắn ngay trước mặt Pho mát.
    # Jerry ở (2, 5), Pho mát ở (8, 5). Đường thẳng ngắn nhất bị chặn ở hàng số 5.
    # Muốn tới đích, Jerry buộc phải đi vòng sang trái (cột 1) hoặc phải (cột 9).
    # Tuy nhiên vì "tham lam ngắn hạn", Jerry sẽ lao thẳng vào lòng chữ U tại (4, 5) và bị kẹt!
    for c in range(2, 9):
        walls.add((5, c)) # Đáy chữ U nằm ngang hàng số 5
    walls.add((4, 2))     # Cánh trái chữ U
    walls.add((4, 8))     # Cánh phải chữ U
        
    state = GameState(
        tom_pos=None,
        jerry_pos=(2, 5),   # Chuột Jerry ở trên cao, chính giữa
        walls=frozenset(walls),
        cheese_pos=(8, 5), # Miếng pho mát ở dưới, đối diện qua bức tường chữ U
        grid_size=11
    )
    
    # Khởi tạo Agent Hill Climbing
    agent = HillClimbingAgent()
    
    # Chạy thuật toán lấy action để sinh log bên trong
    _ = agent.get_action(state)
    
    # Lấy dữ liệu đường đi và log duyệt từ Agent
    visited_log = agent.get_visited_log()
    path = getattr(agent, '_current_path', [])
    
    print("Đang hiển thị hoạt ảnh Simple Hill Climbing Search...")
    print("Mẹo quan sát: Bạn sẽ thấy Chuột đi thẳng một mạch xuống theo đường chim bay hướng về Pho mát.")
    print(f"Hill Climbing đã duyệt qua: {len(visited_log)} ô.")
    
    if path and path[-1] == state.cheese_pos:
        print(f"🎉 Thành công! Tìm thấy đường đi dài {len(path)} bước.")
    else:
        print(f"🛑 Bị kẹt! Jerry lao vào ngõ cụt tại vị trí {path[-1] if path else 'gốc'} và đứng im do dính Local Optimum.")

    # Chạy giao diện đồ họa tự vẽ mô phỏng thuật toán
    run_custom_gui(state, visited_log, path)

if __name__ == "__main__":
    test_hill_climbing_visualizer()