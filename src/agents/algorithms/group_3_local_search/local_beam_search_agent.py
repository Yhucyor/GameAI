import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class LocalBeamSearchAgent(BaseAgent):
    def __init__(self, k=5, max_steps=None, seed=0):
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

    def _step_limit(self, state):
        return self.max_steps if self.max_steps is not None else state.grid_size * state.grid_size

    def _heuristic(self, state, pos):
        return manhattan(pos, state.cheese_pos) + max(0.0, state.get_cost(pos) - 1.0)

    def _best_states(self, state, states):
        decorated = [
            (self._heuristic(state, pos), self._rng.random(), pos, path)
            for pos, path in states
        ]
        decorated.sort()
        return [(pos, path) for _, _, pos, path in decorated[: self.k]]

    def _random_path_from_start(self, state, start):
        current = start
        path = [start]
        max_depth = max(1, min(state.grid_size, self._step_limit(state)))

        for _ in range(self._rng.randint(1, max_depth)):
            neighbors = sorted(local_search_neighbors(state, current))
            if not neighbors:
                break
            current = self._rng.choice(neighbors)
            path.append(current)
            if current == state.cheese_pos:
                break

        return current, path

    def _initial_states(self, state, start):
        states = []
        seen = set()
        attempts = 0

        while len(states) < self.k and attempts < self.k * 20:
            attempts += 1
            pos, path = self._random_path_from_start(state, start)
            if pos != start and pos not in seen:
                states.append((pos, path))
                seen.add(pos)

        if states:
            return states

        neighbors = sorted(local_search_neighbors(state, start))
        self._rng.shuffle(neighbors)
        return [(neighbor, [start, neighbor]) for neighbor in neighbors[: self.k]]

    def _local_beam_search(self, state):
        start = state.jerry_pos
        self._visited_log.append(start)

        if start == state.cheese_pos:
            return [start]

        current_states = self._initial_states(state, start)
        if not current_states:
            return [start]

        for pos, path in current_states:
            self._visited_log.append(pos)
            if pos == state.cheese_pos:
                self._current_path = path
                return path

        for _ in range(self._step_limit(state)):
            neighbor_states = []
            for current, path in current_states:
                for neighbor in sorted(local_search_neighbors(state, current)):
                    candidate_path = path + [neighbor]
                    neighbor_states.append((neighbor, candidate_path))
                    self._visited_log.append(neighbor)

            if not neighbor_states:
                _, best_path = self._best_states(state, current_states)[0]
                self._current_path = best_path
                return best_path

            for neighbor, path in neighbor_states:
                if neighbor == state.cheese_pos:
                    self._current_path = path
                    return path

            current_states = self._best_states(state, neighbor_states)

        _, best_path = self._best_states(state, current_states)[0]
        self._current_path = best_path
        return best_path

    _pos_to_action = staticmethod(pos_to_action)
