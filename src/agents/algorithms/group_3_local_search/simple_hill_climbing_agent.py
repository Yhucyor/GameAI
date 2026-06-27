import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class HillClimbingAgent(BaseAgent):
    def __init__(self, max_steps=1, seed=0):
        self.max_steps = max_steps
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        self._rng.seed(seed)

    def get_action(self, state):
        self._visited_log = []
        self._current_path = self._shc(state)
        return first_step_action(state.jerry_pos, self._current_path)

    def _manhattan_distance(self, pos1, pos2):
        return manhattan(pos1, pos2)

    def _shc(self, state):
        current = state.jerry_pos
        goal = state.cheese_pos
        path = [current]
        current_cost = self._manhattan_distance(current, goal)
        self._visited_log.append(current)

        for _ in range(self.max_steps):
            if current == goal:
                break

            neighbors = sorted(local_search_neighbors(state, current))
            if not neighbors:
                break

            for neighbor in neighbors:
                self._visited_log.append(neighbor)

            improving_neighbors = [
                neighbor
                for neighbor in neighbors
                if self._manhattan_distance(neighbor, goal) < current_cost
            ]
            candidates = improving_neighbors or neighbors
            current = self._rng.choice(candidates)
            current_cost = self._manhattan_distance(current, goal)
            path.append(current)
            self._visited_log.append(current)

        return path

    _pos_to_action = staticmethod(pos_to_action)
