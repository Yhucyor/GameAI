import sys
import os

# Thêm thư mục src vào sys.path để import module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from core.game_engine import GameEngine
from core.ai_evaluator import AIEvaluator

# Import các thuật toán
from agents.algorithms.group_1_uninformed_search.bfs_agent import BFSAgent
from agents.algorithms.group_1_uninformed_search.dfs_agent import DFSAgent
from agents.algorithms.group_1_uninformed_search.ucs_agent import UCSAgent
from agents.algorithms.group_3_local_search.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.group_3_local_search.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.group_3_local_search.local_beam_search_agent import LocalBeamSearchAgent
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent
from agents.algorithms.group_5_csp.forward_checking_csp_agent import ForwardCheckingCSPAgent
from agents.algorithms.group_5_csp.ac3_csp_agent import AC3CSPAgent

def run_algo_on_level(level_num, algo_names):
    map_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src', 'maps', 'levels', f'level_{level_num}.json'))
    if not os.path.exists(map_path):
        print(f"Lỗi: Không tìm thấy file map tại {map_path}")
        return
        
    engine = GameEngine(map_path)
    state = engine.state
    
    level_name = "Nhà Bếp (Kitchen)" if level_num == 1 else "Ống Khói (Chimney)" if level_num == 3 else "Sân Vườn (Garden)"
    print(f"\n### 📊 KẾT QUẢ THỰC NGHIỆM TRÊN MAP LEVEL {level_num} - {level_name}\n")
    print("| Thuật Toán | Thành Công? | Thời Gian (ms) | Số Ô Duyệt (Nodes) | Độ Dài Đường (Steps) |")
    print("| :--- | :---: | :---: | :---: | :---: |")
    
    for name in algo_names:
        # Với thuật toán ngẫu nhiên, chạy 5 lần để lấy trung bình
        num_runs = 5 if name in ["Simulated Annealing", "Local Beam Search"] else 1
        total_time = 0
        total_nodes = 0
        total_path_len = 0
        success_count = 0
        
        for _ in range(num_runs):
            result = AIEvaluator.run(name, state, engine)
            path = list(result.path) if result.path else []
            exec_time_ms = result.elapsed_ms
            nodes_expanded = len(result.visited) if result.visited else 0
            
            success = bool(path and len(path) > 0 and path[-1] == state.cheese_pos)
            
            total_time += exec_time_ms
            total_nodes += nodes_expanded
            if success:
                success_count += 1
                total_path_len += len(path) - 1 # Không tính ô xuất phát
                
        avg_time = total_time / num_runs
        avg_nodes = total_nodes / num_runs
        avg_path = total_path_len / success_count if success_count > 0 else 0
        success_rate = (success_count / num_runs) * 100
        
        status = "Thành công (Yes)" if success_rate > 0 else "Thất bại (No)"
        avg_time_str = f"{avg_time:.2f}"
        avg_nodes_str = f"{avg_nodes:.1f}"
        avg_path_str = f"{avg_path:.1f}" if success_rate > 0 else "0.0"
        
        print(f"| {name} | {status} | {avg_time_str} | {avg_nodes_str} | {avg_path_str} |")

if __name__ == "__main__":
    print("="*80)
    print(" BẮT ĐẦU CHẠY BENCHMARK RIÊNG BIỆT CHO TỪNG NHÓM THUẬT TOÁN THEO CÁC CẤP ĐỘ MAP")
    print("="*80)
    
    # Nhóm 1: Uninformed Search chạy trên Map Level 1 (Nhà Bếp)
    run_algo_on_level(1, ["BFS", "DFS", "UCS"])
    
    # Nhóm 3: Local Search chạy trên Map Level 3 (Ống Khói)
    run_algo_on_level(3, ["Hill Climbing", "Simulated Annealing", "Local Beam Search"])
    
    # Nhóm 5: CSP chạy trên Map Level 5 (Sân Vườn)
    run_algo_on_level(5, ["Backtracking", "Forward Checking", "AC-3"])
    
    print("\n" + "="*80)
    print(" HOÀN THÀNH CHẠY THỬ NGHIỆM! HÃY COPY CÁC BẢNG TRÊN VÀO BÁO CÁO CỦA BẠN.")
    print("="*80)
