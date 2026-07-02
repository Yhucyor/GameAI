import os
import sys

# Đảm bảo có thể import các module trong src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.game_engine import GameEngine
from agents.algorithms.group_4_complex_environments.and_or_search_graph_agent import AndOrSearchGraphAgent

def format_plan(plan, level=0):
    if plan is None:
        return "None (Thất bại)"
    if plan == []:
        return "[] (Thành công - Đã đến đích)"
    
    if isinstance(plan, list) and len(plan) == 2:
        action, dictionary = plan
        indent = "    " * level
        result = f"[\n{indent}    {action},\n{indent}    {{\n"
        for pos, subplan in dictionary.items():
            result += f"{indent}        {pos}: "
            if subplan == "LOOP":
                result += '"LOOP",\n'
            elif subplan == []:
                result += "[],\n"
            else:
                # Đệ quy để format lồng nhau
                # Thêm khoảng trắng đầu dòng cho kết quả đệ quy
                sub_formatted = format_plan(subplan, level + 2).lstrip()
                result += f"{sub_formatted},\n"
        result += f"{indent}    }}\n{indent}]"
        return result
    return str(plan)

def main():
    # Load một map bất kỳ (Level 1)
    map_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "levels", "level_1.json")
    
    print(f"Loading map: {os.path.basename(map_file)}")
    # Khởi tạo game engine để tự động parse map thành GameState
    engine = GameEngine(map_file, enable_wind=True)
    state = engine.state
    
    print(f"Tọa độ xuất phát Jerry: {state.jerry_pos}")
    print(f"Tọa độ đích Phô Mai: {state.cheese_pos}")
    print("-" * 50)
    
    # Khởi tạo tác tử (Agent)
    agent = AndOrSearchGraphAgent(max_nodes=5000)
    
    # Kích hoạt thuật toán tạo plan
    print("Đang chạy And-Or Graph Search để lập Cẩm nang...\n")
    plan = agent._and_or_graph_search(state)
    
    # In kết quả
    print("CẤU TRÚC PLAN KẾT QUẢ:")
    print(format_plan(plan))

if __name__ == "__main__":
    main()
