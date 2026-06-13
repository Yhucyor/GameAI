import heapq
from agents.base_agent import BaseAgent
from core.action import Action

class NoObservationAgent(BaseAgent):
    """
    Thuật toán Tìm kiếm Mù / Không Quan sát (Sensorless / Conformant Search).
    Thuộc Nhóm 4: Searching in Complex Environments.
    
    Cơ chế hoạt động:
    1. Jerry bị MÙ hoàn toàn. Nó KHÔNG BIẾT mình đang ở tọa độ (x, y) nào trên bản đồ.
    2. Nó tự tạo ra một "Belief State" (Không gian niềm tin) bao gồm TẤT CẢ các ô trống trên bản đồ.
    3. Nó sẽ chạy thuật toán Greedy Best-First Search trên không gian Belief State để tìm một chuỗi hành động (ví dụ: TRÁI, TRÁI, LÊN, LÊN) sao cho mọi vị trí trong Belief State bị dồn ép vào cùng một góc tường.
    4. Khi kích thước của Belief State = 1, tức là nó đã TỰ ĐỊNH VỊ được chính xác nó đang ở đâu (Localized).
    5. Sau khi định vị thành công, nó nhắm mắt chạy theo lộ trình A* cố định từ vị trí đó đến Phô mai.
    """
    
    def __init__(self):
        self.plan = []  # Kế hoạch "nhắm mắt đưa chân" từ đầu đến cuối
        self._visited_log = []

    def _get_walkable_cells(self, state):
        """Lấy tất cả các ô không phải tường."""
        walkable = set()
        for r in range(state.grid_size):
            for c in range(state.grid_size):
                if (r, c) not in state.walls:
                    walkable.add((r, c))
        return walkable

    def _simulate_action(self, belief_state, action, state):
        """Mô phỏng hành động: Di chuyển toàn bộ Belief State theo một hướng.
        Nếu đụng tường thì trạng thái bị kẹt lại."""
        new_belief = set()
        dr, dc = 0, 0
        if action == Action.UP: dr = -1
        elif action == Action.DOWN: dr = 1
        elif action == Action.LEFT: dc = -1
        elif action == Action.RIGHT: dc = 1
        
        for r, c in belief_state:
            nr, nc = r + dr, c + dc
            if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
                new_belief.add((nr, nc))
            else:
                new_belief.add((r, c)) # Bị tường cản lại, giữ nguyên vị trí cũ
                
        return frozenset(new_belief)

    def _bounding_box_size(self, belief_state):
        """Heuristic phụ: Đo mức độ phân tán của Belief State."""
        if not belief_state: return 0
        min_r = min(r for r, c in belief_state)
        max_r = max(r for r, c in belief_state)
        min_c = min(c for r, c in belief_state)
        max_c = max(c for r, c in belief_state)
        return (max_r - min_r) + (max_c - min_c)

    def _find_conformant_plan(self, state):
        """Tìm chuỗi hành động để định vị bản thân."""
        initial_belief = frozenset(self._get_walkable_cells(state))
        
        # Hàng đợi ưu tiên: Ưu tiên Belief State có kích thước nhỏ nhất, sau đó là độ phân tán nhỏ nhất
        frontier = []
        counter = 0
        heapq.heappush(frontier, (len(initial_belief), self._bounding_box_size(initial_belief), counter, initial_belief, []))
        
        explored = set()
        actions = [Action.UP, Action.DOWN, Action.LEFT, Action.RIGHT]
        
        localized_state = None
        localization_plan = []
        
        # Tiết kiệm bộ nhớ bằng cách giới hạn tìm kiếm
        MAX_ITERATIONS = 5000 
        
        while frontier and counter < MAX_ITERATIONS:
            size, spread, _, current_belief, path = heapq.heappop(frontier)
            
            # Lưu lại một điểm trong Belief State để UI biết AI đang nhẩm tính
            self._visited_log.append(list(current_belief)[0])
            
            if size == 1:
                localized_state = list(current_belief)[0]
                localization_plan = path
                break
                
            if current_belief in explored:
                continue
            explored.add(current_belief)
            
            for a in actions:
                new_belief = self._simulate_action(current_belief, a, state)
                if new_belief not in explored:
                    counter += 1
                    heapq.heappush(frontier, (len(new_belief), self._bounding_box_size(new_belief), counter, new_belief, path + [a]))
                    
        if not localized_state:
            # Fallback: Không thể tìm ra cách ép góc hội tụ về 1 điểm (Map quá phẳng hoặc phức tạp)
            # Trong thực tế, AI Conformant sẽ bó tay.
            return []
            
        # Tự định vị thành công! Bắt đầu tìm đường A* từ vị trí đó đến Phô mai
        path_to_goal = self._astar(localized_state, state.cheese_pos, state)
        if not path_to_goal:
            return []
            
        routing_plan = []
        curr = localized_state
        for nxt in path_to_goal[1:]:
            routing_plan.append(self._pos_to_action(curr, nxt))
            curr = nxt
            
        return localization_plan + routing_plan

    def _astar(self, start, goal, state):
        """A* thông thường để đi từ điểm đã định vị đến đích."""
        def heuristic(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
            
        frontier = [(heuristic(start), 0, start, [start])]
        explored = set()
        
        while frontier:
            _, _, curr, path = heapq.heappop(frontier)
            
            if curr == goal:
                return path
                
            if curr in explored:
                continue
            explored.add(curr)
            
            r, c = curr
            moves = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]
            for nr, nc in moves:
                if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
                    if (nr, nc) not in explored:
                        heapq.heappush(frontier, (len(path) + heuristic((nr, nc)), len(path), (nr, nc), path + [(nr, nc)]))
        return []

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

    def get_action(self, state):
        self._visited_log = []
        
        # Nếu chưa có kế hoạch, chỉ tính 1 lần duy nhất từ đầu
        if not self.plan:
            self.plan = self._find_conformant_plan(state)
            
        if self.plan:
            action = self.plan.pop(0)
            self._visited_log.append(state.jerry_pos) # Highlight Jerry position
            return action
            
        return Action.STAY

    def get_visited_log(self):
        return self._visited_log
