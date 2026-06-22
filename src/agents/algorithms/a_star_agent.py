import heapq
from agents.base_agent import BaseAgent
from core.action import Action

class AStarAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm A* (A-Star)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer vẽ animation
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột."""
        self._visited_log = [] # Làm mới lại nhật ký duyệt đồ thị mỗi khi bắt đầu tìm
        
        path = self._astar(state)
        
        if not path or len(path) < 2:
            return Action.STAY
            
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _heuristic(self, pos, goal, min_step_cost=1.0):
        """Tính toán khoảng cách Manhattan từ vị trí pos đến goal."""
        distance = abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
        return distance * min_step_cost

    def _minimum_step_cost(self, state):
        costs = [cost for cost in (state.costs or {}).values() if 0 < cost < 3.0]
        return min(costs, default=1.0)

    def _astar(self, state):
        """Hàm thuật toán A* Graph Search xử lý duyệt đồ thị cốt lõi."""
        start = state.jerry_pos
        goal  = state.cheese_pos
        min_step_cost = self._minimum_step_cost(state)
        
        # 1. Khởi tạo tập FRONTIER = {Start}
        # Cấu trúc phần tử trong heap: (f_score, counter, path, g_score)
        # counter giúp tránh lỗi so sánh trực tiếp path khi f_score bằng nhau.
        counter = 0
        h_start = self._heuristic(start, goal, min_step_cost)
        f_start = 0.0 + h_start
        
        frontier = []
        heapq.heappush(frontier, (f_start, counter, [start], 0.0))
        
        # 2. Khởi tạo tập REACHED (lưu trữ các ô đã mở rộng để tránh trùng lặp)
        reached = set()
        
        # g_score lưu chi phí tốt nhất từng ô tìm thấy cho đến nay
        g_score = {start: 0.0}

        # 3. TRONG KHI (FRONTIER không rỗng):
        while frontier:
            # Chọn trạng thái n từ FRONTIER có giá trị f(n) nhỏ nhất
            f_val, _, path, g_val = heapq.heappop(frontier)
            current = path[-1]
            
            # Ghi vào nhật ký vẽ hình của Visualizer
            self._visited_log.append(current)
            
            # b. NẾU n == Goal: TRẢ VỀ "Thành công" và truy xuất lại đường đi
            if current == goal:
                return path
                
            # c. Loại bỏ n khỏi FRONTIER và thêm n vào REACHED
            if current in reached:
                continue
            reached.add(current)
            
            # d. Với mỗi trạng thái m kề với n:
            for neighbor in state.get_neighbors(current):
                # i. Tính toán chi phí thực tế mới: g_new(m) = g(n) + cost(m)
                g_new = g_val + state.get_cost(neighbor)
                
                # ii. NẾU m đã nằm trong REACHED hoặc FRONTIER mà đường đi mới không tốt hơn -> bỏ qua
                if neighbor in g_score and g_new >= g_score[neighbor]:
                    continue
                    
                # Cập nhật chi phí tốt nhất cho neighbor
                g_score[neighbor] = g_new
                h_val = self._heuristic(neighbor, goal, min_step_cost)
                f_val = g_new + h_val
                counter += 1
                
                # iv. Thêm m vào FRONTIER (hoặc đẩy phiên bản cập nhật tốt hơn vào)
                heapq.heappush(frontier, (f_val, counter, path + [neighbor], g_new))
                
        # 4. TRẢ VỀ "Thất bại"
        return []

    def _pos_to_action(self, pos, next_pos):
        """Hàm tiện ích: Dịch tọa độ chênh lệch thành hướng di chuyển Action Enum."""
        dr = next_pos[0] - pos[0]
        dc = next_pos[1] - pos[1]
        
        mapping = {
            (-1, 0): Action.UP, 
            (1, 0): Action.DOWN,
            (0, -1): Action.LEFT, 
            (0, 1): Action.RIGHT
        }
        return mapping.get((dr, dc), Action.STAY)

    def get_visited_log(self):
        """Getter trả về lịch sử duyệt (chỉ dùng cho mục đích vẽ Visualizer)."""
        return self._visited_log
