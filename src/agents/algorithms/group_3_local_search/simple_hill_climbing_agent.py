from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, manhattan, neighbors_without_cat, pos_to_action


class HillClimbingAgent(BaseAgent):
    def __init__(self, max_steps=1):
        self.max_steps = max_steps
        self._visited_log = []
        self._current_path = []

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

            best_neighbor = None
            best_cost = current_cost
            for neighbor in neighbors_without_cat(state, current):
                if neighbor in path:
                    continue
                self._visited_log.append(neighbor)
                neighbor_cost = self._manhattan_distance(neighbor, goal)
                if neighbor_cost < best_cost:
                    best_neighbor = neighbor
                    best_cost = neighbor_cost

            if best_neighbor is None:
                candidates = [n for n in neighbors_without_cat(state, current) if n not in path]
                if not candidates:
                    break
                best_neighbor = min(candidates, key=lambda pos: (self._manhattan_distance(pos, goal), pos))
                best_cost = self._manhattan_distance(best_neighbor, goal)

            current = best_neighbor
            current_cost = best_cost
            path.append(current)
            self._visited_log.append(current)

        return path

    _pos_to_action = staticmethod(pos_to_action)
