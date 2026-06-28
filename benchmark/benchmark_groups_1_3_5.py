import sys
import os
import time
import pandas as pd
import matplotlib.pyplot as plt

# Fix encoding cho Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Thêm đường dẫn thư mục gốc để import module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from core.game_engine import GameEngine
from core.ai_evaluator import AIEvaluator
import pygame
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def show_final_results_screen(results, renderer):
    """Hiển thị màn hình tổng kết các thuật toán."""
    screen = renderer.screen
    font_title = pygame.font.SysFont("Courier New", 24, bold=True)
    font_header = pygame.font.SysFont("Courier New", 14, bold=True)
    font_text = pygame.font.SysFont("Courier New", 14)
    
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
        title_surf = font_title.render("KẾT QUẢ BENCHMARK (NHÓM 1, 3, 5)", True, (0, 229, 255))
        screen.blit(title_surf, (screen.get_width()//2 - title_surf.get_width()//2, 30))
        
        # Table Headers
        headers = ["Algorithm", "Success", "Time(ms)", "Nodes", "Path Len", "Path Cost"]
        col_x = [30, 250, 350, 450, 550, 650]
        
        pygame.draw.line(screen, (100, 100, 120), (20, 75), (screen.get_width() - 20, 75), 2)
        for i, h in enumerate(headers):
            h_surf = font_header.render(h, True, (255, 193, 7))
            screen.blit(h_surf, (col_x[i], 85))
        pygame.draw.line(screen, (100, 100, 120), (20, 115), (screen.get_width() - 20, 115), 2)
        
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
            c5 = font_text.render(str(round(row['Avg Path Cost'], 2)), True, (200, 200, 210))
            
            screen.blit(c0, (col_x[0], y_offset))
            screen.blit(c1, (col_x[1], y_offset))
            screen.blit(c2, (col_x[2], y_offset))
            screen.blit(c3, (col_x[3], y_offset))
            screen.blit(c4, (col_x[4], y_offset))
            screen.blit(c5, (col_x[5], y_offset))
            
            y_offset += 25
            
        # Instruction to exit
        inst_surf = font_text.render("Đã lưu kết quả. Nhấn ESC hoặc SPACE để thoát...", True, (150, 150, 160))
        screen.blit(inst_surf, (screen.get_width()//2 - inst_surf.get_width()//2, screen.get_height() - 40))
        
        pygame.display.flip()
        clock.tick(30)

def run_benchmark():
    map_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'maps', 'levels', 'level_6.json')
    engine = GameEngine(map_path)
    initial_state = engine.state

    algorithms = [
        "BFS", "DFS", "UCS", 
        "Hill Climbing", "Simulated Annealing", "Local Beam Search",
        "Backtracking", "Forward Checking", "AC-3"
    ]

    results = []

    print("Bắt đầu Benchmark Nhóm 1, 3, 5 trên Map Level 6...\n")

    pygame.init()
    pygame.font.init()
    pygame.display.set_caption("Benchmark Nhóm 1, 3, 5")
    renderer = Renderer(cell_size=None, grid_size=engine.state.grid_size)
    renderer.load_level_assets(6)
    visualizer = Visualizer(renderer)
    clock = pygame.time.Clock()

    for name in algorithms:
        print(f"Đang chạy thuật toán: {name}...")
        
        num_runs = 5 if name in ["Simulated Annealing", "Local Beam Search"] else 1
        
        total_time = 0
        total_nodes = 0
        total_path_len = 0
        total_path_cost = 0
        success_count = 0
        
        for i in range(num_runs):
            result = AIEvaluator.run(name, initial_state, engine)
            path = list(result.path) if result.path else []
            exec_time_ms = result.elapsed_ms
            nodes_expanded = len(result.visited) if result.visited else 0
            path_cost = result.path_cost if result.path_cost else 0
            
            success = result.success
            
            total_time += exec_time_ms
            total_nodes += nodes_expanded
            
            if success:
                success_count += 1
                total_path_len += len(path) - 1 # Không tính node bắt đầu
                total_path_cost += path_cost
                
            if i == num_runs - 1:
                visited_log = list(result.visited) if result.visited else []
                visualizer.animate_search(initial_state, visited_log, path, name, success, clock, auto_close=True, time_ms=exec_time_ms, history_states=result.history_states, algo_group=result.group)

        avg_time = total_time / num_runs
        avg_nodes = total_nodes / num_runs
        avg_path = total_path_len / success_count if success_count > 0 else 0
        avg_cost = total_path_cost / success_count if success_count > 0 else 0
        success_rate = (success_count / num_runs) * 100
        
        results.append({
            "Algorithm": name,
            "Success": "Yes" if success_rate > 0 else "No",
            "Avg Time (ms)": round(avg_time, 2),
            "Avg Nodes Expanded": round(avg_nodes, 0),
            "Avg Path Length": round(avg_path, 0),
            "Avg Path Cost": round(avg_cost, 2)
        })

    df = pd.DataFrame(results)
    benchmark_dir = os.path.dirname(__file__)
        
    csv_path = os.path.join(benchmark_dir, "benchmark_groups_1_3_5_results.csv")
    df.to_csv(csv_path, index=False)
    print(f"\nĐã lưu dữ liệu thô vào: {csv_path}\n")
    print(df.to_string())

    plot_results(df)
    show_final_results_screen(results, renderer)
    pygame.quit()

def plot_results(df):
    plt.style.use('default')
    benchmark_dir = os.path.dirname(__file__)
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(df['Algorithm'], df['Avg Time (ms)'], color='cyan')
    plt.title('Execution Time Comparison (ms)')
    plt.ylabel('Time (ms)')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, round(yval, 2), ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_groups_1_3_5_time.png"))
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(df['Algorithm'], df['Avg Nodes Expanded'], color='magenta')
    plt.title('Nodes Expanded Comparison')
    plt.ylabel('Number of Nodes')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 5, int(yval), ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_groups_1_3_5_nodes.png"))
    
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
    plt.savefig(os.path.join(benchmark_dir, "benchmark_groups_1_3_5_path.png"))
    
    print("Đã vẽ biểu đồ thành công và lưu vào thư mục benchmark/")

if __name__ == '__main__':
    run_benchmark()
