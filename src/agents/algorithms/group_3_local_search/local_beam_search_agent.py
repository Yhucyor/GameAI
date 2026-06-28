import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, manhattan, neighbors_without_cat, pos_to_action


class LocalBeamSearchAgent(BaseAgent):
    def __init__(self, k=5, max_steps=2000, seed=0):
        self.k = k
        self.max_steps = max_steps
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        self._rng.seed(seed)

    def get_action(self, state):
        self._visited_log = []
        self._current_path = self._local_beam_search(state)
        return first_step_action(state.jerry_pos, self._current_path)

    def _manhattan_distance(self, pos1, pos2):
        return manhattan(pos1, pos2)

    def _local_beam_search(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        current_states = [(start, [start])]
        seen = {start}

        for _ in range(self.max_steps):
            next_states = []
            
            for current, path in current_states:
                self._visited_log.append(current)
                if current == goal:
                    return path
                
                for neighbor in neighbors_without_cat(state, current):
                    if neighbor not in seen:
                        seen.add(neighbor)
                        next_states.append((neighbor, path + [neighbor]))
            
            if not next_states:
                break
                
            # Keep top k best states based on heuristic
            next_states.sort(key=lambda item: (self._manhattan_distance(item[0], goal), item[0]))
            current_states = next_states[:self.k]

        # If goal not reached, return best path found
        if current_states:
            current_states.sort(key=lambda item: (self._manhattan_distance(item[0], goal), item[0]))
            return current_states[0][1]

        return [start]

    _pos_to_action = staticmethod(pos_to_action)
