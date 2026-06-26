from agents.base_agent import BaseAgent
from core.action import Action
from typing import List, Tuple, Optional, Dict
import copy


class ForwardCheckingCSPAgent(BaseAgent):
    """
    Thuật toán Backtracking + Forward Checking cho CSP.
    
    Áp dụng cho Level 5 - Sân Vườn (Stealth/Patrol):
    - Jerry cần tìm đường đến cheese trong khi tránh Spike tuần tra.
    
    Khác biệt so với Backtracking thuần:
    - Khi gán giá trị cho biến X_t, Forward Checking ngay lập tức
      cắt tỉa domain của biến X_{t+1} (và kiểm tra tính khả thi).
    - Nếu domain của biến tương lai bị rỗng → fail sớm (fail-fast),
      không cần đệ quy sâu hơn.
    - Giảm đáng kể số node cần duyệt so với Backtracking thuần.
    
    CSP Variables: X_t = vị trí Jerry tại thời điểm t
    Domain: D_t = các ô hợp lệ Jerry có thể đến tại thời điểm t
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
        """Tính vị trí của Spike tại thời điểm t dựa vào patrol path."""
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
        """
        Kiểm tra tính nhất quán khi gán value cho biến var.
        """
        # C1: Không phải tường
        if value in self._walls:
            return False
        
        # C3: Không gặp Spike
        spike_pos = self._get_spike_position_at_time(var)
        if value == spike_pos:
            return False
        
        # C2: Di chuyển hợp lệ từ bước trước
        if var > 0 and (var - 1) in assignment:
            prev_pos = assignment[var - 1]
            if value not in self._get_neighbors(prev_pos) and value != prev_pos:
                return False
        
        # C4: Khoảng cách Manhattan đến đích không vượt quá số bước còn lại
        dist = abs(value[0] - self._cheese_pos[0]) + abs(value[1] - self._cheese_pos[1])
        if dist > (self._current_max_time - var):
            return False
        
        return True
    
    def _forward_check(self, domains: Dict[int, List[Tuple[int, int]]],
                       assignment: Dict[int, Tuple[int, int]],
                       var: int, value: Tuple[int, int]) -> Optional[Dict[int, List[Tuple[int, int]]]]:
        """
        Forward Checking: Sau khi gán value cho biến var,
        cắt tỉa domain của biến kế tiếp (var + 1).
        
        Returns:
            Bản sao domains đã cắt tỉa, hoặc None nếu domain rỗng (fail).
        """
        next_var = var + 1
        if next_var > self._current_max_time:
            return domains
        
        # Deep copy domains để không ảnh hưởng khi backtrack
        new_domains = {}
        for k, v in domains.items():
            new_domains[k] = list(v)
        
        # Tính domain mới cho biến kế tiếp
        # Chỉ giữ lại các giá trị: kề với value + không trùng Spike + trong bounds
        neighbors_of_value = set(self._get_neighbors(value)) | {value}  # Kề hoặc đứng yên
        spike_next = self._get_spike_position_at_time(next_var)
        
        pruned_domain = []
        for candidate in new_domains.get(next_var, []):
            # Phải kề với value hoặc đứng yên
            if candidate not in neighbors_of_value:
                continue
            # Không trùng Spike
            if candidate == spike_next:
                continue
            # Khoảng cách Manhattan phải đủ
            dist = abs(candidate[0] - self._cheese_pos[0]) + abs(candidate[1] - self._cheese_pos[1])
            if dist > (self._current_max_time - next_var):
                continue
            pruned_domain.append(candidate)
        
        if not pruned_domain:
            return None  # Domain rỗng → fail
        
        new_domains[next_var] = pruned_domain
        return new_domains
    
    def _order_domain_values(self, var: int, domain: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Sắp xếp domain theo Least Constraining Value heuristic.
        Ưu tiên các giá trị gần cheese nhất.
        """
        scored = []
        for value in domain:
            distance = abs(value[0] - self._cheese_pos[0]) + abs(value[1] - self._cheese_pos[1])
            # Đếm neighbors hợp lệ (ít ràng buộc hơn = tốt hơn)
            neighbors = self._get_neighbors(value)
            score = len(neighbors) * 10 + (100 - distance)
            scored.append((value, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [v for v, s in scored]
    
    def _backtrack_fc(self, assignment: Dict[int, Tuple[int, int]],
                      domains: Dict[int, List[Tuple[int, int]]],
                      max_time: int) -> Optional[Dict[int, Tuple[int, int]]]:
        """
        Thuật toán Backtracking + Forward Checking chính.
        """
        # Log trạng thái đã duyệt
        if assignment:
            last_pos = assignment.get(max(assignment.keys()), self._start_pos)
            if last_pos not in self._visited_log:
                self._visited_log.append(last_pos)
        
        # Base case: Đã gán đủ tất cả biến
        if len(assignment) == max_time + 1:
            if assignment[max_time] == self._cheese_pos:
                return assignment
            return None
        
        # Chọn biến tiếp theo (gán tuần tự theo thời gian)
        var = None
        for t in range(max_time + 1):
            if t not in assignment:
                var = t
                break
        if var is None:
            return None
        
        # Lấy domain đã được forward check cắt tỉa
        current_domain = domains.get(var, [])
        if not current_domain:
            return None
        
        ordered = self._order_domain_values(var, current_domain)
        
        for value in ordered:
            if self._is_consistent(var, value, assignment):
                # Gán giá trị
                assignment[var] = value
                
                # Forward Check: Cắt tỉa domain biến kế tiếp
                new_domains = self._forward_check(domains, assignment, var, value)
                
                if new_domains is not None:
                    # Đệ quy với domains đã cắt tỉa
                    result = self._backtrack_fc(assignment, new_domains, max_time)
                    if result is not None:
                        return result
                
                # Backtrack
                del assignment[var]
        
        return None
    
    def _init_domains(self, max_time: int) -> Dict[int, List[Tuple[int, int]]]:
        """
        Khởi tạo domain ban đầu cho tất cả biến.
        Domain[t] = tất cả ô walkable không trùng Spike tại thời điểm t.
        """
        # Tính tập tất cả ô walkable
        all_cells = []
        for r in range(self._grid_size):
            for c in range(self._grid_size):
                if (r, c) not in self._walls:
                    all_cells.append((r, c))
        
        domains = {}
        domains[0] = [self._start_pos]  # Biến đầu tiên chỉ có vị trí xuất phát
        
        for t in range(1, max_time + 1):
            spike_pos = self._get_spike_position_at_time(t)
            domain_t = [cell for cell in all_cells if cell != spike_pos]
            domains[t] = domain_t
        
        return domains
    
    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        """
        Giải CSP bằng Backtracking + Forward Checking.
        """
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
            
            # Khởi tạo assignment
            initial_assignment = {0: self._start_pos}
            
            # Forward check ngay từ vị trí xuất phát
            domains = self._forward_check(domains, initial_assignment, 0, self._start_pos)
            if domains is None:
                continue
            
            solution = self._backtrack_fc(initial_assignment, domains, attempt_max_time)
            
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
