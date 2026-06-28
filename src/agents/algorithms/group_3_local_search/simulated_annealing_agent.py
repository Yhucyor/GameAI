import math
import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class SimulatedAnnealingAgent(BaseAgent):
    def __init__(self, seed=0, max_iterations=1, initial_temperature=1000.0, cooling_rate=0.95, min_temperature=400.0):
        #Số bước tố đa Jerry suy nghĩ 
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
        current_value = -self._manhattan_distance(current, goal)
        temperature = self.initial_temperature
        self._visited_log.append(current)

        iterations = 0
        while temperature > self.min_temperature and iterations < self.max_iterations:
            iterations += 1
            if current == goal:
                break

            neighbors = sorted(local_search_neighbors(state, current))
            if not neighbors:
                break
            for neighbor in neighbors:
                self._visited_log.append(neighbor)

            next_pos = self._rng.choice(neighbors)
            next_cost = self._manhattan_distance(next_pos, goal)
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

        if len(path) == 1 and current != goal:
            neighbors = sorted(neighbors_without_cat(state, current))
            if neighbors:
                next_pos = min(neighbors, key=lambda pos: (self._manhattan_distance(pos, goal), pos))
                path.append(next_pos)
                self._visited_log.append(next_pos)
                break

            temperature *= self.cooling_rate

        return path

    def _manhattan_distance(self, pos1, pos2):
        return manhattan(pos1, pos2)

    _pos_to_action = staticmethod(pos_to_action)
