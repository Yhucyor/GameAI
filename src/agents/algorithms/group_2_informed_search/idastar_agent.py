from agents.base_agent import BaseAgent
from agents.search_utils import (
    first_step_action,
    manhattan,
    minimum_step_cost,
    neighbors_without_cat,
    pos_to_action,
)


class IDAStarAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        return first_step_action(state.jerry_pos, self._ida_star(state))

    def _heuristic(self, pos, goal, min_step_cost=1.0):
        return manhattan(pos, goal) * min_step_cost

    def _minimum_step_cost(self, state):
        return minimum_step_cost(state)

    def _ida_star(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        min_step_cost = self._minimum_step_cost(state)
        threshold = self._heuristic(start, goal, min_step_cost)

        while True:
            result_path, next_threshold = self._dls(state, threshold, min_step_cost)
            if result_path is not None:
                return result_path
            if next_threshold == float("inf"):
                return []
            threshold = next_threshold

    def _dls(self, state, threshold, min_step_cost=None):
        start, goal = state.jerry_pos, state.cheese_pos
        min_step_cost = min_step_cost or self._minimum_step_cost(state)
        frontier = [([start], 0.0)]
        min_exceeded = float("inf")

        while frontier:
            path, cost = frontier.pop()
            current = path[-1]
            self._visited_log.append(current)
            if current == goal:
                return path, threshold

            for neighbor in neighbors_without_cat(state, current):
                if neighbor in path:
                    continue
                new_cost = cost + state.get_cost(neighbor)
                estimate = new_cost + self._heuristic(neighbor, goal, min_step_cost)
                if estimate > threshold:
                    min_exceeded = min(min_exceeded, estimate)
                else:
                    frontier.append((path + [neighbor], new_cost))
        return None, min_exceeded

    _pos_to_action = staticmethod(pos_to_action)
