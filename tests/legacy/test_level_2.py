import os
import sys
import time
# Cấu hình UTF-8 cho console Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# Thiết lập đường dẫn import
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
src_dir = os.path.join(root_dir, 'src')
sys.path.insert(0, root_dir)
sys.path.insert(0, src_dir)

import pygame
from maps.map_loader import GameMap
from core.game_state import GameState
from ui.renderer import Renderer

# Import các Agent cho Informed Search (Bạn hãy đảm bảo đường dẫn và tên class khớp với project của bạn)
# Import các Agent cho Informed Search
from agents.algorithms.group_1_2_search.greedy_agent import GreedyAgent
from agents.algorithms.group_1_2_search.a_star_agent import AStarAgent
from agents.algorithms.group_1_2_search.idastar_agent import IDAStarAgent 

def animate_with_dynamic_speed(renderer, state, visited_log, path, title):
    """Vẽ quá trình thuật toán loang có thông tin, có thể tăng giảm tốc độ trực tiếp."""
    speed = 0.05
    if os.environ.get('SDL_VIDEODRIVER') == 'dummy':
        speed = 0.0
    drawn_visited = []
    
    if not pygame.font.get_init():
        pygame.font.init()
    font = pygame.font.SysFont('consolas', 20)
    
    is_running = True
    for pos in visited_log:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    speed = max(0.0, speed - 0.02) # Tăng tốc
                elif event.key == pygame.K_DOWN:
                    speed += 0.02 # Giảm tốc
                elif event.key == pygame.K_SPACE:
                    speed = 0.0 # Bỏ qua delay (nhanh nhất)

        drawn_visited.append(pos)
        renderer.draw_state(state, flip=False)
        renderer.draw_visited_cells(drawn_visited, flip=False)
        
        # In thông số
        text_title = font.render(f"Algorithm: {title}", True, (255, 255, 255))
        text_speed = font.render(f"Speed: {speed:.2f}s (UP: Fast, DOWN: Slow, SPACE: Skip)", True, (255, 255, 0))
        text_nodes = font.render(f"Visited: {len(drawn_visited)} / {len(visited_log)}", True, (200, 200, 255))
        
        renderer.screen.blit(text_title, (10, 10))
        renderer.screen.blit(text_speed, (10, 35))
        renderer.screen.blit(text_nodes, (10, 60))
        
        pygame.display.flip()
        
        if speed > 0:
            time.sleep(speed)
            
    # Kết thúc vòng lặp, vẽ Path
    if path:
        renderer.draw_state(state, flip=False)
        renderer.draw_visited_cells(visited_log, flip=False)
        renderer.draw_path(path, flip=False)
        
        is_success = path[-1] == state.cheese_pos
        status_text = "FINISHED" if is_success else "STUCK"
        color = (100, 255, 100) if is_success else (255, 100, 100)
        
        text_title = font.render(f"Algorithm: {title} - {status_text}", True, color)
        text_path = font.render(f"Path Length: {len(path)} steps", True, color)
        renderer.screen.blit(text_title, (10, 10))
        renderer.screen.blit(text_path, (10, 35))
        
        pygame.display.flip()
        time.sleep(2) # Dừng 2 giây để người dùng nhìn kết quả
        
    return True

def simulate_agent_decision():
    print("==================================================")
    print("MÔ PHỎNG QUÁ TRÌNH LEVEL 2 (PHÒNG KHÁCH): INFORMED SEARCH")
    print("==================================================")
    
    # 1. PERCEIVE
    map_path = os.path.join(src_dir, 'maps', 'levels', 'level_2.json')
    if not os.path.exists(map_path):
        map_path = os.path.join(src_dir, 'maps', 'levels', 'level_2.json')
        
    print(f"\n[1] PERCEIVE (Tiếp nhận): Nhìn bản đồ từ {map_path}")
    game_map = GameMap(map_path)
    
    jerry = game_map.get_entity_by_type('jerry')[0]
    cheese = game_map.get_entity_by_type('cheese')[0]
    # Map 2 không có Tom, hàm get_entity_by_type sẽ trả về list rỗng
    tom_list = game_map.get_entity_by_type('tom') 
    
    walls = set()
    costs = {}
    for y, row in enumerate(game_map.grid):
        for x, tile in enumerate(row):
            if not tile.walkable:
                walls.add((y, x))
            costs[(y, x)] = tile.cost # Lấy cost để A* và Greedy tính toán chi phí (G-score)
                
    state = GameState(
        tom_pos=(tom_list[0].y, tom_list[0].x) if tom_list else None,
        jerry_pos=(jerry.y, jerry.x),
        walls=frozenset(walls),
        cheese_pos=(cheese.y, cheese.x),
        grid_size=game_map.width,
        costs=costs
    )
    print(" => Tiếp nhận thành công! Bắt đầu đưa vào não bộ xử lý...")

