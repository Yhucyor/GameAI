import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, manhattan, neighbors_without_cat, pos_to_action


class LocalBeamSearchAgent(BaseAgent):
    def __init__(self, k=5, max_steps=1, seed=0):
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
        seen_starts = {start}

        attempts = 0
        while len(current_states) < self.k and attempts < self.k * 50:
            attempts += 1
            current = start
            path = [start]
            for _ in range(self._rng.randint(1, 6)):
                choices = [n for n in sorted(neighbors_without_cat(state, current)) if n not in path]
                if not choices:
                    break
                current = self._rng.choice(choices)
                path.append(current)
            if current not in seen_starts:
                seen_starts.add(current)
                current_states.append((current, path))

        if len(current_states) < self.k:
            for neighbor in neighbors_without_cat(state, start):
                if neighbor not in seen_starts:
                    seen_starts.add(neighbor)
                    current_states.append((neighbor, [start, neighbor]))
                    if len(current_states) == self.k:
                        break

        for current, path in current_states:
            self._visited_log.append(current)
            if current == goal:
                return path

        for _ in range(self.max_steps):
            neighbor_states = {}
            for current, path in current_states:
                for neighbor in neighbors_without_cat(state, current):
                    if neighbor in path:
                        continue
                    candidate = path + [neighbor]
                    previous = neighbor_states.get(neighbor)
                    if previous is None or len(candidate) < len(previous):
                        neighbor_states[neighbor] = candidate

            if not neighbor_states:
                break

            expanded = list(neighbor_states.items())
            for neighbor, _ in expanded:
                self._visited_log.append(neighbor)
            for neighbor, path in expanded:
                if neighbor == goal:
                    return path

            expanded.sort(key=lambda item: (self._manhattan_distance(item[0], goal), item[0]))
            current_states = expanded[: self.k]

        current_states.sort(key=lambda item: (self._manhattan_distance(item[0], goal), item[0]))
        return current_states[0][1]

    _pos_to_action = staticmethod(pos_to_action)
