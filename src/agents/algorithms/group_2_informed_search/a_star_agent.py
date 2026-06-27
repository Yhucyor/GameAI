import heapq

from agents.base_agent import BaseAgent
from agents.search_utils import (
    first_step_action,
    manhattan,
    minimum_step_cost,
    neighbors_without_cat,
    pos_to_action,
)


class AStarAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        return first_step_action(state.jerry_pos, self._astar(state))

    def _heuristic(self, pos, goal, min_step_cost=1.0):
        return manhattan(pos, goal) * min_step_cost

    def _minimum_step_cost(self, state):
        return minimum_step_cost(state)

    def _astar(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        min_step_cost = self._minimum_step_cost(state)
        frontier = [(self._heuristic(start, goal, min_step_cost), 0, 0.0, start, [start])]
        best_cost = {start: 0.0}
        expanded = set()
        counter = 0

        while frontier:
            _, _, cost, current, path = heapq.heappop(frontier)
            if cost > best_cost.get(current, float("inf")) or current in expanded:
                continue

            expanded.add(current)
            self._visited_log.append(current)
            if current == goal:
                return path

            for neighbor in neighbors_without_cat(state, current):
                new_cost = cost + state.get_cost(neighbor)
                if new_cost >= best_cost.get(neighbor, float("inf")):
                    continue
                best_cost[neighbor] = new_cost
                counter += 1
                priority = new_cost + self._heuristic(neighbor, goal, min_step_cost)
                heapq.heappush(frontier, (priority, counter, new_cost, neighbor, path + [neighbor]))
        return []

    _pos_to_action = staticmethod(pos_to_action)
