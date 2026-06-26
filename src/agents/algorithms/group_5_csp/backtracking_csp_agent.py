from agents.base_agent import BaseAgent
from core.action import Action
from typing import List, Tuple, Optional, Dict


class BacktrackingCSPAgent(BaseAgent):
    """
    Thuật toán Backtracking Search cho Constraint Satisfaction Problem (CSP).
    
    Áp dụng cho Level 5 - Sân Vườn (Stealth/Patrol):
    - Jerry cần tìm đường đến cheese
    - Spike tuần tra theo lộ trình cố định
    - Ràng buộc: Jerry KHÔNG được gặp Spike tại cùng vị trí và thời điểm
    
    CSP Variables: 
        - X_t: Vị trí của Jerry tại thời điểm t (t = 0, 1, 2, ..., max_time)
    
    Domain: 
        - D_t: Tập các vị trí hợp lệ Jerry có thể đến tại thời điểm t
    
    Constraints:
        - C1: X_t phải là ô không phải tường
        - C2: X_t+1 phải kề với X_t (di chuyển hợp lệ)
        - C3: X_t ≠ Spike_position_at_time_t (tránh Spike)
        - C4: X_max_time = cheese_pos (đến đích)
    
    Kỹ thuật tối ưu:
        - MRV (Minimum Remaining Values): Chọn biến có ít giá trị hợp lệ nhất
        - Degree Heuristic: Chọn biến có nhiều ràng buộc nhất
        - Least Constraining Value: Chọn giá trị ít cản trở nhất
        - Arc Consistency (AC-3): Loại bỏ giá trị không nhất quán sớm
    """
    
    def __init__(self):
        self.plan = []  # Kế hoạch đường đi (list of positions)
        self.current_step = 0
        self._visited_log = []  # Các trạng thái đã duyệt
        self._grid_size = 0
        self._walls = frozenset()
        self._spike_patrol_path = []  # Lộ trình tuần tra của Spike
        self._current_path = []  # Đường đi hiện tại để AIEvaluator hiển thị
        
    def set_spike_patrol_path(self, patrol_path: List[Tuple[int, int]]):
        """Thiết lập lộ trình tuần tra của Spike."""
        self._spike_patrol_path = patrol_path
        
    def _get_spike_position_at_time(self, time: int) -> Tuple[int, int]:
        """Tính vị trí của Spike tại thời điểm t dựa vào patrol path."""
        if not self._spike_patrol_path:
            return (-1, -1)  # Spike không tồn tại
        
        # Spike đi vòng lặp theo patrol path
        path_length = len(self._spike_patrol_path)
        return self._spike_patrol_path[time % path_length]
    
    def _get_neighbors(self, pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Lấy các ô kề với pos (UP, DOWN, LEFT, RIGHT)."""
        r, c = pos
        neighbors = []
        
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < self._grid_size and 
                0 <= nc < self._grid_size and 
                (nr, nc) not in self._walls and
                self._state.get_cost((nr, nc)) < 3.0):
                neighbors.append((nr, nc))
        
        return neighbors
    
    def _is_consistent(self, assignment: Dict[int, Tuple[int, int]], 
                       var: int, value: Tuple[int, int]) -> bool:
        """
        Kiểm tra tính nhất quán khi gán value cho biến var.
        
        Args:
            assignment: Dict[time -> position] - Các biến đã gán
            var: time step cần gán
            value: position cần gán cho var
        
        Returns:
            True nếu gán này không vi phạm ràng buộc
        """
        # C1: Không phải tường
        if value in self._walls:
            return False
        
        # C3: Không gặp Spike
        spike_pos = self._get_spike_position_at_time(var)
        if value == spike_pos:
            return False
        
        # C2: Di chuyển hợp lệ từ bước trước (nếu có)
        if var > 0 and (var - 1) in assignment:
            prev_pos = assignment[var - 1]
            # Kiểm tra prev_pos và value có kề nhau không
            if value not in self._get_neighbors(prev_pos) and value != prev_pos:
                return False
        
        # C4: Đảm bảo khoảng cách Manhattan đến đích không vượt quá số bước còn lại
        dist = abs(value[0] - self._cheese_pos[0]) + abs(value[1] - self._cheese_pos[1])
        if hasattr(self, '_current_max_time') and dist > (self._current_max_time - var):
            return False
        
        return True
    
    def _get_domain(self, var: int, assignment: Dict[int, Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Lấy domain (miền giá trị) cho biến var dựa trên assignment hiện tại.
        
        Áp dụng Arc Consistency để loại bỏ giá trị không hợp lệ sớm.
        """
        if var == 0:
            # Biến đầu tiên: chỉ có vị trí xuất phát
            return [assignment.get(0, self._start_pos)]
        
        # Lấy vị trí ở bước trước
        prev_pos = assignment.get(var - 1)
        if prev_pos is None:
            return []
        
        # Domain = các ô kề + ô hiện tại (đứng yên)
        domain = self._get_neighbors(prev_pos) + [prev_pos]
        
        # Loại bỏ các giá trị vi phạm ràng buộc
        valid_domain = []
        for value in domain:
            if self._is_consistent(assignment, var, value):
                valid_domain.append(value)
        
        return valid_domain
    
    def _select_unassigned_variable(self, assignment: Dict[int, Tuple[int, int]], 
                                   max_time: int) -> Optional[int]:
        """
        Chọn biến chưa được gán để xử lý tiếp.
        
        QUAN TRỌNG: Phải gán tuần tự theo thời gian (0, 1, 2, ...) 
        vì mỗi bước phụ thuộc vào bước trước.
        Không thể dùng MRV thuần túy ở đây!
        """
        # Tìm biến nhỏ nhất chưa được gán (gán tuần tự)
        for t in range(max_time + 1):
            if t not in assignment:
                return t
        
        return None
    
    def _order_domain_values(self, var: int, assignment: Dict[int, Tuple[int, int]], 
                            domain: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Sắp xếp các giá trị trong domain theo thứ tự ưu tiên.
        
        Áp dụng Least Constraining Value heuristic:
        - Chọn giá trị ít cản trở các biến tiếp theo nhất
        - Ưu tiên giá trị giữ lại nhiều lựa chọn nhất cho tương lai
        """
        # Tính điểm cho mỗi giá trị
        value_scores = []
        
        for value in domain:
            # Tạo assignment tạm thời
            temp_assignment = assignment.copy()
            temp_assignment[var] = value
            
            # Đếm số lựa chọn còn lại cho bước tiếp theo
            next_domain = self._get_domain(var + 1, temp_assignment)
            score = len(next_domain)  # Càng nhiều lựa chọn càng tốt
            
            # Bonus: Ưu tiên di chuyển về phía cheese (heuristic bổ sung)
            distance_to_cheese = abs(value[0] - self._cheese_pos[0]) + abs(value[1] - self._cheese_pos[1])
            score += 100 - distance_to_cheese  # Càng gần cheese càng tốt
            
            value_scores.append((value, score))
        
        # Sắp xếp giảm dần theo score (giá trị tốt nhất trước)
        value_scores.sort(key=lambda x: x[1], reverse=True)
        
        return [value for value, score in value_scores]
    
    def _backtrack(self, assignment: Dict[int, Tuple[int, int]], 
                  max_time: int, depth: int = 0) -> Optional[Dict[int, Tuple[int, int]]]:
        """
        Thuật toán Backtracking chính.
        
        Returns:
            Dict[time -> position] nếu tìm thấy lời giải, None nếu thất bại
        """
        # Log trạng thái đã duyệt
        if assignment:
            last_pos = assignment.get(max(assignment.keys()), self._start_pos)
            if last_pos not in self._visited_log:
                self._visited_log.append(last_pos)
        
        # Base case: Đã gán đủ tất cả biến
        if len(assignment) == max_time + 1:
            # Kiểm tra điều kiện C4: Đến đích
            if assignment[max_time] == self._cheese_pos:
                return assignment
            else:
                return None
        
        # Chọn biến chưa gán (gán tuần tự theo thời gian)
        var = self._select_unassigned_variable(assignment, max_time)
        
        if var is None:
            return None
        
        # Lấy domain và sắp xếp (Least Constraining Value heuristic)
        domain = self._get_domain(var, assignment)
        
        if not domain:
            return None
        
        ordered_domain = self._order_domain_values(var, assignment, domain)
        
        # Thử từng giá trị trong domain
        for value in ordered_domain:
            if self._is_consistent(assignment, var, value):
                # Gán giá trị
                assignment[var] = value
                
                # Đệ quy
                result = self._backtrack(assignment, max_time, depth + 1)
                
                if result is not None:
                    return result
                
                # Backtrack: Gỡ bỏ gán
                del assignment[var]
        
        # Không tìm thấy lời giải với biến này
        return None
    
    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        """
        Giải CSP để tìm đường đi tránh Spike.
        
        Returns:
            List of positions hoặc None nếu không tìm thấy
        """
        self._start_pos = state.jerry_pos
        self._cheese_pos = state.cheese_pos
        self._grid_size = state.grid_size
        self._walls = state.walls
        self._state = state
        self._visited_log = []
        
        # Ước lượng thời gian tối đa cần thiết (Manhattan distance + buffer)
        manhattan_dist = abs(self._start_pos[0] - self._cheese_pos[0]) + \
                        abs(self._start_pos[1] - self._cheese_pos[1])
        
        # TĂNG max_time để có nhiều thời gian tránh Spike hơn
        max_time = min(manhattan_dist * 4, 60)  # Tăng buffer và giới hạn
        
        # Thử nhiều giá trị max_time khác nhau nếu không tìm được
        for attempt_max_time in [manhattan_dist, manhattan_dist + 5, manhattan_dist + 10, manhattan_dist + 15]:
            # Khởi tạo assignment với vị trí xuất phát
            initial_assignment = {0: self._start_pos}
            self._current_max_time = attempt_max_time
            
            # Chạy backtracking
            solution = self._backtrack(initial_assignment, attempt_max_time)
            
            if solution:
                # Chuyển dict thành list theo thứ tự thời gian
                path = [solution[t] for t in range(len(solution))]
                self._current_path = path
                return path
        
        self._current_path = []
        return None
    
    def get_action(self, state) -> Action:
        """
        Hàm chính được Engine gọi để lấy hành động tiếp theo.
        """
        # Lập kế hoạch mới nếu chưa có hoặc đã thực hiện xong
        if not self.plan or self.current_step >= len(self.plan):
            self.plan = self._solve_csp(state)
            self.current_step = 0
            
            if not self.plan:
                return Action.STAY
        
        # Lấy vị trí tiếp theo trong plan
        if self.current_step + 1 < len(self.plan):
            current_pos = state.jerry_pos
            next_pos = self.plan[self.current_step + 1]
            
            # Chuyển đổi vị trí thành action
            dr = next_pos[0] - current_pos[0]
            dc = next_pos[1] - current_pos[1]
            
            self.current_step += 1
            
            if dr == -1:
                return Action.UP
            elif dr == 1:
                return Action.DOWN
            elif dc == -1:
                return Action.LEFT
            elif dc == 1:
                return Action.RIGHT
            else:
                return Action.STAY
        
        return Action.STAY
    
    def get_visited_log(self) -> List[Tuple[int, int]]:
        """Trả về các trạng thái đã duyệt trong quá trình tìm kiếm."""
        return self._visited_log
