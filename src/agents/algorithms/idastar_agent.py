from agents.base_agent import BaseAgent
from core.action import Action

class IDAStarAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm IDA* (Iterative Deepening A*)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột."""
        self._visited_log = []
        path = self._ida_star(state)
        
        if not path or len(path) < 2:
            return Action.STAY
            
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _heuristic(self, pos, goal):
        """Tính khoảng cách Manhattan (chi phí h)."""
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def _ida_star(self, state):
        """Vòng lặp bên ngoài quản lý ngưỡng giới hạn (threshold) - Tương tự vòng lặp depth của IDS."""
        start = state.jerry_pos
        goal = state.cheese_pos
        
        # Ngưỡng ban đầu chính là khoảng cách từ điểm xuất phát đến đích
        threshold = self._heuristic(start, goal)
        
        # Vòng lặp thay cho for depth in range(0, 100)
        while True:
            # Gọi DLS với giới hạn threshold hiện tại
            result_path, next_threshold = self._dls(state, threshold)
            
            if result_path is not None:
                return result_path # Tìm thấy đích ("Thành công")
                
            if next_threshold == float('inf'):
                return [] # Không còn đường nào để đi ("Thất bại")
                
            # Cập nhật ngưỡng mới cho vòng lặp tiếp theo
            threshold = next_threshold

    def _dls(self, state, threshold):
        """Hàm duyệt sâu giới hạn (Tương đương hàm DLS trong code của bạn)."""
        start = state.jerry_pos
        goal = state.cheese_pos
        
        # frontier dùng Stack, lưu tuple: (mảng_đường_đi, chi_phí_g_thực_tế)
        frontier = [([start], 0)]
        
        # Biến lưu lại giá trị f nhỏ nhất bị vượt ngưỡng (để dùng cho vòng lặp sau)
        min_exceeded = float('inf')
        
        while frontier:
            path, g = frontier.pop()
            current = path[-1]
            
            self._visited_log.append(current)
            
            # isGoal() -> Trả về đường đi
            if current == goal:
                return path, threshold 
                
            # expand() -> Duyệt các đỉnh kề
            for neighbor in state.get_neighbors(current):
                if hasattr(state, 'cat_pos') and neighbor == state.cat_pos:
                    continue
                    
                # is_cycle(): Chỉ đi tiếp nếu ô kề chưa nằm trong đường đi hiện tại (chống lặp vòng tròn)
                if neighbor not in path:
                    new_g = g + 1
                    f = new_g + self._heuristic(neighbor, goal)
                    
                    # Nếu tổng chi phí vượt ngưỡng -> "Cutoff", ghi nhận lại giá trị f này
                    if f > threshold:
                        min_exceeded = min(min_exceeded, f)
                    else:
                        # Nối neighbor vào path và đẩy vào Stack
                        frontier.append((path + [neighbor], new_g))
                        
        # Trả về None (báo hiệu failure/cutoff) kèm theo ngưỡng mới nhỏ nhất vừa bị chặn
        return None, min_exceeded

    def _pos_to_action(self, pos, next_pos):
        """Dịch tọa độ thành hướng di chuyển Action."""
        dr, dc = next_pos[0] - pos[0], next_pos[1] - pos[1]
        mapping = {(-1, 0): Action.UP, (1, 0): Action.DOWN, (0, -1): Action.LEFT, (0, 1): Action.RIGHT}
        return mapping.get((dr, dc), Action.STAY)

    def get_visited_log(self):
        """Trả về lịch sử duyệt để vẽ hoạt ảnh."""
        return self._visited_log