# 2. THINK
    print("\n[2] THINK (Suy nghĩ): Mô phỏng chạy các thuật toán Tìm Kiếm Có Thông Tin...")
    agents = {
        "Greedy": GreedyAgent(),
        "A*": AStarAgent(),
        "IDA*": IDAStarAgent()
    }
    
    results = {}
    for name, agent in agents.items():
        # Lấy path từ agent (thử phương thức get_action hoặc gọi tên hàm trực tiếp tùy implementation của bạn)
        if hasattr(agent, 'get_action'):
            agent.get_action(state)
            path = getattr(agent, '_current_path', [])
        else:
            # Fallback nếu bạn viết hàm nội bộ giống _bfs trong test_map1
            method_name = f"_{name.replace('*', 'star').replace(' ', '_').lower()}"
            path = getattr(agent, method_name)(state)
            
        visited = agent.get_visited_log()
        
        is_success = bool(path and path[-1] == state.cheese_pos)
        path_len = len(path) if is_success else float('inf')
        
        results[name] = {
            "path": path,
            "visited": visited,
            "path_len": path_len,
            "visited_count": len(visited),
            "success": is_success
        }
        status_str = f"Thành công ({len(path)} bước)" if is_success else "Thất bại"
        print(f" - {name}: Phân tích {results[name]['visited_count']} ô -> Trạng thái: {status_str}.")

    # 3. DECIDE
    print("\n[3] DECIDE (Quyết định):")
    # Ưu tiên path ngắn nhất (đã tính chi phí nếu thuật toán làm chuẩn), số ô duyệt ít nhất
    successful_algos = [k for k, v in results.items() if v['success']]
    if successful_algos:
        best_algo = min(successful_algos, key=lambda k: (results[k]['path_len'], results[k]['visited_count']))
        print(f" => Thuật toán tối ưu được chọn là [{best_algo}] với đường đi {results[best_algo]['path_len']} bước.")
    else:
        best_algo = min(results.keys(), key=lambda k: results[k]['visited_count'])
        print(f" => CẢNH BÁO: Không có thuật toán nào tìm thấy Pho mát. Chọn [{best_algo}] để demo quá trình.")

    # 4. ACT
    print("\n[4] ACT (Hành động): Khởi động Visualizer để quan sát...")
    renderer = Renderer(cell_size=40, grid_size=state.grid_size)
    
    is_running = True
    for name, res in results.items():
        print(f" - Đang Visualize quá trình của {name}...")
        is_running = animate_with_dynamic_speed(renderer, state, res['visited'], res['path'], name)
        if not is_running:
            break
            
    # Màn hình kết luận cuối cùng
    if is_running:
        renderer.draw_state(state, flip=False)
        renderer.draw_visited_cells(results[best_algo]['visited'], flip=False)
        renderer.draw_path(results[best_algo]['path'], flip=False)
        
        font = pygame.font.SysFont('consolas', 24, bold=True)
        winner_text = f"BEST ALGO: {best_algo}"
        text1 = font.render(winner_text, True, (255, 255, 0))
        
        metrics_text = f"Path: {results[best_algo]['path_len']} steps | Expanded: {results[best_algo]['visited_count']} states"
        text2 = font.render(metrics_text, True, (255, 255, 0))
        
        renderer.screen.blit(text1, (10, 10))
        renderer.screen.blit(text2, (10, 40))
        pygame.display.flip()
        
        print("\n=> Mô phỏng kết thúc! Vui lòng bấm [X] trên cửa sổ Game để đóng.")
        if os.environ.get('SDL_VIDEODRIVER') == 'dummy':
            is_running = False
        while is_running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    is_running = False
            pygame.time.wait(100)
            
    renderer.quit()

if __name__ == "__main__":
    simulate_agent_decision()