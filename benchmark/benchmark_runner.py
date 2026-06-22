import sys
import os
import time
import pandas as pd
import matplotlib.pyplot as plt

# Thêm đường dẫn thư mục gốc để import module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from core.game_engine import GameEngine

# Import các thuật toán
import pygame
from ui.renderer import Renderer
from ui.visualizer import Visualizer
from agents.algorithms.bfs_agent import BFSAgent
from agents.algorithms.dfs_agent import DFSAgent
from agents.algorithms.ucs_agent import UCSAgent
from agents.algorithms.a_star_agent import AStarAgent
from agents.algorithms.greedy_agent import GreedyAgent
from agents.algorithms.ids_agent import IDSAgent
from agents.algorithms.idastar_agent import IDAStarAgent
from agents.algorithms.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.local_beam_search_agent import LocalBeamSearchAgent
from agents.algorithms.and_or_search_graph_agent import AndOrSearchGraphAgent
from agents.algorithms.backtracking_csp_agent import BacktrackingCSPAgent

def run_benchmark():
    map_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'maps', 'level_1.json')
    engine = GameEngine(map_path)
    # Không cần gọi engine.load_level(1) vì nó tự gọi trong __init__
    initial_state = engine.state

    algorithms = {
        "BFS": BFSAgent,
        "DFS": DFSAgent,
        "UCS": UCSAgent,
        "A*": AStarAgent,
        "Greedy": GreedyAgent,
        "IDS": IDSAgent,
        "IDA*": IDAStarAgent,
        "Hill Climbing": HillClimbingAgent,
        "Simulated Annealing": SimulatedAnnealingAgent,
        "Local Beam Search": LocalBeamSearchAgent,
        "AND-OR Search": AndOrSearchGraphAgent,
        "Backtracking CSP": BacktrackingCSPAgent
    }

    results = []

    print("Bắt đầu Benchmark trên Map Level 1...\n")

    pygame.init()
    pygame.font.init()
    pygame.display.set_caption("Visual Benchmark Runner")
    renderer = Renderer(cell_size=40, grid_size=engine.state.grid_size)
    renderer.load_level_assets(6)
    visualizer = Visualizer(renderer)
    clock = pygame.time.Clock()

    for name, AgentClass in algorithms.items():
        print(f"Đang chạy thuật toán: {name}...")
        
        # Với các thuật toán ngẫu nhiên, chạy nhiều lần và lấy trung bình
        num_runs = 5 if name in ["Simulated Annealing", "Local Beam Search"] else 1
        
        total_time = 0
        total_nodes = 0
        total_path_len = 0
        success_count = 0
        
        for i in range(num_runs):
            agent = AgentClass()
            if hasattr(agent, 'set_spike_patrol_path') and hasattr(engine, 'spike_patrol_path'):
                agent.set_spike_patrol_path(engine.spike_patrol_path)
            
            # Khởi tạo thuật toán và đo thời gian
            start_time = time.perf_counter()
            
            # Lấy hàm search tương ứng (thường được gọi bên trong get_action, nhưng chúng ta sẽ lấy path)
            # Một số agent trả về path qua các hàm nội bộ, ta sẽ gọi hàm đó để tính time
            # Cấu trúc chung của các thuật toán: _bfs, _dfs, _ucs, _a_star...
            path = []
            if hasattr(agent, '_bfs'): path = agent._bfs(initial_state)
            elif hasattr(agent, '_dfs'): path = agent._dfs(initial_state)
            elif hasattr(agent, '_ucs'): path = agent._ucs(initial_state)
            elif hasattr(agent, '_astar'): path = agent._astar(initial_state)
            elif hasattr(agent, '_greedy'): path = agent._greedy(initial_state)
            elif hasattr(agent, '_ids'): path = agent._ids(initial_state)
            elif hasattr(agent, '_ida_star'): path = agent._ida_star(initial_state)
            elif hasattr(agent, '_hill_climbing'): path = agent._hill_climbing(initial_state)
            elif hasattr(agent, '_simulated_annealing'): path = agent._simulated_annealing(initial_state)
            elif hasattr(agent, '_local_beam_search'): path = agent._local_beam_search(initial_state)
            elif hasattr(agent, '_and_or_graph_search'):
                plan = agent._and_or_graph_search(initial_state)
                if plan:
                    agent._grid_size = initial_state.grid_size
                    agent._walls = initial_state.walls
                    path = agent._extract_primary_path(plan, initial_state.jerry_pos)
                else:
                    path = []
            elif hasattr(agent, '_solve_csp'):
                path = agent._solve_csp(initial_state)
            
            end_time = time.perf_counter()
            exec_time_ms = (end_time - start_time) * 1000
            
            nodes_expanded = len(agent.get_visited_log()) if hasattr(agent, 'get_visited_log') else 0
            
            total_time += exec_time_ms
            total_nodes += nodes_expanded
            
            if path and len(path) > 0:
                success_count += 1
                total_path_len += len(path) - 1 # Không tính node bắt đầu
                
            # Chỉ hiển thị animation ở lần chạy cuối cùng để tiết kiệm thời gian
            if i == num_runs - 1:
                visited_log = agent.get_visited_log() if hasattr(agent, 'get_visited_log') else []
                success = bool(path and len(path) > 0)
                # Tự động đóng sau khi hoàn thành
                visualizer.animate_search(initial_state, visited_log, path, name, success, clock, auto_close=True)

        # Tính trung bình
        avg_time = total_time / num_runs
        avg_nodes = total_nodes / num_runs
        avg_path = total_path_len / success_count if success_count > 0 else 0
        success_rate = (success_count / num_runs) * 100
        
        results.append({
            "Algorithm": name,
            "Success Rate (%)": success_rate,
            "Avg Time (ms)": round(avg_time, 2),
            "Avg Nodes Expanded": round(avg_nodes, 0),
            "Avg Path Length": round(avg_path, 0)
        })

    pygame.quit()

    # Lưu kết quả
    df = pd.DataFrame(results)
    benchmark_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "benchmark")
    if not os.path.exists(benchmark_dir):
        os.makedirs(benchmark_dir)
        
    csv_path = os.path.join(benchmark_dir, "benchmark_results.csv")
    df.to_csv(csv_path, index=False)
    print(f"\nĐã lưu dữ liệu thô vào: {csv_path}\n")
    print(df.to_string())

    # Vẽ biểu đồ
    plot_results(df)

