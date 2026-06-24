import argparse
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
from agents.registry import OFFICIAL_ALGORITHMS

def run_benchmark(headless=False):
    # CHỌN MAP 6: Chứa nhiều độ phức tạp (bẫy, không gian rộng, có Boss đối kháng)
    map_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'maps', 'level_6.json')
    
    print("Bắt đầu Benchmark tự động trên Map Level 6 (Nhà Kho)...")
    if headless:
        print("Chế độ: HEADLESS (Không hiện UI)")
    else:
        print("Chế độ: VISUAL (Hiển thị UI)")

    visualizer = None
    clock = None
    renderer = None

    if not headless:
        import pygame
        from ui.renderer import Renderer
        from ui.visualizer import Visualizer
        pygame.init()
        pygame.font.init()
        pygame.display.set_caption("Visual Benchmark Runner")
        # Initialize renderer with Level 6
        engine = GameEngine(map_path)
        renderer = Renderer(cell_size=40, grid_size=engine.state.grid_size)
        renderer.load_level_assets(6)
        visualizer = Visualizer(renderer)
        clock = pygame.time.Clock()

    results = []

    for algo in OFFICIAL_ALGORITHMS:
        print(f"Đang chạy thuật toán: {algo.name:25s} [{algo.group}]...")
        
        # Với Local Search (chạy ngẫu nhiên), chạy 5 lần để lấy trung bình
        num_runs = 5 if algo.group == "Local Search" else 1
        
        total_time = 0
        total_nodes = 0
        total_path_len = 0
        total_cost = 0
        success_count = 0
        
        for i in range(num_runs):
            # Khởi tạo engine để lấy state mới nhất
            engine = GameEngine(map_path)
            
            # Dùng AIEvaluator chuẩn từ Registry
            result = AIEvaluator.run(algo.name, engine.state, engine=engine, seed=i)
            
            total_time += result.elapsed_ms
            total_nodes += len(result.visited)
            
            if result.success and len(result.path) > 0:
                success_count += 1
                total_path_len += len(result.path) - 1 # Bỏ node xuất phát
                total_cost += result.path_cost

            # Hiển thị animation ở lần chạy cuối cùng
            if not headless and i == num_runs - 1:
                visualizer.animate_search(engine.state, list(result.visited), list(result.path), algo.name, result.success, clock, auto_close=True)

        avg_time = total_time / num_runs
        avg_nodes = total_nodes / num_runs
        avg_path = total_path_len / success_count if success_count > 0 else 0
        avg_cost = total_cost / success_count if success_count > 0 else 0
        success_rate = (success_count / num_runs) * 100
        
        results.append({
            "Algorithm": algo.name,
            "Group": algo.group,
            "Success Rate (%)": success_rate,
            "Avg Time (ms)": round(avg_time, 2),
            "Avg Nodes Expanded": round(avg_nodes, 0),
            "Avg Path Length": round(avg_path, 0),
            "Avg Path Cost": round(avg_cost, 2)
        })

    if not headless:
        import pygame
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

    plot_results(df)

def plot_results(df):
    plt.style.use('default') # Sử dụng nền trắng
    benchmark_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "benchmark")
    
    labels = df['Algorithm']
    
    # 1. Biểu đồ Thời gian thực thi
    plt.figure(figsize=(14, 7))
    bars = plt.bar(labels, df['Avg Time (ms)'], color='cyan')
    plt.title('Execution Time Comparison (ms)')
    plt.ylabel('Time (ms)')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, round(yval, 1), ha='center', va='bottom', fontsize=8, rotation=90)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_time.png"))
    
    # 2. Biểu đồ Số lượng Node đã duyệt
    plt.figure(figsize=(14, 7))
    bars = plt.bar(labels, df['Avg Nodes Expanded'], color='magenta')
    plt.title('Nodes Expanded Comparison')
    plt.ylabel('Number of Nodes')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 5, int(yval), ha='center', va='bottom', fontsize=8, rotation=90)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_nodes.png"))
    
    # 3. Biểu đồ Độ dài đường đi
    df_success = df[df['Avg Path Length'] > 0]
    plt.figure(figsize=(14, 7))
    bars = plt.bar(df_success['Algorithm'], df_success['Avg Path Length'], color='lime')
    plt.title('Path Length Comparison (Lower is Better)')
    plt.ylabel('Path Length (Steps)')
    plt.xticks(rotation=45, ha='right')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, int(yval), ha='center', va='bottom', fontsize=8, rotation=90)
    plt.tight_layout()
    plt.savefig(os.path.join(benchmark_dir, "benchmark_path.png"))
    
    print("Đã vẽ biểu đồ thành công và lưu vào thư mục benchmark/")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Tom & Jerry GameAI Benchmark")
    parser.add_argument("--headless", action="store_true", help="Chạy ẩn (không giao diện Pygame)")
    args = parser.parse_args()
    
    run_benchmark(headless=args.headless)
