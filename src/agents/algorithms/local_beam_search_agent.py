import random
from agents.base_agent import BaseAgent
from core.action import Action

class LocalBeamSearchAgent(BaseAgent):
    """
    Đại diện cho Thuật toán Tìm kiếm Chùm cục bộ - Local Beam Search (LBS).
    Khởi tạo k trạng thái ngẫu nhiên bằng cách đi ngẫu nhiên ngắn từ Start.
    Sau đó ở mỗi bước, mở rộng toàn bộ k trạng thái, kiểm tra đích,
    và chọn ra k trạng thái tốt nhất (có khoảng cách Manhattan tới đích ngắn nhất) để đi tiếp.
    """
    
    def __init__(self, k=5, max_steps=250, seed=0):
        self.k = k
        self.max_steps = max_steps
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        self._rng.seed(seed)

    def get_action(self, state):
        self._visited_log = []
        self._current_path = []
        
        path = self._local_beam_search(state)
        self._current_path = path
        
        if not path or len(path) < 2:
            return Action.STAY
            
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _manhattan_distance(self, pos1, pos2):
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _local_beam_search(self, state):
        start = state.jerry_pos
        goal  = state.cheese_pos
        
        # 1. Khởi tạo Current_State_set bằng cách sinh ngẫu nhiên k trạng thái từ Start
        current_states = [(start, [start])]
        visited_positions = {start}
        
        attempts = 0
        while len(current_states) < self.k and attempts < self.k * 50:
            attempts += 1
            curr = start
            path = [start]
            steps = self._rng.randint(1, 6)
            for _ in range(steps):
                neighbors = sorted(state.get_neighbors(curr))
                # Loại trừ vị trí mèo
                neighbors = [n for n in neighbors if not (hasattr(state, 'cat_pos') and n == state.cat_pos)]
                if neighbors:
                    unvisited = [neighbor for neighbor in neighbors if neighbor not in path]
                    if not unvisited:
                        break
                    curr = self._rng.choice(unvisited)
                    path.append(curr)
            if curr not in visited_positions:
                visited_positions.add(curr)
                current_states.append((curr, path))
                
        # Nếu vẫn chưa đủ k trạng thái, sinh thêm từ hàng xóm trực tiếp
        if len(current_states) < self.k:
            for neighbor in state.get_neighbors(start):
                if hasattr(state, 'cat_pos') and neighbor == state.cat_pos:
                    continue
                if neighbor not in visited_positions:
                    visited_positions.add(neighbor)
                    current_states.append((neighbor, [start, neighbor]))
                    if len(current_states) == self.k:
                        break
                        
        # Ghi nhận các trạng thái khởi đầu vào log
        for curr_pos, path in current_states:
            self._visited_log.append(curr_pos)
            if curr_pos == goal:
                return path
                
        # 2. Vòng lặp tìm kiếm chính
        step_count = 0
        while step_count < self.max_steps:
            step_count += 1
            neighbor_states = {}
            
            # 2.1. Sinh các trạng thái lân cận cho mỗi trạng thái hiện tại
            for curr_pos, path in current_states:
                neighbors = state.get_neighbors(curr_pos)
                for neighbor in neighbors:
                    if hasattr(state, 'cat_pos') and neighbor == state.cat_pos:
                        continue
                    if neighbor not in path: # Tránh lặp lại ô trong cùng một đường đi
                        candidate = path + [neighbor]
                        previous = neighbor_states.get(neighbor)
                        if previous is None or len(candidate) < len(previous):
                            neighbor_states[neighbor] = candidate
                        
            # 2.2. Kiểm tra bế tắc
            if not neighbor_states:
                current_states.sort(
                    key=lambda x: (self._manhattan_distance(x[0], goal), x[0])
                )
                best_pos, best_path = current_states[0]
                return best_path

            expanded_states = list(neighbor_states.items())
                
            # Ghi nhận tất cả các trạng thái mới mở rộng vào log
            for neighbor, path in expanded_states:
                self._visited_log.append(neighbor)
                
            # 2.3. Kiểm tra đích
            for neighbor, path in expanded_states:
                if neighbor == goal:
                    return path
                    
            # 2.4. Lựa chọn chùm: Sắp xếp theo Manhattan distance tốt dần và giữ lại k trạng thái
            expanded_states.sort(
                key=lambda x: (self._manhattan_distance(x[0], goal), x[0])
            )
            current_states = expanded_states[:self.k]
            
        # Trả về đường đi tốt nhất tìm được sau khi hết số bước tối đa
        current_states.sort(
            key=lambda x: (self._manhattan_distance(x[0], goal), x[0])
        )
        best_pos, best_path = current_states[0]
        return best_path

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
        return self._visited_log
