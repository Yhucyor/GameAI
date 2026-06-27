import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class LocalBeamSearchAgent(BaseAgent):
    def __init__(self, k=5, max_steps=6, seed=0):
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

    def _score(self, pos, goal):
        return self._manhattan_distance(pos, goal)

    def _best_states(self, states, goal):
        decorated = [
            (self._score(pos, goal), self._rng.random(), pos, path)
            for pos, path in states
        ]
        decorated.sort()
        return [(pos, path) for _, _, pos, path in decorated[: self.k]]

    def _local_beam_search(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        current_states = [(start, [start])]
        self._visited_log.append(start)

        if start == goal:
            return [start]

        for _ in range(self.max_steps):
            successors = {}
            for current, path in current_states:
                for neighbor in local_search_neighbors(state, current):
                    candidate = path + [neighbor]
                    previous = successors.get(neighbor)
                    if previous is None or len(candidate) < len(previous):
                        successors[neighbor] = candidate

            if not successors:
                break

            expanded = [(neighbor, path) for neighbor, path in successors.items()]
            for neighbor, _ in expanded:
                self._visited_log.append(neighbor)
                if neighbor == goal:
                    return successors[neighbor]

            current_states = self._best_states(expanded, goal)

        if not current_states:
            return [start]
        _, chosen_path = self._rng.choice(current_states)
        return chosen_path

    _pos_to_action = staticmethod(pos_to_action)
