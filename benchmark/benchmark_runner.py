import sys
import os
import time
from dataclasses import replace
import pandas as pd
import matplotlib.pyplot as plt

# Fix encoding cho Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Thêm đường dẫn thư mục gốc để import module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from core.game_engine import GameEngine
from core.ai_evaluator import AIEvaluator
from agents.search_utils import pos_to_action

# Import các thuật toán
import pygame
from ui.renderer import Renderer
from ui.visualizer import Visualizer
from agents.algorithms.group_1_uninformed_search.bfs_agent import BFSAgent
from agents.algorithms.group_1_uninformed_search.dfs_agent import DFSAgent
from agents.algorithms.group_1_uninformed_search.ucs_agent import UCSAgent
from agents.algorithms.group_2_informed_search.a_star_agent import AStarAgent
from agents.algorithms.group_2_informed_search.greedy_agent import GreedyAgent
from agents.algorithms.group_2_informed_search.idastar_agent import IDAStarAgent
from agents.algorithms.group_3_local_search.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.group_3_local_search.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.group_3_local_search.local_beam_search_agent import LocalBeamSearchAgent
from agents.algorithms.group_4_complex_environments.and_or_search_graph_agent import AndOrSearchGraphAgent
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent
from agents.algorithms.group_5_csp.forward_checking_csp_agent import ForwardCheckingCSPAgent
from agents.algorithms.group_5_csp.ac3_csp_agent import AC3CSPAgent
from agents.algorithms.group_6_adversarial_search.minimax_agent import MinimaxAgent
from agents.algorithms.group_6_adversarial_search.alpha_beta_agent import AlphaBetaAgent
from agents.algorithms.group_6_adversarial_search.expectimax_agent import ExpectimaxAgent
from agents.algorithms.group_4_complex_environments.partial_observable_agent import PartialObservableAgent
from agents.algorithms.group_4_complex_environments.no_observation_agent import NoObservationAgent

LOCAL_SEARCH_ALGORITHMS = {"Hill Climbing", "Simulated Annealing", "Local Beam Search"}
LOCAL_SEARCH_MAX_STEPS = 200
LOCAL_SEARCH_MAX_REVISITS = 4


class BenchmarkResult:
    def __init__(self, algorithm, group, path, visited, success, elapsed_ms, history_states=None, initial_state=None):
        self.algorithm = algorithm
        self.group = group
        self.path = tuple(path)
        self.visited = tuple(visited)
        self.success = success
        self.elapsed_ms = elapsed_ms
        self.history_states = tuple(history_states) if history_states else None
        self.initial_state = initial_state

def _run_replanning_local_search(algo_name, initial_state, engine, seed=0, max_steps=LOCAL_SEARCH_MAX_STEPS):
    """Repeat local planning on the benchmark map, moving one chosen step each time."""
    current_state = initial_state
    full_path = [current_state.jerry_pos]
    visited_log = []
    history_states = [current_state]
    total_elapsed_ms = 0.0
    position_visits = {}

    for step in range(max_steps):
        if current_state.is_win() or current_state.is_lose():
            break

        current_pos = current_state.jerry_pos
        position_visits[current_pos] = position_visits.get(current_pos, 0) + 1
        if position_visits[current_pos] > LOCAL_SEARCH_MAX_REVISITS:
            break

        result = AIEvaluator.run(algo_name, current_state, engine, seed=seed + step)
        total_elapsed_ms += result.elapsed_ms
        visited_log.extend(result.visited or ())

        local_path = list(result.path or ())
        if len(local_path) < 2 or local_path[0] != current_pos:
            break

        target_pos = local_path[1]
        if target_pos == current_pos or target_pos not in current_state.get_neighbors(current_pos):
            break

        current_state = replace(current_state.apply_jerry_state(target_pos).advance_turn(), last_action=pos_to_action(current_pos, target_pos))
        full_path.append(current_state.jerry_pos)
        history_states.append(current_state)

    return BenchmarkResult(
        algorithm=algo_name,
        group="Local Search",
        path=full_path,
        visited=visited_log,
        success=current_state.is_win(),
        elapsed_ms=total_elapsed_ms,
        history_states=history_states,
        initial_state=initial_state,
    )

