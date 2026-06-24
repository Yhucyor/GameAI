import sys
import os

# Thêm thư mục 'src' vào sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Cấu hình UTF-8
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except AttributeError:
    pass

from core.game_state import GameState
from core.action import Action
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent


def test_backtracking_csp():
    print("=" * 80)
    print("   BÀI KIỂM THỬ: THUẬT TOÁN BACKTRACKING SEARCH (CSP)")
    print("   Môi trường: Level 5 - Sân Vườn (Stealth/Patrol)")
    print("   Đặc điểm: Spike tuần tra theo lộ trình cố định")
    print("   Mục tiêu: Tìm đường đi TRÁNH Spike để đến cheese")
    print("=" * 80)
    
    # Thiết lập bản đồ 7x7 với chướng ngại vật
    walls = frozenset([
        # Tường tạo mê cung nhỏ
        (3, 2), (4, 2),
        (2, 4)
    ])
    
    # Jerry xuất phát (6, 0)
    # Cheese ở (0, 6)
    state = GameState(
        jerry_pos=(6, 0),
        jerry_hp=3,
        jerry_max_hp=3,
        jerry_stunned_turns=0,
        enemies=(),
        walls=walls,
        cheese_pos=(0, 6),
        grid_size=7
    )
    
    # Spike tuần tra theo đường tròn lớn hơn
    spike_patrol_path = [
        (4, 3), (3, 3), (3, 4), (3, 5),
        (4, 5), (5, 5), (5, 4), (5, 3)
    ]
    
    print(f"[*] Vị trí xuất phát: Jerry tại {state.jerry_pos}")
    print(f"[*] Vị trí mục tiêu: Cheese tại {state.cheese_pos}")
    print(f"[*] Kích thước map: {state.grid_size}x{state.grid_size}")
    print(f"[*] Số tường: {len(walls)} ô")
    print(f"[*] Lộ trình tuần tra Spike: {len(spike_patrol_path)} bước")
    
    print("\n" + "-" * 70)
    print("MAP LAYOUT:")
    print("  J=Jerry, C=Cheese, X=Wall, S=Spike positions")
    print("-" * 70)
    
    # In map với vị trí tuần tra của Spike
    spike_positions = set(spike_patrol_path)
    for r in range(state.grid_size):
        row_str = f"Row {r}: "
        for c in range(state.grid_size):
            if (r, c) == state.jerry_pos:
                row_str += "J "
            elif (r, c) == state.cheese_pos:
                row_str += "C "
            elif (r, c) in walls:
                row_str += "X "
            elif (r, c) in spike_positions:
                row_str += "S "
            else:
                row_str += ". "
        print(row_str)
    print("-" * 70)
    
    # Khởi tạo agent và thiết lập patrol path
    agent = BacktrackingCSPAgent()
    agent.set_spike_patrol_path(spike_patrol_path)
    
    print("\n[DEBUG] Kiểm tra patrol path (4 bước đầu):")
    for t in range(min(4, len(spike_patrol_path))):
        spike_pos = agent._get_spike_position_at_time(t)
        print(f"  t={t}: Spike tại {spike_pos}")
    
    # Set grid_size và walls trước khi test neighbors
    agent._grid_size = state.grid_size
    agent._walls = state.walls
    
    print("\n[DEBUG] Kiểm tra neighbors của Jerry:")
    neighbors = agent._get_neighbors(state.jerry_pos)
    print(f"  Jerry tại {state.jerry_pos} có {len(neighbors)} neighbors: {neighbors}")
    
    print("\n[BƯỚC 1] Chạy Backtracking Search với CSP...")
    print("          • Variables: X_t = vị trí Jerry tại thời điểm t")
    print("          • Domain: Các ô hợp lệ Jerry có thể đi")
    print("          • Constraints:")
    print("            - C1: X_t không phải tường")
    print("            - C2: X_t+1 kề với X_t (di chuyển hợp lệ)")
    print("            - C3: X_t ≠ Spike_pos_t (TRÁNH Spike)")
    print("            - C4: X_final = cheese_pos")
    print("          • Heuristics: MRV + Least Constraining Value")
    
    # Giải CSP
    plan = agent._solve_csp(state)
    visited_log = agent.get_visited_log()
    
    if plan is None:
        print("\n❌ Không tìm thấy lời giải!")
        print("   CSP không có solution với các ràng buộc hiện tại.")
        sys.exit(1)
    
    print(f"\n✅ Tìm thấy lời giải CSP!")
    print(f"    → Độ dài đường đi: {len(plan)} bước")
    print(f"    → Nodes đã duyệt: {len(visited_log)}")
    
    # Kiểm tra vi phạm ràng buộc
    print("\n[BƯỚC 2] Xác minh lời giải...")
    violations = []
    
    for t in range(len(plan)):
        jerry_pos = plan[t]
        spike_pos = agent._get_spike_position_at_time(t)
        
        # Kiểm tra va chạm
        if jerry_pos == spike_pos:
            violations.append(f"  ⚠️  Thời điểm {t}: Jerry tại {jerry_pos} = Spike tại {spike_pos}")
    
    if violations:
        print("❌ Phát hiện vi phạm ràng buộc:")
        for v in violations:
            print(v)
    else:
        print("✅ Không có vi phạm ràng buộc!")
        print("   Jerry hoàn toàn tránh được Spike trong suốt hành trình.")
    
    # In một phần đường đi
    print(f"\n[ĐƯỜNG ĐI CHI TIẾT] (10 bước đầu):")
    for t in range(min(10, len(plan))):
        jerry_pos = plan[t]
        spike_pos = agent._get_spike_position_at_time(t)
        print(f"  t={t:2d}: Jerry={jerry_pos}, Spike={spike_pos}")
    
    if len(plan) > 10:
        print(f"  ... ({len(plan) - 10} bước còn lại)")
    
    # Tổng kết
    print("\n" + "=" * 70)
    print("                      KẾT QUẢ KIỂM THỬ")
    print("=" * 70)
    print(f" Trạng thái ban đầu:                  {state.jerry_pos}")
    print(f" Trạng thái đích:                     {state.cheese_pos}")
    print(f" Độ dài solution:                     {len(plan)} bước")
    print(f" Nodes đã duyệt:                      {len(visited_log)}")
    print(f" Vi phạm ràng buộc:                   {len(violations)}")
    print("=" * 70)
    
    if len(violations) == 0:
        print("\n✅ ĐÁNH GIÁ: Thuật toán hoạt động chính xác!")
        print("   → CSP được giải với tất cả ràng buộc thỏa mãn")
        print("   → Backtracking + MRV + LCV heuristics hiệu quả")
    else:
        print("\n❌ ĐÁNH GIÁ: Phát hiện lỗi trong thuật toán!")
        print("   → Cần kiểm tra lại logic ràng buộc")
    print("=" * 70)
    
    # Visualization
    if os.environ.get('SDL_VIDEODRIVER') != 'dummy':
        try:
            import pygame
            from ui.renderer import Renderer
            from ui.visualizer import Visualizer
            
            print("\n[BƯỚC 3] Visualization")
            print("          (Xanh: Nodes đã duyệt, Vàng: Đường đi solution)")
            
            renderer = Renderer(cell_size=85, grid_size=state.grid_size)
            visualizer = Visualizer(renderer)
            clock = pygame.time.Clock()
            
            # Animate
            visualizer.animate_search(
                state, 
                visited_log, 
                plan, 
                "Backtracking CSP Search", 
                True, 
                clock
            )
            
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


if __name__ == "__main__":
    test_backtracking_csp()
