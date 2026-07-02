from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class HillClimbingAgent(BaseAgent):
    def __init__(self, max_steps=None, seed=0):
        self.max_steps = max_steps
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        pass

    def get_action(self, state):
        self._visited_log = []
        self._current_path = self._shc(state)
        return first_step_action(state.jerry_pos, self._current_path)

    def _step_limit(self, state):
        #Giới hạn bước đi của thuật toán leo núi 
        return self.max_steps if self.max_steps is not None else state.grid_size * state.grid_size

    def _value(self, state, pos):
        #Lựa chọn đừng đi tốt hơn để dẫn đến đích 
        return -manhattan(pos, state.cheese_pos) - max(0.0, state.get_cost(pos) - 1.0)

    def _shc(self, state):
        current = state.jerry_pos
        path = [current]
        self._visited_log.append(current)

        for _ in range(self._step_limit(state)):
            if current == state.cheese_pos:
                break

            current_value = self._value(state, current)
            improved = False

            for neighbor in sorted(local_search_neighbors(state, current)):
                self._visited_log.append(neighbor)
                if self._value(state, neighbor) > current_value:
                    current = neighbor
                    path.append(current)
                    self._visited_log.append(current)
                    improved = True
                    break

            if not improved:
                break

        self._current_path = path
        return path

    _pos_to_action = staticmethod(pos_to_action)
