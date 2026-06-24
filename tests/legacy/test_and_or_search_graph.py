import sys
import os

# Thêm thư mục 'src' vào sys.path để Python nhận diện được các package con
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Cấu hình UTF-8 cho console Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except AttributeError:
    pass

from core.game_state import GameState
from core.action import Action
from agents.algorithms.group_4_complex_environments.and_or_search_graph_agent import AndOrSearchGraphAgent

def test_and_or_search_graph():
    print("=" * 80)
    print("   BÀI KIỂM THỬ: THUẬT TOÁN AND-OR SEARCH GRAPH")
    print("   Môi trường: Grid 6x6 đơn giản với lối đi rẽ nhánh")
    print("   Đặc điểm: Xử lý bất định (gió/trượt) với conditional plan")
    print("=" * 80)
    
    # Thiết lập bản đồ 6x6 ĐẠN GIẢN
    # Đặc điểm thiết kế:
    # 1. Có ngã ba/ngã tư để tạo nhiều lựa chọn (OR nodes)
    # 2. Đường đi không quá dài (tránh vòng lặp vô hạn)
    # 3. Có chướng ngại vật buộc phải đi vòng
    # 4. Gió thổi tạo bất định (AND nodes)
    
    walls = frozenset([
        # Tường chữ L ở giữa map (tạo 2 lối đi khác nhau)
        (2, 2), (2, 3),
        (3, 3),
        # Tường nhỏ bổ sung
        (1, 4),
        (4, 1)
    ])
    
    # Jerry xuất phát góc dưới trái (5, 0)
    # Phô mai ở góc trên phải (0, 5)
    # Có 2 cách đi chính: đi trên hoặc đi dưới tường chữ L
    state = GameState(
        jerry_pos=(5, 0),
        jerry_hp=3,
        jerry_max_hp=3,
        jerry_stunned_turns=0,
        enemies=(),
        walls=walls,
        cheese_pos=(0, 5),
        grid_size=6
    )
    
    print(f"[*] Vị trí xuất phát: Jerry tại {state.jerry_pos}")
    print(f"[*] Vị trí mục tiêu: Cheese tại {state.cheese_pos}")
    print(f"[*] Kích thước map: {state.grid_size}x{state.grid_size}")
    print(f"[*] Số tường: {len(walls)} ô")
    
    print("\n" + "-" * 60)
    print("MAP LAYOUT (J=Jerry, C=Cheese, X=Wall, .=Empty):")
    print("-" * 60)
    for r in range(state.grid_size):
        row_str = f"Row {r}: "
        for c in range(state.grid_size):
            if (r, c) == state.jerry_pos:
                row_str += "J "
            elif (r, c) == state.cheese_pos:
                row_str += "C "
            elif (r, c) in walls:
                row_str += "X "
            else:
                row_str += ". "
        print(row_str)
    print("-" * 60)
    
    agent = AndOrSearchGraphAgent()
    
    print("\n[BƯỚC 1] Chạy AND-OR Graph Search...")
    print("          • OR node: Chọn hành động (UP/DOWN/LEFT/RIGHT)")
    print("          • AND node: Xử lý kết quả bất định (success / slip)")
    
    # Lập kế hoạch có điều kiện
    plan = agent._and_or_graph_search(state)
    visited_log = agent.get_visited_log()
    
    if plan is None:
        print("\n❌ Không tìm thấy kế hoạch!")
        print("   Thuật toán không tìm được đường đi hợp lệ.")
        sys.exit(1)
        
    print(f"✅ Tìm thấy conditional plan!")
    print(f"    → Hành động đầu tiên: {plan[0].name}")
    
    # Phân tích cấu trúc plan
    print(f"\n[PHÂN TÍCH PLAN]")
    print(f"    → Loại plan: Conditional Plan (AND-OR Tree)")
    print(f"    → Cấu trúc: [Action, Dict[outcome -> subplan]]")
    
    # Đếm số actions trong plan
    def count_actions(p):
        if not p or p == "LOOP" or not isinstance(p, list):
            return 0
        if len(p) == 2:
            action, outcomes = p
            return 1 + sum(count_actions(sub) for sub in outcomes.values() if sub != "LOOP")
        return 0
    
    action_count = count_actions(plan)
    print(f"    → Số actions trong cây: {action_count}")
    print(f"    → Nodes đã duyệt: {len(visited_log)}")

    # Mô phỏng 3 kịch bản
    print("\n[BƯỚC 2] Mô phỏng với các mức độ bất định:")
    
    steps_a = run_simulation(agent, state, slip_probability=0.0, verbose=False)
    steps_b = run_simulation(agent, state, slip_probability=0.15, verbose=False)
    steps_c = run_simulation(agent, state, slip_probability=0.3, verbose=False)
    
    # Test verbose mode với kịch bản A để xem chi tiết
    print("\n[CHI TIẾT MỘT SIMULATION - Kịch bản A]")
    run_simulation(agent, state, slip_probability=0.0, verbose=True)

    # Tổng kết
    print("\n" + "=" * 70)
    print("                      KẾT QUẢ KIỂM THỬ")
    print("=" * 70)
    print(f" Nodes đã duyệt:                      {len(visited_log):>6}")
    print("-" * 70)
    print(f" Kịch bản A (slip 0%):                {steps_a if steps_a else 'FAIL':>6}")
    print(f" Kịch bản B (slip 15%):               {steps_b if steps_b else 'FAIL':>6}")
    print(f" Kịch bản C (slip 30%):               {steps_c if steps_c else 'FAIL':>6}")
    print("=" * 70)
    
    # Đánh giá
    if steps_a and steps_b and steps_c:
        print("\n✅ SUCCESS: Xử lý tốt mọi mức độ bất định!")
        print(f"   Chênh lệch: {max(steps_a,steps_b,steps_c) - min(steps_a,steps_b,steps_c)} bước")
    elif steps_a:
        print("\n⚠️  PARTIAL: Chỉ hoạt động tốt với điều kiện lý tưởng")
    else:
        print("\n❌ FAIL: Không tìm được lộ trình")
    print("=" * 70)

    # 3. Vẽ đồ họa Pygame (Chỉ vẽ khi không ở trong môi trường chạy test tự động/headless)
    if os.environ.get('SDL_VIDEODRIVER') != 'dummy':
        try:
            import pygame
            from ui.renderer import Renderer
            from ui.visualizer import Visualizer
            
            print("\n[BƯỚC 3] Visualization")
            
            renderer = Renderer(cell_size=90, grid_size=state.grid_size)
            visualizer = Visualizer(renderer)
            clock = pygame.time.Clock()
            
            path_taken = agent._extract_primary_path(plan, state.jerry_pos)
            print(f" → Đường đi chính: {len(path_taken)} bước")
            
            visualizer.animate_search(state, visited_log, path_taken, "AND-OR Search", True, clock)
            
            running = True
            while running:
                running = renderer.handle_events()
                clock.tick(30)
            renderer.quit()
        except ImportError:
            print("\n⚠️  Pygame không khả dụng")
        except Exception as e:
            print(f"\n⚠️  Lỗi visualization: {e}")
    else:
        print("\n⚠️  Headless mode, bỏ qua visualization")