def plot_results(df):
    plt.style.use('default') # Sử dụng nền trắng
    benchmark_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "benchmark")
    
    # 1. Biểu đồ Thời gian thực thi
    plt.figure(figsize=(10, 6))
    bars = plt.bar(df['Algorithm'], df['Avg Time (ms)'], color='cyan')
    plt.title('Execution Time Comparison (ms)')
    plt.ylabel('Time (ms)')
    plt.xticks(rotation=45, ha='right')
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, round(yval, 2), ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_time.png"))
    
    # 2. Biểu đồ Số lượng Node đã duyệt
    plt.figure(figsize=(10, 6))
    bars = plt.bar(df['Algorithm'], df['Avg Nodes Expanded'], color='magenta')
    plt.title('Nodes Expanded Comparison')
    plt.ylabel('Number of Nodes')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 5, int(yval), ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_nodes.png"))
    
    # 3. Biểu đồ Độ dài đường đi
    # Lọc các thuật toán chạy thành công (Avg Path Length > 0)
    df_success = df[df['Avg Path Length'] > 0]
    plt.figure(figsize=(10, 6))
    bars = plt.bar(df_success['Algorithm'], df_success['Avg Path Length'], color='lime')
    plt.title('Path Length Comparison (Lower is Better)')
    plt.ylabel('Path Length (Steps)')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, int(yval), ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_path.png"))
    
    print("Đã vẽ biểu đồ thành công và lưu vào thư mục benchmark/")

if __name__ == '__main__':
    run_benchmark()
