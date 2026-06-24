import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except AttributeError:
    pass

from core.game_state import GameState
from core.action import Action
from agents.algorithms.group_6_adversarial_search.minimax_agent import MinimaxAgent
from agents.algorithms.group_6_adversarial_search.alpha_beta_agent import AlphaBetaAgent
from agents.algorithms.group_6_adversarial_search.expectimax_agent import ExpectimaxAgent
import time


def test_adversarial():
    print("=" * 80)
    print("   BÀI KIỂM THỬ: THUẬT TOÁN ADVERSARIAL SEARCH")
    print("   Minimax / Alpha-Beta Pruning / Expectimax")
    print("   Môi trường: Map 7x7 đơn giản (Jerry vs Boss)")
    print("=" * 80)
    
    walls = frozenset([(3, 3), (2, 5), (4, 1)])
    boss = ("boss_1", "vacuum_boss", (3, 5), 10)
    
    state = GameState(
        jerry_pos=(5, 1), jerry_hp=3, jerry_max_hp=3, jerry_stunned_turns=0,
        enemies=(boss,), walls=walls, cheese_pos=(1, 1), grid_size=7
    )
    
    print(f"[*] Jerry tại {state.jerry_pos}")
    print(f"[*] Cheese tại {state.cheese_pos}")
    print(f"[*] Boss tại {boss[2]}")
    
    print("\nMAP: J=Jerry, C=Cheese, B=Boss, X=Wall")
    for r in range(state.grid_size):
        row_str = f"  {r}: "
        for c in range(state.grid_size):
            if (r, c) == state.jerry_pos: row_str += "J "
            elif (r, c) == state.cheese_pos: row_str += "C "
            elif (r, c) == boss[2]: row_str += "B "
            elif (r, c) in walls: row_str += "X "
            else: row_str += ". "
        print(row_str)
    
    # Test 3 thuật toán
    agents = {
        "Minimax": MinimaxAgent(depth=4),
        "Alpha-Beta": AlphaBetaAgent(depth=4),
        "Expectimax": ExpectimaxAgent(depth=4),
    }
    
    results = {}
    for name, agent in agents.items():
        t0 = time.perf_counter()
        action = agent.get_action(state)
        dt = (time.perf_counter() - t0) * 1000
        nodes = len(agent.get_visited_log())
        results[name] = (action, nodes, dt)
        print(f"\n  [{name}] Action: {action.name}, Nodes: {nodes}, Time: {dt:.2f}ms")
    
    # So sánh Minimax vs Alpha-Beta (phải cùng action)
    mm_action = results["Minimax"][0]
    ab_action = results["Alpha-Beta"][0]
    
    print("\n" + "=" * 70)
    print(f" {'Algo':<16} {'Action':>8} {'Nodes':>7} {'Time(ms)':>10}")
    print("-" * 70)
    for name, (act, nodes, dt) in results.items():
        print(f" {name:<16} {act.name:>8} {nodes:>7} {dt:>10.2f}")
    print("=" * 70)
    
    # Verification
    print("\n[KIỂM TRA]")
    
    if mm_action == ab_action:
        print("  ✅ Minimax và Alpha-Beta cho cùng kết quả (đúng lý thuyết)")
    else:
        print("  ⚠️  Minimax và Alpha-Beta cho kết quả khác nhau")
    
    ab_nodes = results["Alpha-Beta"][1]
    mm_nodes = results["Minimax"][1]
    if ab_nodes <= mm_nodes:
        print(f"  ✅ Alpha-Beta duyệt ≤ Minimax ({ab_nodes} ≤ {mm_nodes})")
    else:
        print(f"  ⚠️  Alpha-Beta duyệt nhiều hơn Minimax ({ab_nodes} > {mm_nodes})")
    
    # Kiểm tra hành động hợp lệ
    for name, (action, _, _) in results.items():
        r, c = state.jerry_pos
        dr, dc = 0, 0
        if action == Action.UP: dr = -1
        elif action == Action.DOWN: dr = 1
        elif action == Action.LEFT: dc = -1
        elif action == Action.RIGHT: dc = 1
        nr, nc = r + dr, c + dc
        
        valid = action == Action.STAY or (
            0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in walls
        )
        went_to_boss = (nr, nc) == boss[2]
        
        if valid and not went_to_boss:
            print(f"  ✅ {name}: Action hợp lệ, không đi vào Boss")
        elif went_to_boss:
            print(f"  ⚠️  {name}: Đi thẳng vào Boss")
        elif not valid:
            print(f"  ❌ {name}: Action không hợp lệ!")
    
    print("\n" + "=" * 70)
    print("✅ Hoàn thành kiểm thử Adversarial Search!")
    print("=" * 70)


if __name__ == "__main__":
    test_adversarial()
