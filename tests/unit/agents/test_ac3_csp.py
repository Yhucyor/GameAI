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

import time
from core.game_state import GameState
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent
from agents.algorithms.group_5_csp.forward_checking_csp_agent import ForwardCheckingCSPAgent
from agents.algorithms.group_5_csp.ac3_csp_agent import AC3CSPAgent


def test_ac3_csp():
    print("=" * 80)
    print("   BÀI KIỂM THỬ: THUẬT TOÁN AC-3 (MAC)")
    print("=" * 80)
    
    walls = frozenset([(3, 2), (4, 2), (2, 4)])
    state = GameState(
        jerry_pos=(6, 0), jerry_hp=3, jerry_max_hp=3, jerry_stunned_turns=0,
        enemies=(), walls=walls, cheese_pos=(0, 6), grid_size=7
    )
    spike_patrol_path = [(4,3),(3,3),(3,4),(3,5),(4,5),(5,5),(5,4),(5,3)]
    
    # Run all 3
    agents = {
        "Backtracking": BacktrackingCSPAgent(),
        "Forward Check": ForwardCheckingCSPAgent(),
        "AC-3 (MAC)": AC3CSPAgent(),
    }
    results = {}
    for name, agent in agents.items():
        agent.set_spike_patrol_path(spike_patrol_path)
        t0 = time.perf_counter()
        plan = agent._solve_csp(state)
        dt = (time.perf_counter() - t0) * 1000
        nodes = len(agent.get_visited_log())
        violations = 0
        if plan:
            for t in range(len(plan)):
                if plan[t] == agent._get_spike_position_at_time(t):
                    violations += 1
        results[name] = (len(plan) if plan else 0, nodes, dt, violations)
        print(f"  {name}: path={results[name][0]}, nodes={nodes}, time={dt:.2f}ms, violations={violations}")
    
    print("\n" + "=" * 70)
    print(f" {'Algo':<16} {'Path':>6} {'Nodes':>7} {'Time(ms)':>10} {'Errors':>7}")
    print("-" * 70)
    for name, (plen, nodes, dt, viol) in results.items():
        print(f" {name:<16} {plen:>6} {nodes:>7} {dt:>10.2f} {viol:>7}")
    print("=" * 70)
    
    ac3_viol = results["AC-3 (MAC)"][3]
    if ac3_viol == 0 and results["AC-3 (MAC)"][0] > 0:
        print("\n✅ AC-3 (MAC) hoạt động chính xác!")
    else:
        print("\n❌ AC-3 (MAC) có lỗi!")

if __name__ == "__main__":
    test_ac3_csp()
