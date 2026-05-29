from collections import deque
from agents.base_agent import BaseAgent
from core.action import Action

class BFSAgent(BaseAgent):
    def __init__(self):
        self._visited_log = []

    def get_action(self, state):
        self._visited_log = []
        path = self._bfs(state)
        if not path or len(path) < 2:
            return Action.STAY
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _bfs(self, state):
        start = state.jerry_pos
        goal  = state.cheese_pos
        frontier = deque([[start]])
        visited = {start}

        while frontier:
            path = frontier.popleft()
            current = path[-1]
            self._visited_log.append(current)  # ghi lại cho visualizer

            if current == goal:
                return path
            for neighbor in state.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    frontier.append(path + [neighbor])
        return []

    def _pos_to_action(self, pos, next_pos):
        dr = next_pos[0] - pos[0]
        dc = next_pos[1] - pos[1]
        mapping = {(-1,0): Action.UP, (1,0): Action.DOWN,
                   (0,-1): Action.LEFT, (0,1): Action.RIGHT}
        return mapping.get((dr, dc), Action.STAY)

    def get_visited_log(self):
        return self._visited_log