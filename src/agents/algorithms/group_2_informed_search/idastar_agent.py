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
        #Đường đi ngắn nhất tính bằng heuristic
        threshold = self._heuristic(start, goal, min_step_cost)
        path = [start]

        while True:
            found, next_threshold = self._search(state, path, 0.0, threshold, min_step_cost, goal)
            if found:
                return list(path)
            if next_threshold == float("inf"):
                return []
            threshold = next_threshold

    def _search(self, state, path, cost, threshold, min_step_cost, goal):
        current = path[-1]
        estimate = cost + self._heuristic(current, goal, min_step_cost)
        if estimate > threshold:
            return False, estimate

        self._visited_log.append(current)
        if current == goal:
            return True, estimate

        min_exceeded = float("inf")
        for neighbor in neighbors_without_cat(state, current):
            if neighbor in path:
                continue
            path.append(neighbor)
            found, next_threshold = self._search(
                state,
                path,
                # Tính chi phí g(n) thực tế
                cost + state.get_cost(neighbor),
                threshold,
                min_step_cost,
                goal,
            )
            if found:
                return True, next_threshold
            min_exceeded = min(min_exceeded, next_threshold)
            path.pop()
        return False, min_exceeded

    _pos_to_action = staticmethod(pos_to_action)
