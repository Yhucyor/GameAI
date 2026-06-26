from collections import deque

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, pos_to_action


class BFSAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        return first_step_action(state.jerry_pos, self._bfs(state))

    def _bfs(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        frontier = deque([[start]])
        visited = {start}

        while frontier:
            path = frontier.popleft()
            current = path[-1]
            self._visited_log.append(current)
            if current == goal:
                return path
            for neighbor in state.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    frontier.append(path + [neighbor])
        return []

    _pos_to_action = staticmethod(pos_to_action)