def run_simulation(agent, initial_state, slip_probability=0.0, verbose=False):
    """Mô phỏng Jerry thực thi conditional plan với bất định."""
    import random
    random.seed(42)
    
    # Reset agent - QUAN TRỌNG: phải reset đúng cách
    agent.plan = None
    agent.current_plan_node = None
    if hasattr(agent, '_last_pos'):
        delattr(agent, '_last_pos')
    if hasattr(agent, '_last_action'):
        delattr(agent, '_last_action')
    
    curr_state = initial_state
    steps = 0
    max_steps = 50
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"SIMULATION: slip_probability={slip_probability*100:.0f}%")
        print(f"{'='*60}")
    
    while not curr_state.is_win() and steps < max_steps:
        action = agent.get_action(curr_state)
        
        if action == Action.STAY:
            if verbose:
                print(f"Step {steps+1}: Agent returned STAY (no plan)")
            break
        
        is_slip = random.random() < slip_probability
        
        if is_slip and action != Action.STAY:
            next_pos = curr_state.jerry_pos
            if verbose:
                print(f"Step {steps+1}: {action.name} → SLIP! Stay at {next_pos}")
        else:
            r, c = curr_state.jerry_pos
            dr, dc = 0, 0
            if action == Action.UP: dr = -1
            elif action == Action.DOWN: dr = 1
            elif action == Action.LEFT: dc = -1
            elif action == Action.RIGHT: dc = 1
            
            nr, nc = r + dr, c + dc
            if 0 <= nr < curr_state.grid_size and 0 <= nc < curr_state.grid_size and (nr, nc) not in curr_state.walls:
                next_pos = (nr, nc)
            else:
                next_pos = curr_state.jerry_pos
            
            if verbose:
                if next_pos == curr_state.jerry_pos:
                    print(f"Step {steps+1}: {action.name} → WALL! Stay at {next_pos}")
                else:
                    print(f"Step {steps+1}: {action.name} → Move to {next_pos}")
            
        curr_state = curr_state.apply_jerry_state(next_pos)
        steps += 1
    
    if verbose:
        if curr_state.is_win():
            print(f"✅ SUCCESS in {steps} steps")
        else:
            print(f"❌ FAILED after {steps} steps")
        
    return steps if curr_state.is_win() else None

if __name__ == "__main__":
    test_and_or_search_graph()
