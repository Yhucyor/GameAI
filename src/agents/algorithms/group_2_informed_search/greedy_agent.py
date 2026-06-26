import heapq

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, manhattan, pos_to_action


class GreedyAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        return first_step_action(state.jerry_pos, self._greedy(state))

    def _heuristic(self, pos, goal):
        return manhattan(pos, goal)

    def _greedy(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        frontier = [(self._heuristic(start, goal), 0, [start])]
        visited = {start}
        counter = 0

        while frontier:
            _, _, path = heapq.heappop(frontier)
            current = path[-1]
            self._visited_log.append(current)
            if current == goal:
                return path

            for neighbor in state.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    counter += 1
                    heapq.heappush(
                        frontier,
                        (self._heuristic(neighbor, goal), counter, path + [neighbor]),
                    )
        return []

    _pos_to_action = staticmethod(pos_to_action)
