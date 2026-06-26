from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, pos_to_action


class DFSAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        return first_step_action(state.jerry_pos, self._dfs(state))

    def _dfs(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        if start == goal:
            return [start]

        frontier = [[start]]
        visited = {start}

        while frontier:
            path = frontier.pop()
            current = path[-1]
            self._visited_log.append(current)
            if current == goal:
                return path

            for neighbor in state.get_neighbors(current):
                if neighbor == goal:
                    self._visited_log.append(neighbor)
                    return path + [neighbor]
                if neighbor not in visited:
                    visited.add(neighbor)
                    frontier.append(path + [neighbor])
        return []

    _pos_to_action = staticmethod(pos_to_action)
