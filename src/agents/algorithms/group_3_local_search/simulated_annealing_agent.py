import math
import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class SimulatedAnnealingAgent(BaseAgent):
    def __init__(self, seed=0, max_iterations=100, initial_temperature=10.0, cooling_rate=0.95, min_temperature=0.01):
        #Khởi tạo các thông số cho thuật toán
        #Số bước tối đa
        self.max_iterations = max_iterations
        #Nhiệt độ ban đầu 
        self.initial_temperature = initial_temperature
        #Tỷ lệ giảm nhiệt 
        self.cooling_rate = cooling_rate
        #Nhiệt độ nhỏ nhất 
        self.min_temperature = min_temperature
        #Để xác xuất mỗi lần là giống nhau (chạy lại)
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        self._rng.seed(seed)

    def get_action(self, state):
        self._visited_log = []
        self._current_path = self._sa(state)
        return first_step_action(state.jerry_pos, self._current_path)

    def _heuristic(self, state, pos):
        return manhattan(pos, state.cheese_pos) + max(0.0, state.get_cost(pos) - 1.0)

    def _sa(self, state):
        current = state.jerry_pos
        path = [current]
        temperature = self.initial_temperature
        self._visited_log.append(current)

        while temperature > self.min_temperature:
            if current == state.cheese_pos:
                self._current_path = path
                return path

            neighbors = sorted(local_search_neighbors(state, current))
            if not neighbors:
                break

            for neighbor in neighbors:
                self._visited_log.append(neighbor)

            next_pos = self._rng.choice(neighbors)
            delta = self._heuristic(state, next_pos) - self._heuristic(state, current)
            
            if delta < 0:
                current = next_pos
                path.append(current)
                self._visited_log.append(current)
            else:
                p = math.exp(-delta / temperature)
                if self._rng.random() < p:
                    current = next_pos
                    path.append(current)
                    self._visited_log.append(current)

            temperature *= self.cooling_rate

        self._current_path = path
        return path

    _pos_to_action = staticmethod(pos_to_action)
