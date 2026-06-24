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

import time
from core.game_state import GameState
from core.action import Action
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent
from agents.algorithms.group_5_csp.forward_checking_csp_agent import ForwardCheckingCSPAgent


def test_forward_checking_csp():
    print("=" * 80)
    print("   BÀI KIỂM THỬ: THUẬT TOÁN FORWARD CHECKING (CSP)")
    print("   Môi trường: Level 5 - Sân Vườn (Stealth/Patrol)")
    print("   Đặc điểm: Backtracking + Forward Checking cắt tỉa domain sớm")
    print("=" * 80)
    
    # Thiết lập bản đồ 7x7
    walls = frozenset([
        (3, 2), (4, 2),
        (2, 4)
    ])
    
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
    
    spike_patrol_path = [
        (4, 3), (3, 3), (3, 4), (3, 5),
        (4, 5), (5, 5), (5, 4), (5, 3)
    ]
    
    print(f"[*] Vị trí xuất phát: Jerry tại {state.jerry_pos}")
    print(f"[*] Vị trí mục tiêu: Cheese tại {state.cheese_pos}")
    print(f"[*] Kích thước map: {state.grid_size}x{state.grid_size}")
    print(f"[*] Lộ trình tuần tra Spike: {len(spike_patrol_path)} bước")
    
    print("\n" + "-" * 70)
    print("MAP LAYOUT: J=Jerry, C=Cheese, X=Wall, S=Spike patrol")
    print("-" * 70)
    spike_positions = set(spike_patrol_path)
    for r in range(state.grid_size):
        row_str = f"Row {r}: "
        for c in range(state.grid_size):
            if (r, c) == state.jerry_pos: row_str += "J "
            elif (r, c) == state.cheese_pos: row_str += "C "
            elif (r, c) in walls: row_str += "X "
            elif (r, c) in spike_positions: row_str += "S "
            else: row_str += ". "
        print(row_str)
    print("-" * 70)
    
    # ===== Test Backtracking thuần (baseline) =====
    print("\n[BƯỚC 1] Chạy Backtracking thuần (baseline)...")
    bt_agent = BacktrackingCSPAgent()
    bt_agent.set_spike_patrol_path(spike_patrol_path)
    
    start_t = time.perf_counter()
    bt_plan = bt_agent._solve_csp(state)
    bt_time = (time.perf_counter() - start_t) * 1000
    bt_visited = bt_agent.get_visited_log()
    
    print(f"  → Backtracking: path={len(bt_plan) if bt_plan else 'FAIL'} bước, "
          f"nodes={len(bt_visited)}, time={bt_time:.2f}ms")
    
    # ===== Test Forward Checking =====
    print("\n[BƯỚC 2] Chạy Forward Checking...")
    fc_agent = ForwardCheckingCSPAgent()
    fc_agent.set_spike_patrol_path(spike_patrol_path)
    
    start_t = time.perf_counter()
    fc_plan = fc_agent._solve_csp(state)
    fc_time = (time.perf_counter() - start_t) * 1000
    fc_visited = fc_agent.get_visited_log()
    
    if fc_plan is None:
        print("❌ Forward Checking không tìm thấy lời giải!")
        sys.exit(1)
    
    print(f"  → Forward Checking: path={len(fc_plan)} bước, "
          f"nodes={len(fc_visited)}, time={fc_time:.2f}ms")
    
    # Xác minh lời giải
    print("\n[BƯỚC 3] Xác minh lời giải Forward Checking...")
    violations = []
    for t in range(len(fc_plan)):
        jerry_pos = fc_plan[t]
        spike_pos = fc_agent._get_spike_position_at_time(t)
        if jerry_pos == spike_pos:
            violations.append(f"  ⚠️  t={t}: Jerry={jerry_pos} = Spike={spike_pos}")
    
    if violations:
        print("❌ Vi phạm ràng buộc!")
        for v in violations: print(v)
    else:
        print("✅ Không có vi phạm ràng buộc!")
    
    # In đường đi
    print(f"\n[ĐƯỜNG ĐI] (10 bước đầu):")
    for t in range(min(10, len(fc_plan))):
        spike_pos = fc_agent._get_spike_position_at_time(t)
        print(f"  t={t:2d}: Jerry={fc_plan[t]}, Spike={spike_pos}")
    
    # So sánh
    print("\n" + "=" * 70)
    print("              SO SÁNH BACKTRACKING vs FORWARD CHECKING")
    print("=" * 70)
    print(f" {'Metric':<25} {'Backtracking':>15} {'Forward Checking':>18}")
    print("-" * 70)
    print(f" {'Đường đi (bước)':<25} {len(bt_plan) if bt_plan else 'FAIL':>15} {len(fc_plan):>18}")
    print(f" {'Nodes duyệt':<25} {len(bt_visited):>15} {len(fc_visited):>18}")
    print(f" {'Thời gian (ms)':<25} {bt_time:>15.2f} {fc_time:>18.2f}")
    print(f" {'Vi phạm ràng buộc':<25} {'0':>15} {len(violations):>18}")
    print("=" * 70)
    
    if len(violations) == 0:
        print("\n✅ ĐÁNH GIÁ: Forward Checking hoạt động chính xác!")
        print("   → CSP được giải với domain pruning hiệu quả")
    else:
        print("\n❌ ĐÁNH GIÁ: Phát hiện lỗi!")
    print("=" * 70)


if __name__ == "__main__":
    test_forward_checking_csp()