def show_final_results_screen(results, renderer):
    """Hiển thị màn hình tổng kết các thuật toán."""
    screen = renderer.screen
    font_title = pygame.font.SysFont("Courier New", 24, bold=True)
    font_header = pygame.font.SysFont("Courier New", 16, bold=True)
    font_text = pygame.font.SysFont("Courier New", 15)
    
    is_running = True
    clock = pygame.time.Clock()
    
    while is_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                is_running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE]:
                    is_running = False
                    
        screen.fill((30, 30, 35))
        
        # Title
        title_surf = font_title.render("KẾT QUẢ BENCHMARK", True, (0, 229, 255))
        screen.blit(title_surf, (screen.get_width()//2 - title_surf.get_width()//2, 30))
        
        # Table Headers
        headers = ["Algorithm", "Success", "Time(ms)", "Nodes", "Path"]
        col_x = [50, 300, 420, 540, 660]
        
        pygame.draw.line(screen, (100, 100, 120), (40, 75), (screen.get_width() - 40, 75), 2)
        for i, h in enumerate(headers):
            h_surf = font_header.render(h, True, (255, 193, 7))
            screen.blit(h_surf, (col_x[i], 85))
        pygame.draw.line(screen, (100, 100, 120), (40, 115), (screen.get_width() - 40, 115), 2)
        
        # Rows
        y_offset = 125
        for row in results:
            success_val = row.get('Success', 'No')
            color = (100, 255, 100) if success_val == "Yes" else (255, 100, 100)
            
            c0 = font_text.render(str(row['Algorithm']), True, (200, 200, 210))
            c1 = font_text.render(str(success_val), True, color)
            c2 = font_text.render(str(round(row['Avg Time (ms)'], 2)), True, (200, 200, 210))
            c3 = font_text.render(str(int(row['Avg Nodes Expanded'])), True, (200, 200, 210))
            c4 = font_text.render(str(int(row['Avg Path Length'])), True, (200, 200, 210))
            
            screen.blit(c0, (col_x[0], y_offset))
            screen.blit(c1, (col_x[1], y_offset))
            screen.blit(c2, (col_x[2], y_offset))
            screen.blit(c3, (col_x[3], y_offset))
            screen.blit(c4, (col_x[4], y_offset))
            
            y_offset += 22
            
        # Instruction to exit
        inst_surf = font_text.render("Đã lưu kết quả. Nhấn ESC hoặc SPACE để thoát...", True, (150, 150, 160))
        screen.blit(inst_surf, (screen.get_width()//2 - inst_surf.get_width()//2, screen.get_height() - 40))
        
        pygame.display.flip()
        clock.tick(30)


def run_benchmark():
    # CHỌN MAP 6: Chứa nhiều độ phức tạp (bẫy, không gian rộng, có Boss đối kháng)
    # Map này là phù hợp nhất để thử nghiệm tổng hợp 18 thuật toán
    map_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'maps', 'levels', 'level_6.json')
    engine = GameEngine(map_path)
    initial_state = engine.state

    algorithms = {
        "BFS": BFSAgent,
        "DFS": DFSAgent,
        "UCS": UCSAgent,
        "A*": AStarAgent,
        "Greedy Best-First": GreedyAgent,
        "IDA*": IDAStarAgent,
        "Hill Climbing": HillClimbingAgent,
        "Simulated Annealing": SimulatedAnnealingAgent,
        "Local Beam Search": LocalBeamSearchAgent,
        "Partial Observation": PartialObservableAgent,
        "No Observation": NoObservationAgent,
        "AND-OR Search": AndOrSearchGraphAgent,
        "Backtracking": BacktrackingCSPAgent,
        "Forward Checking": ForwardCheckingCSPAgent,
        "AC-3": AC3CSPAgent,
        "Minimax": MinimaxAgent,
        "Alpha-Beta": AlphaBetaAgent,
        "Expectimax": ExpectimaxAgent
    }

    results = []

    print("Bắt đầu Benchmark trên Map Level 6 (Nhà Kho)...\n")

    pygame.init()
    pygame.font.init()
    pygame.display.set_caption("Visual Benchmark Runner")
    renderer = Renderer(cell_size=None, grid_size=engine.state.grid_size)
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
            if name in ["Simulated Annealing", "Local Beam Search", "Hill Climbing"]:  # Thay LOCAL_SEARCH_ALGORITHMS cho an toàn
                result = _run_replanning_local_search(name, initial_state, engine, seed=i)
            elif name == "AND-OR Search":
                # Monkey-patch loại bỏ trọng lực/gió của Map 4 để test trên Map 6
                orig_actions = AndOrSearchGraphAgent._actions_from
                orig_trans = AndOrSearchGraphAgent._get_transition_results
                orig_trans_grid = AndOrSearchGraphAgent._get_transition_results_from_grid
                
                from core.environment import apply_grid_action
                
                AndOrSearchGraphAgent._actions_from = lambda self, pos, state: sorted(
                    [pos_to_action(pos, n) for n in state.get_neighbors(pos)],
                    key=lambda a: a.value
                )
                AndOrSearchGraphAgent._get_transition_results = lambda self, pos, action, state: [
                    apply_grid_action(pos, action, state.walls, state.grid_size)
                ]
                AndOrSearchGraphAgent._get_transition_results_from_grid = lambda self, pos, action: [
                    apply_grid_action(pos, action, self._walls, self._grid_size)
                ]
                
                result = AIEvaluator.run(name, initial_state, engine, seed=i)
                
                # Khôi phục lại để không ảnh hưởng main
                AndOrSearchGraphAgent._actions_from = orig_actions
                AndOrSearchGraphAgent._get_transition_results = orig_trans
                AndOrSearchGraphAgent._get_transition_results_from_grid = orig_trans_grid
            elif name == "Partial Observation":
                orig_actions = PartialObservableAgent.PLATFORMER_ACTIONS
                orig_successors = PartialObservableAgent._platformer_successors
                orig_execute = PartialObservableAgent._execute_planned_step
                
                from core.environment import apply_grid_action
                from agents.search_utils import CARDINAL_ACTIONS
                
                PartialObservableAgent.PLATFORMER_ACTIONS = CARDINAL_ACTIONS
                
                def grid_successors(self, node, state, use_true_walls=False):
                    pos, velocity_y = node
                    walls = state.walls if use_true_walls else self.known_walls
                    for action in CARDINAL_ACTIONS:
                        next_pos = apply_grid_action(pos, action, walls, state.grid_size)
                        if next_pos != pos:
                            yield action, next_pos, 0
                
                def grid_execute(self, current, velocity_y, action, planned_next, state):
                    actual_next = apply_grid_action(current, action, state.walls, state.grid_size)
                    if actual_next != planned_next:
                        self.known_walls.add(planned_next)
                        self.known_free.discard(planned_next)
                    return actual_next, 0
                
                PartialObservableAgent._platformer_successors = grid_successors
                PartialObservableAgent._execute_planned_step = grid_execute
                
                result = AIEvaluator.run(name, initial_state, engine, seed=i)
                
                PartialObservableAgent.PLATFORMER_ACTIONS = orig_actions
                PartialObservableAgent._platformer_successors = orig_successors
                PartialObservableAgent._execute_planned_step = orig_execute
            elif name == "No Observation":
                orig_is_platformer = NoObservationAgent._is_platformer_state
                NoObservationAgent._is_platformer_state = staticmethod(lambda state: False)
                
                result = AIEvaluator.run(name, initial_state, engine, seed=i)
                
                NoObservationAgent._is_platformer_state = orig_is_platformer
            else:
                result = AIEvaluator.run(name, initial_state, engine, seed=i)

            path = list(result.path) if result.path else []
            exec_time_ms = result.elapsed_ms
            
            visited_nodes = list(result.visited) if result.visited else []
            if name == "Partial Observation":
                visited_nodes = [p for p in visited_nodes if initial_state.is_walkable(p)]
                
            nodes_expanded = len(visited_nodes)
            success = result.success

            total_time += exec_time_ms
            total_nodes += nodes_expanded

            if success:
                success_count += 1
                total_path_len += len(path) - 1

            if i == num_runs - 1:
                visited_log = visited_nodes
                animation_state = getattr(result, "initial_state", initial_state)
                animation_level = 6
                animation_map = os.path.join(
                    os.path.dirname(__file__), '..', 'src', 'maps', 'levels', f'level_{animation_level}.json'
                )
                renderer.load_level_assets(animation_level)
                renderer.load_tile_grid_from_map(animation_map)
                visualizer.animate_search(
                    animation_state,
                    visited_log,
                    path,
                    name,
                    success,
                    clock,
                    auto_close=True,
                    time_ms=exec_time_ms,
                    history_states=result.history_states,
                    algo_group=result.group,
                )
        # Tính trung bình
        avg_time = total_time / num_runs
        avg_nodes = total_nodes / num_runs
        avg_path = total_path_len / success_count if success_count > 0 else 0
        success_rate = (success_count / num_runs) * 100
        
        results.append({
            "Algorithm": name,
            "Success": "Yes" if success_rate > 0 else "No",
            "Avg Time (ms)": round(avg_time, 2),
            "Avg Nodes Expanded": round(avg_nodes, 0),
            "Avg Path Length": round(avg_path, 0)
        })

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

    show_final_results_screen(results, renderer)
    pygame.quit()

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
