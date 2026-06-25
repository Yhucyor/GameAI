import math
import random
from agents.base_agent import BaseAgent
from core.action import Action

class SimulatedAnnealingAgent(BaseAgent):
    def __init__(self, seed=0, max_iterations=1,
                 initial_temperature=10.0, cooling_rate=0.95):
        self.max_iterations = max_iterations
        self.initial_temperature = initial_temperature
        self.cooling_rate = cooling_rate
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        self._rng.seed(seed)

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy nước đi tiếp theo của Chuột."""
        self._visited_log = []  # Làm mới nhật ký trước mỗi lần tìm kiếm
        self._current_path = []

        path = self._sa(state)
        self._current_path = path

        # Nếu không có đường đi hoặc đã ở Đích, đứng yên
        if not path or len(path) < 2:
            return Action.STAY

        # Lấy ô tiếp theo trên lộ trình tìm được
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _sa(self, state):
        start = state.jerry_pos
        goal  = state.cheese_pos

        current_path = [start]
        current_pos = start
        current_cost = self._manhattan_distance(current_pos, goal)

        self._visited_log.append(current_pos)

        temperature = self.initial_temperature

        for _ in range(self.max_iterations):
            if current_pos == goal:
                break
            if temperature <= 0.01:
                break

            neighbors = sorted(state.get_neighbors(current_pos))
            
            # Tránh đi vào vị trí của mèo
            if hasattr(state, 'cat_pos'):
                neighbors = [n for n in neighbors if n != state.cat_pos]
                
            if not neighbors:
                break
                
            for neighbor in neighbors:
                if neighbor not in self._visited_log:
                    self._visited_log.append(neighbor)
                
            next_pos = self._rng.choice(neighbors)
            next_cost = self._manhattan_distance(next_pos, goal)

            delta = next_cost - current_cost
            
            accepted = False
            if delta < 0:
                accepted = True
            else:
                p = math.exp(-delta / temperature)
                if self._rng.random() < p:
                    accepted = True
                    
            if accepted:
                current_pos = next_pos
                current_cost = next_cost
                current_path.append(current_pos)
                self._visited_log.append(current_pos)

            temperature *= self.cooling_rate

        return current_path

    def _manhattan_distance(self, pos1, pos2):
        """Hàm Heuristic tính khoảng cách Manhattan giữa 2 tọa độ trên Grid."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _pos_to_action(self, pos, next_pos):
        """Chuyển đổi tọa độ thành hành động."""
        dr = next_pos[0] - pos[0]
        dc = next_pos[1] - pos[1]
        mapping = {(-1, 0): Action.UP, (1, 0): Action.DOWN,
                   (0, -1): Action.LEFT, (0, 1): Action.RIGHT}
        return mapping.get((dr, dc), Action.STAY)

    def get_visited_log(self):
        """Trả về log để visualizer vẽ quá trình duyệt."""
        return self._visited_log
