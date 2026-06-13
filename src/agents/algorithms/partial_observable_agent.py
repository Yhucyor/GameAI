import heapq
from agents.base_agent import BaseAgent
from core.action import Action

class PartialObservableAgent(BaseAgent):
    """
    Thuật toán Tìm kiếm trong Môi trường Quan sát Một phần (Partially Observable).
    (Nhóm 4: Searching in Complex Environments).
    
    Cơ chế (Replanning A* / Online Search cơ bản):
    1. Agent bắt đầu mà không biết vị trí các bức tường (Belief State trống). Nó giả định mọi thứ là đường đi.
    2. Ở mỗi lượt (Turn), cảm biến (Sensor) chỉ nhìn thấy các ô xung quanh trong bán kính `vision_radius`.
    3. Nếu phát hiện tường thật, nó đưa vào "Trạng thái niềm tin" (Belief State / known_walls).
    4. Nếu đường đi cũ (kế hoạch trước đó) đâm đầu vào bức tường vừa phát hiện, hủy kế hoạch.
    5. Tính lại đường đi mới (Replanning) bằng A* dựa trên những gì nó đã khám phá được.
    """
    
    def __init__(self, vision_radius=2):
        # Bán kính tầm nhìn của Jerry (Fog of War)
        self.vision_radius = vision_radius
        
        # Belief State: Bản đồ mà Jerry tự vẽ trong não
        self.known_walls = set()  
        
        # Kế hoạch di chuyển hiện tại
        self.current_path = []
        
        # Nhật ký suy nghĩ để Visualizer vẽ đồ họa
        self._visited_log = []

    def _update_belief_state(self, state):
        """Cảm biến nhận diện môi trường: Quét các ô xung quanh Jerry trong bán kính."""
        r, c = state.jerry_pos
        for dr in range(-self.vision_radius, self.vision_radius + 1):
            for dc in range(-self.vision_radius, self.vision_radius + 1):
                # Quét theo khoảng cách Manhattan (hình thoi)
                if abs(dr) + abs(dc) <= self.vision_radius:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size:
                        # Nếu ô này ngoài đời thực là tường, ghi nhớ nó vào não
                        if (nr, nc) in state.walls:
                            self.known_walls.add((nr, nc))

    def _get_belief_neighbors(self, pos, grid_size):
        """Trả về các ô hợp lệ dựa trên NIỀM TIN (Belief State) thay vì bản đồ thực tế."""
        r, c = pos
        moves = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]
        return [(nr, nc) for nr, nc in moves
                if 0 <= nr < grid_size and 0 <= nc < grid_size
                and (nr, nc) not in self.known_walls]

    def _heuristic(self, pos, goal):
        """Hàm Heuristic khoảng cách Manhattan."""
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def _replanning_astar(self, state):
        """Tính toán đường đi bằng A* trên Không gian Niềm tin (Belief Space)."""
        start = state.jerry_pos
        goal = state.cheese_pos
        
        counter = 0
        frontier = []
        heapq.heappush(frontier, (self._heuristic(start, goal), counter, [start], 0.0))
        
        reached = set()
        g_score = {start: 0.0}

        while frontier:
            f_val, _, path, g_val = heapq.heappop(frontier)
            current = path[-1]
            
            # Ghi log những ô nó đang nhẩm tính
            self._visited_log.append(current)
            
            if current == goal:
                return path
                
            if current in reached:
                continue
            reached.add(current)
            
            # Sử dụng _get_belief_neighbors thay vì state.get_neighbors
            for neighbor in self._get_belief_neighbors(current, state.grid_size):
                g_new = g_val + 1.0  # Tạm thời coi cost = 1 cho môi trường chưa biết
                
                if neighbor in g_score and g_new >= g_score[neighbor]:
                    continue
                    
                g_score[neighbor] = g_new
                f_val = g_new + self._heuristic(neighbor, goal)
                counter += 1
                heapq.heappush(frontier, (f_val, counter, path + [neighbor], g_new))
                
        return []

    def get_action(self, state):
        """Hàm chính được GameEngine gọi mỗi lượt."""
        self._visited_log = []
        
        # 1. Nhìn xung quanh và cập nhật bản đồ trong não
        self._update_belief_state(state)
        
        # 2. Kiểm tra kế hoạch cũ
        # Nếu ô tiếp theo chuẩn bị bước vào bị phát hiện là tường -> Bỏ kế hoạch
        if self.current_path:
            next_pos = self.current_path[0]
            if next_pos in self.known_walls:
                self.current_path = [] # Phá hủy kế hoạch, buộc phải Replan
        
        # 3. Lập kế hoạch mới nếu cần thiết
        if not self.current_path:
            path = self._replanning_astar(state)
            if not path or len(path) < 2:
                return Action.STAY # Hết đường cứu chữa
            
            # Cắt bỏ vị trí xuất phát, lưu lại các bước tương lai
            self.current_path = path[1:]
            
        # 4. Lấy nước đi đầu tiên trong kế hoạch và thực thi
        next_pos = self.current_path.pop(0)
        
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _pos_to_action(self, pos, next_pos):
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
        """Trả về log để AIEvaluator và Visualizer vẽ."""
        return self._visited_log
