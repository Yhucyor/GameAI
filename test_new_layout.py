"""
Script test để xem layout mới với bảng điều khiển bên trái
"""
import pygame
import sys
sys.path.insert(0, 'src')

from ui.renderer import Renderer
from core.game_state import GameState
from maps.map_loader import GameMap
from paths import MAP_LEVELS_DIR

def main():
    # Load map level 1
    map_path = MAP_LEVELS_DIR / "level_1.json"
    game_map = GameMap(map_path)
    
    # Tạo GameState từ map
    walls = set()
    costs = {}
    
    for y in range(game_map.height):
        for x in range(game_map.width):
            tile = game_map.grid[y][x]
            if not tile.walkable:
                walls.add((y, x))
            if tile.cost != 1.0 and tile.walkable:
                costs[(y, x)] = tile.cost
    
    # Set entities
    jerry_entity = game_map.get_entity_by_type('jerry')[0]
    cheese_entity = game_map.get_entity_by_type('cheese')[0]
    
    jerry_pos = (jerry_entity.y, jerry_entity.x)
    cheese_pos = (cheese_entity.y, cheese_entity.x)
    
    # Tạo GameState với đầy đủ tham số
    state = GameState(
        jerry_pos=jerry_pos,
        jerry_hp=3,
        jerry_max_hp=3,
        jerry_stunned_turns=0,
        enemies=(),  # Không có enemy trong level 1
        walls=frozenset(walls),
        cheese_pos=cheese_pos,
        grid_size=game_map.width,
        turn=0,
        score=0,
        costs=costs
    )
    
    # Khởi tạo renderer (không truyền cell_size, để tự động tính)
    renderer = Renderer(grid_size=15)
    renderer.load_level_assets(1)
    
    # Set thuật toán mẫu
    renderer.set_algorithm("BFS")
    
    # Cập nhật thống kê mẫu
    renderer.update_ai_stats(
        nodes_visited=45,
        path_length=23,
        time_taken=0.125,
        success=False
    )
    
    # Vẽ màn hình
    clock = pygame.time.Clock()
    running = True
    
    print("=" * 60)
    print("TEST LAYOUT MỚI - LEVEL 1")
    print("=" * 60)
    print("Kích thước cửa sổ:", renderer.screen.get_size())
    print("Bảng trái:", renderer.left_panel_width, "pixels")
    print("Grid:", renderer.grid_size, "x", renderer.grid_size)
    print("Cell size:", renderer.cell_size, "pixels")
    print("=" * 60)
    print("ĐIỀU KHIỂN:")
    print("  ESC - Thoát")
    print("  F1  - Đổi thuật toán AI")
    print("  SPACE - Toggle thống kê AI")
    print("=" * 60)
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F1:
                    # Đổi thuật toán
                    algos = ["BFS", "DFS", "UCS", "A*", "Greedy"]
                    current_idx = algos.index(renderer.selected_algorithm)
                    next_idx = (current_idx + 1) % len(algos)
                    renderer.set_algorithm(algos[next_idx])
                    print(f"Đổi thuật toán: {renderer.selected_algorithm}")
                elif event.key == pygame.K_SPACE:
                    # Toggle thống kê
                    if renderer.ai_stats['success']:
                        renderer.reset_ai_stats()
                        print("Reset thống kê AI")
                    else:
                        renderer.update_ai_stats(
                            nodes_visited=127,
                            path_length=45,
                            time_taken=0.523,
                            success=True
                        )
                        print("Cập nhật thống kê AI: THÀNH CÔNG")
        
        # Vẽ màn hình
        renderer.draw_state(state, flip=True)
        clock.tick(30)
    
    renderer.quit()
    print("Đã đóng chương trình")

if __name__ == "__main__":
    main()
