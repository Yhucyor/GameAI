import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from core.game_state import GameState
from agents.algorithms.group_1_2_search.ucs_agent import UCSAgent 
from ui.renderer import Renderer
from ui.visualizer import Visualizer

def test_ucs_visualizer():
    # Tạo map kích thước 13x13 với chướng ngại vật dạng bức tường song song
    walls = set()
    for r in range(2, 11):
        walls.add((r, 4)) # Tường dọc bên trái
    for r in range(2, 11):
        walls.add((r, 8)) # Tường dọc bên phải
        
    state = GameState(
        tom_pos=None,
        jerry_pos=(6, 2),    # Chuột ở phía bên trái ngoài cùng
        walls=frozenset(walls),
        cheese_pos=(6, 10),  # Phô mai ở phía bên phải ngoài cùng
        grid_size=13
    )
    
    agent = UCSAgent()
    path = agent._ucs(state)
    visited_log = agent.get_visited_log()
    
    renderer = Renderer(cell_size=45, grid_size=state.grid_size)
    visualizer = Visualizer(renderer)
    
    print("Đang hiển thị hoạt ảnh Uniform Cost Search (UCS)...")
    print(f"UCS đã duyệt qua: {len(visited_log)} ô.")
    if path:
        print(f"Đường đi tối ưu ngắn nhất tìm thấy: {len(path)} bước.")
    else:
        print("UCS không tìm thấy đường đi!")
        
    # Kích hoạt animation chạy thuật toán
    visualizer.animate_search(state, visited_log, path, speed=0.04)
    
    running = True
    clock = __import__('pygame').time.Clock()
    while running:
        running = renderer.handle_events()
        clock.tick(30)
        
    renderer.quit()

if __name__ == "__main__":
    test_ucs_visualizer()