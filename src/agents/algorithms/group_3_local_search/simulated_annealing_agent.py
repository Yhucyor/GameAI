import math
import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, manhattan, neighbors_without_cat, pos_to_action


class SimulatedAnnealingAgent(BaseAgent):
    def __init__(self, seed=0, max_iterations=2000, initial_temperature=100.0, cooling_rate=0.99, min_temperature=0.01):
        # Số bước tối đa Jerry suy nghĩ trước khi chốt đường đi
        self.max_iterations = max_iterations
        self.initial_temperature = initial_temperature
        self.cooling_rate = cooling_rate
        self.min_temperature = min_temperature
        #Sinh số ngẫu nhiên 
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        self._rng.seed(seed)

    def get_action(self, state):
        self._visited_log = []
        self._current_path = self._sa(state)
        return first_step_action(state.jerry_pos, self._current_path)

    def _sa(self, state):
        current = state.jerry_pos
        goal = state.cheese_pos
        path = [current]
        current_cost = self._manhattan_distance(state, current, goal)
        temperature = self.initial_temperature
        self._visited_log.append(current)

        iterations = 0
        while temperature > self.min_temperature and iterations < self.max_iterations:
            iterations += 1
            if current == goal:
                break

            neighbors = sorted(neighbors_without_cat(state, current))
            if not neighbors:
                break
            for neighbor in neighbors:
                if neighbor not in self._visited_log:
                    self._visited_log.append(neighbor)

            next_pos = self._rng.choice(neighbors)
            next_cost = self._manhattan_distance(state, next_pos, goal)
            delta = next_cost - current_cost

            if delta < 0:
                current = next_pos
                current_cost = next_cost
                path.append(current)
                self._visited_log.append(current)
            else:
                p = math.exp(-delta / temperature)
                if self._rng.random() < p:
                    current = next_pos
                    current_cost = next_cost
                    path.append(current)
                    self._visited_log.append(current)

            temperature *= self.cooling_rate

        if path:
            cleaned = [path[0]]
            for i in range(1, len(path)):
                curr = path[i]
                if curr == cleaned[-1]:
                    continue
                
                # Tìm node sớm nhất trong cleaned mà liền kề (hoặc trùng) với curr
                earliest_idx = -1
                for j in range(len(cleaned)):
                    if cleaned[j] == curr:
                        earliest_idx = j
                        break
                    dist = abs(cleaned[j][0] - curr[0]) + abs(cleaned[j][1] - curr[1])
                    if dist == 1:
                        earliest_idx = j
                        break
                
                if earliest_idx != -1:
                    if cleaned[earliest_idx] == curr:
                        cleaned = cleaned[:earliest_idx]
                    else:
                        cleaned = cleaned[:earliest_idx + 1]
                
                cleaned.append(curr)
            path = cleaned

        return path

    def _manhattan_distance(self, state, pos1, pos2):
        base_dist = manhattan(pos1, pos2)
        # Cộng thêm điểm phạt lớn nếu đi vào ô có cost cao (lửa, bẫy) để tránh bị lỗi nhảy vào lửa
        if state.get_cost(pos1) >= 3.0:
            return base_dist + 50.0
        return base_dist

    _pos_to_action = staticmethod(pos_to_action)
