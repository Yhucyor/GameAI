from agents.base_agent import BaseAgent
from core.action import Action
from typing import List, Tuple, Optional, Dict
from collections import deque


class AC3CSPAgent(BaseAgent):
    """
    Thuật toán MAC (Maintaining Arc Consistency) = Backtracking + AC-3.
    
    Áp dụng cho Level 5 - Sân Vườn (Stealth/Patrol):
    - Jerry cần tìm đường đến cheese trong khi tránh Spike tuần tra.
    
    Khác biệt so với Forward Checking:
    - Forward Checking chỉ kiểm tra biến kế tiếp X_{t+1}.
    - AC-3 lan truyền ràng buộc DÂY CHUYỀN: Khi domain của X_{t+1}
      bị thu hẹp, tiếp tục kiểm tra X_{t+2}, X_{t+3}, ... cho đến khi
      không thay đổi nữa hoặc phát hiện domain rỗng.
    
    Arc Consistency:
    - Một cung (Xi, Xj) là arc-consistent nếu với mọi giá trị x ∈ D(Xi),
      tồn tại ít nhất một giá trị y ∈ D(Xj) thỏa mãn ràng buộc giữa Xi và Xj.
    - AC-3 đảm bảo tất cả các cung đều consistent trước khi backtracking.
    
    CSP Variables: X_t = vị trí Jerry tại thời điểm t
    Constraints:
        - C1: X_t không phải tường
        - C2: X_{t+1} phải kề với X_t (di chuyển hợp lệ)  
        - C3: X_t ≠ Spike_position_at_time_t (tránh Spike)
        - C4: X_final = cheese_pos (đến đích)
    """
    
    def __init__(self):
        self.plan = []
        self.current_step = 0
        self._visited_log = []
        self._grid_size = 0
        self._walls = frozenset()
        self._spike_patrol_path = []
        self._current_path = []
        
    def set_spike_patrol_path(self, patrol_path: List[Tuple[int, int]]):
        """Thiết lập lộ trình tuần tra của Spike."""
        self._spike_patrol_path = patrol_path
        
    def _get_spike_position_at_time(self, time: int) -> Tuple[int, int]:
        """Tính vị trí của Spike tại thời điểm t."""
        if not self._spike_patrol_path:
            return (-1, -1)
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
    
    def _is_consistent(self, var: int, value: Tuple[int, int],
                       assignment: Dict[int, Tuple[int, int]]) -> bool:
        """Kiểm tra tính nhất quán khi gán value cho biến var."""
        if value in self._walls:
            return False
        
        spike_pos = self._get_spike_position_at_time(var)
        if value == spike_pos:
            return False
        
        if var > 0 and (var - 1) in assignment:
            prev_pos = assignment[var - 1]
            if value not in self._get_neighbors(prev_pos) and value != prev_pos:
                return False
        
        dist = abs(value[0] - self._cheese_pos[0]) + abs(value[1] - self._cheese_pos[1])
        if dist > (self._current_max_time - var):
            return False
        
        return True
    
    def _satisfies_constraint(self, xi: int, val_i: Tuple[int, int],
                               xj: int, val_j: Tuple[int, int]) -> bool:
        """
        Kiểm tra cặp (val_i, val_j) có thỏa ràng buộc giữa biến Xi và Xj không.
        
        Ràng buộc giữa 2 biến liên tiếp (xi, xj = xi+1):
        - val_j phải kề val_i hoặc bằng val_i (đứng yên)
        """
        if abs(xi - xj) == 1:
            # Ràng buộc di chuyển liên tiếp
            if xi < xj:
                # xi → xj: val_j phải kề hoặc bằng val_i
                return val_j in self._get_neighbors(val_i) or val_j == val_i
            else:
                # xj → xi: val_i phải kề hoặc bằng val_j
                return val_i in self._get_neighbors(val_j) or val_i == val_j
        return True
    
    def _revise(self, domains: Dict[int, List[Tuple[int, int]]],
                xi: int, xj: int) -> bool:
        """
        Revise (Sửa đổi) domain của Xi để đảm bảo arc consistency với Xj.
        
        Với mỗi giá trị x ∈ D(Xi): Kiểm tra có tồn tại ít nhất 1 giá trị
        y ∈ D(Xj) sao cho (x, y) thỏa ràng buộc.
        Nếu không → loại x khỏi D(Xi).
        
        Returns:
            True nếu domain của Xi bị thay đổi (revised).
        """
        revised = False
        to_remove = []
        
        for val_i in domains.get(xi, []):
            # Kiểm tra có ít nhất 1 giá trị trong D(Xj) thỏa ràng buộc
            has_support = False
            for val_j in domains.get(xj, []):
                if self._satisfies_constraint(xi, val_i, xj, val_j):
                    has_support = True
                    break
            
            if not has_support:
                to_remove.append(val_i)
                revised = True
        
        for val in to_remove:
            domains[xi].remove(val)
        
        return revised
    
    def _ac3(self, domains: Dict[int, List[Tuple[int, int]]],
             arcs: List[Tuple[int, int]] = None) -> bool:
        """
        Thuật toán AC-3 (Arc Consistency Algorithm #3).
        
        Lan truyền ràng buộc qua tất cả các cung trong CSP.
        Khi domain của một biến bị thu hẹp, kiểm tra lại các biến liên quan.
        
        Args:
            domains: Dict[time → list of positions]
            arcs: Danh sách cung ban đầu. None = tất cả cung.
            
        Returns:
            True nếu CSP vẫn khả thi (không domain nào rỗng).
            False nếu phát hiện domain rỗng (infeasible).
        """
        if arcs is None:
            # Khởi tạo tất cả cung (Xi, Xi+1) và (Xi+1, Xi)
            queue = deque()
            for t in range(self._current_max_time):
                if t in domains and (t + 1) in domains:
                    queue.append((t, t + 1))
                    queue.append((t + 1, t))
        else:
            queue = deque(arcs)
        
        while queue:
            xi, xj = queue.popleft()
            
            if self._revise(domains, xi, xj):
                if not domains.get(xi, []):
                    return False  # Domain rỗng → CSP infeasible
                
                # Thêm lại các cung liên quan (Xk, Xi) cho k ≠ j
                for xk in [xi - 1, xi + 1]:
                    if xk != xj and 0 <= xk <= self._current_max_time and xk in domains:
                        queue.append((xk, xi))
        
        return True
    
    def _init_domains(self, max_time: int) -> Dict[int, List[Tuple[int, int]]]:
        """Khởi tạo domain ban đầu cho tất cả biến."""
        all_cells = []
        for r in range(self._grid_size):
            for c in range(self._grid_size):
                if (r, c) not in self._walls:
                    all_cells.append((r, c))
        
        domains = {}
        domains[0] = [self._start_pos]
        
        for t in range(1, max_time + 1):
            spike_pos = self._get_spike_position_at_time(t)
            domain_t = [cell for cell in all_cells if cell != spike_pos]
            domains[t] = domain_t
        
        return domains
    
    def _order_domain_values(self, var: int, domain: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """Sắp xếp domain theo LCV heuristic."""
        scored = []
        for value in domain:
            distance = abs(value[0] - self._cheese_pos[0]) + abs(value[1] - self._cheese_pos[1])
            neighbors = self._get_neighbors(value)
            score = len(neighbors) * 10 + (100 - distance)
            scored.append((value, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [v for v, s in scored]
    
    def _backtrack_mac(self, assignment: Dict[int, Tuple[int, int]],
                       domains: Dict[int, List[Tuple[int, int]]],
                       max_time: int) -> Optional[Dict[int, Tuple[int, int]]]:
        """
        Thuật toán MAC (Maintaining Arc Consistency):
        Backtracking kết hợp AC-3 tại mỗi bước gán.
        """
        # Log trạng thái đã duyệt
        if assignment:
            last_pos = assignment.get(max(assignment.keys()), self._start_pos)
            if last_pos not in self._visited_log:
                self._visited_log.append(last_pos)
        
        # Base case
        if len(assignment) == max_time + 1:
            if assignment[max_time] == self._cheese_pos:
                return assignment
            return None
        
        # Chọn biến tiếp theo
        var = None
        for t in range(max_time + 1):
            if t not in assignment:
                var = t
                break
        if var is None:
            return None
        
        current_domain = domains.get(var, [])
        if not current_domain:
            return None
        
        ordered = self._order_domain_values(var, current_domain)
        
        for value in ordered:
            if self._is_consistent(var, value, assignment):
                assignment[var] = value
                
                # Deep copy domains
                new_domains = {}
                for k, v in domains.items():
                    new_domains[k] = list(v)
                new_domains[var] = [value]  # Domain của biến đã gán = chỉ 1 giá trị
                
                # Chạy AC-3 với các cung liên quan đến var
                arcs = []
                for neighbor_var in [var - 1, var + 1]:
                    if 0 <= neighbor_var <= max_time and neighbor_var not in assignment:
                        arcs.append((neighbor_var, var))
                
                if self._ac3(new_domains, arcs if arcs else None):
                    result = self._backtrack_mac(assignment, new_domains, max_time)
                    if result is not None:
                        return result
                
                # Backtrack
                del assignment[var]
        
        return None
    
    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        """Giải CSP bằng MAC (Maintaining Arc Consistency)."""
        self._start_pos = state.jerry_pos
        self._cheese_pos = state.cheese_pos
        self._grid_size = state.grid_size
        self._walls = state.walls
        self._state = state
        self._visited_log = []
        
        manhattan_dist = abs(self._start_pos[0] - self._cheese_pos[0]) + \
                        abs(self._start_pos[1] - self._cheese_pos[1])
        
        for attempt_max_time in [manhattan_dist, manhattan_dist + 5, manhattan_dist + 10, manhattan_dist + 15]:
            self._current_max_time = attempt_max_time
            
            # Khởi tạo domains
            domains = self._init_domains(attempt_max_time)
            
            # Chạy AC-3 tiền xử lý để cắt tỉa domains trước khi backtrack
            if not self._ac3(domains):
                continue  # CSP infeasible với max_time này
            
            initial_assignment = {0: self._start_pos}
            
            solution = self._backtrack_mac(initial_assignment, domains, attempt_max_time)
            
            if solution:
                path = [solution[t] for t in range(len(solution))]
                self._current_path = path
                return path
        
        self._current_path = []
        return None
    
    def get_action(self, state) -> Action:
        """Hàm chính được Engine gọi để lấy hành động tiếp theo."""
        if not self.plan or self.current_step >= len(self.plan):
            self.plan = self._solve_csp(state)
            self.current_step = 0
            if not self.plan:
                return Action.STAY
        
        if self.current_step + 1 < len(self.plan):
            current_pos = state.jerry_pos
            next_pos = self.plan[self.current_step + 1]
            
            dr = next_pos[0] - current_pos[0]
            dc = next_pos[1] - current_pos[1]
            self.current_step += 1
            
            if dr == -1: return Action.UP
            elif dr == 1: return Action.DOWN
            elif dc == -1: return Action.LEFT
            elif dc == 1: return Action.RIGHT
            else: return Action.STAY
        
        return Action.STAY
    
    def get_visited_log(self) -> List[Tuple[int, int]]:
        """Trả về các trạng thái đã duyệt trong quá trình tìm kiếm."""
        return self._visited_log
