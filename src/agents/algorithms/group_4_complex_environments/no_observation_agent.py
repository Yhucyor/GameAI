import heapq

from agents.base_agent import BaseAgent
from agents.search_utils import (
    CARDINAL_ACTIONS,
    manhattan,
    pos_to_action,
    walkable_cells,
    within_jump_limit,
)
from core.action import Action
from core.environment import apply_grid_action


class NoObservationAgent(BaseAgent):
    """Bounded conformant planning over possible Jerry positions."""

    ACTIONS = CARDINAL_ACTIONS

    def __init__(self, max_localization_steps=120):
        self.max_localization_steps = max_localization_steps
        self.plan = []
        self._visited_log = []
        self._current_path = []

    @staticmethod
    def _get_walkable_cells(state):
        return set(walkable_cells(state))

    def _simulate_action(self, belief_state, action, state):
        return frozenset(
            apply_grid_action(position, action, state.walls, state.grid_size)
            for position in belief_state
        )

    @staticmethod
    def _bounding_box_size(belief_state):
        if not belief_state:
            return 0
        rows = [position[0] for position in belief_state]
        columns = [position[1] for position in belief_state]
        return max(rows) - min(rows) + max(columns) - min(columns)

    def _find_conformant_plan(self, state):
        belief = frozenset(self._get_walkable_cells(state))
        localization_plan = []

        for _ in range(self.max_localization_steps):
            self._visited_log.append(min(belief))
            if len(belief) == 1:
                break

            candidates = [(self._simulate_action(belief, action, state), action) for action in self.ACTIONS]
            next_belief, action = min(
                candidates,
                key=lambda item: (len(item[0]), self._bounding_box_size(item[0]), item[1].value),
            )
            if (len(next_belief), self._bounding_box_size(next_belief)) >= (
                len(belief),
                self._bounding_box_size(belief),
            ):
                return []
            belief = next_belief
            localization_plan.append(action)

        if len(belief) != 1:
            return []
        route = self._astar(next(iter(belief)), state.cheese_pos, state)
        if not route:
            return []
        return localization_plan + [pos_to_action(a, b) for a, b in zip(route, route[1:])]

    def _astar(self, start, goal, state):
        frontier = [(self._distance(start, goal), 0, start, [start])]
        best_cost = {start: 0}
        while frontier:
            _, cost, current, path = heapq.heappop(frontier)
            if current == goal:
                return path
            if cost > best_cost.get(current, float("inf")):
                continue

            for action in self.ACTIONS:
                neighbor = apply_grid_action(current, action, state.walls, state.grid_size)
                if neighbor == current or not within_jump_limit(state, current, neighbor):
                    continue
                new_cost = cost + 1
                if new_cost >= best_cost.get(neighbor, float("inf")):
                    continue
                best_cost[neighbor] = new_cost
                heapq.heappush(
                    frontier,
                    (new_cost + self._distance(neighbor, goal), new_cost, neighbor, path + [neighbor]),
                )
        return []

    def _search(self, state):
        self._visited_log = []
        current = state.jerry_pos
        path = [current]
        for action in self._find_conformant_plan(state):
            current = apply_grid_action(current, action, state.walls, state.grid_size)
            path.append(current)
        self._current_path = path
        return path

    def get_action(self, state):
        self._visited_log = []
        if not self.plan:
            self.plan = self._find_conformant_plan(state)
        if not self.plan:
            self._current_path = [state.jerry_pos]
            return Action.STAY
        return self.plan.pop(0)

    @staticmethod
    def _distance(pos, goal):
        return manhattan(pos, goal)

    _pos_to_action = staticmethod(pos_to_action)
