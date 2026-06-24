import sys
import os

# Thêm thư mục 'src' vào sys.path để import
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Cấu hình UTF-8 cho console Windows
sys.stdout.reconfigure(encoding='utf-8')

from core.game_state import GameState
from agents.algorithms.group_4_complex_environments.no_observation_agent import NoObservationAgent
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_no_observation_visualizer():
    # Thiết lập bản đồ nhỏ 5x5 để không gian Belief State nhỏ và thuật toán tìm kiếm hội tụ nhanh
    walls = frozenset([
        (1, 1), (1, 2),
        (3, 1), (3, 3)
    ])
    
    # Jerry thực tế xuất phát ở (4, 0) và phô mai ở (4, 4)
    # Tuy nhiên, Jerry (NoObservationAgent) không hề biết tọa độ thực tế này lúc đầu.
    state = GameState(
        jerry_pos=(4, 0),
        jerry_hp=3,
        jerry_max_hp=3,
        jerry_stunned_turns=0,
        enemies=(),
        walls=walls,
        cheese_pos=(4, 4),
        grid_size=5
    )
    
    agent = NoObservationAgent()
    
    print("--- 1. BẮT ĐẦU TÌM KIẾM CONFORMANT PLAN (MÔ PHỎNG NGOẠI TUYẾN) ---")
    print("Jerry đang chạy Greedy Best-First Search trên không gian Belief State để định vị bản thân...")
    
    # Chạy thuật toán tìm chuỗi hành động định vị & di chuyển đến đích
    plan = agent._find_conformant_plan(state)
    visited_log = agent.get_visited_log()
    
    print(f"-> Thuật toán tìm kiếm đã duyệt: {len(visited_log)} Belief States.")
    if plan:
        print(f"-> Tìm thấy kế hoạch gồm {len(plan)} bước hành động:")
        print("   " + ", ".join([act.name for act in plan]))
    else:
        print("-> Thất bại: Không tìm thấy kế hoạch định vị thích hợp.")
        return

    # 2. Tính toán đường đi thực tế của Jerry theo kế hoạch để vẽ lên giao diện
    current_pos = state.jerry_pos
    path_taken = [current_pos]
    for action in plan:
        r, c = current_pos
        dr, dc = 0, 0
        if action.name == "UP": dr = -1
        elif action.name == "DOWN": dr = 1
        elif action.name == "LEFT": dc = -1
        elif action.name == "RIGHT": dc = 1
        
        nr, nc = r + dr, c + dc
        if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
            current_pos = (nr, nc)
        path_taken.append(current_pos)

    # 3. Khởi tạo Renderer và Visualizer để xem hoạt ảnh
    renderer = Renderer(cell_size=80, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    clock = __import__('pygame').time.Clock()
    
    print("\n--- 2. HIỂN THỊ HOẠT ẢNH BẰNG PYGAME ---")
    print("Đang vẽ quá trình tìm kiếm Belief State...")
    if os.environ.get('SDL_VIDEODRIVER') != 'dummy':
        # Minh họa các ô được thuật toán loang qua trong quá trình suy nghĩ, sau đó vẽ đường đi thực tế đến phô mai
        visualizer.animate_search(state, visited_log, path_taken, "NoObservationAgent", True, clock)
    else:
        print("[Headless] Bỏ qua hoạt ảnh Pygame trong chế độ dummy.")
        
    print("Hoạt ảnh hoàn tất. Vui lòng đóng cửa sổ để kết thúc test.")
    
    # 4. Giữ cửa sổ mở để xem kết quả cuối cùng
    running = True
    if os.environ.get('SDL_VIDEODRIVER') == 'dummy':
        running = False
        
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_no_observation_visualizer()
