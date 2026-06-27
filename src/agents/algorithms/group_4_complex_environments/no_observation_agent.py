import heapq

from agents.base_agent import BaseAgent
from agents.search_utils import CARDINAL_ACTIONS, manhattan, pos_to_action, within_jump_limit
from core.action import Action
from core.environment import ACTION_DELTAS


class NoObservationAgent(BaseAgent):
    """Conformant planner that localizes blind Jerry from a belief-state set."""

    GRID_ACTIONS = CARDINAL_ACTIONS
    PLATFORMER_ACTIONS = (
        Action.LEFT,
        Action.RIGHT,
        Action.JUMP,
        Action.JUMP_LEFT,
        Action.JUMP_RIGHT,
        Action.DOWN,
    )

    def __init__(self, max_localization_steps=80, max_belief_nodes=20000):
        self.max_localization_steps = max_localization_steps
        self.max_belief_nodes = max_belief_nodes
        self.plan = []
        self._visited_log = []
        self._current_path = []
        self._last_localization_plan = []
        self._last_localized_position = None
        self._last_belief_size = None

    @staticmethod
    def _is_platformer_state(state):
        return True

    @staticmethod
    def _can_stand(state, pos):
        row, col = pos
        return state.is_walkable(pos) and (row + 1 >= state.grid_size or (row + 1, col) in state.walls)

    def _get_possible_positions(self, state):
        cells = {
            (row, column)
            for row in range(state.grid_size)
            for column in range(state.grid_size)
            if state.is_walkable((row, column))
        }
        if self._is_platformer_state(state):
            standing_cells = {cell for cell in cells if self._can_stand(state, cell)}
            return standing_cells or cells
        return cells

    @staticmethod
    def _bounding_box_size(belief_state):
        if not belief_state:
            return 0
        rows = [position[0] for position in belief_state]
        columns = [position[1] for position in belief_state]
        return max(rows) - min(rows) + max(columns) - min(columns)

    @staticmethod
    def _distance(pos, goal):
        return manhattan(pos, goal)

    def _actions_for_state(self, state):
        return self.PLATFORMER_ACTIONS if self._is_platformer_state(state) else self.GRID_ACTIONS

    def _apply_grid_action_to_position(self, position, action, state):
        delta_row, delta_col = ACTION_DELTAS.get(action, (0, 0))
        candidate = position[0] + delta_row, position[1] + delta_col
        return candidate if state.is_walkable(candidate) else position

    def _fall_to_standing_position(self, position, state):
        row, col = position
        while row + 1 < state.grid_size and state.is_walkable((row + 1, col)):
            row += 1
        return row, col

    def _apply_platformer_action_to_position(self, position, action, state):
        row, col = position
        horizontal_delta = 0
        should_jump = False

        if action == Action.LEFT:
            horizontal_delta = -1
        elif action == Action.RIGHT:
            horizontal_delta = 1
        elif action == Action.JUMP:
            should_jump = True
        elif action == Action.JUMP_LEFT:
            should_jump = True
            horizontal_delta = -1
        elif action == Action.JUMP_RIGHT:
            should_jump = True
            horizontal_delta = 1

        if should_jump and self._can_stand(state, (row, col)):
            for _ in range(3):
                candidate = (row - 1, col)
                if not state.is_walkable(candidate):
                    break
                row -= 1

        if horizontal_delta:
            candidate = (row, col + horizontal_delta)
            if state.is_walkable(candidate):
                col += horizontal_delta

        return self._fall_to_standing_position((row, col), state)

    def _apply_action_to_position(self, position, action, state):
        if self._is_platformer_state(state):
            return self._apply_platformer_action_to_position(position, action, state)
        return self._apply_grid_action_to_position(position, action, state)

    def _simulate_action(self, belief_state, action, state):
        return frozenset(
            self._apply_action_to_position(position, action, state)
            for position in belief_state
        )

    def _belief_priority(self, belief, depth):
        return (len(belief), self._bounding_box_size(belief), depth)

    def _localize_belief(self, initial_belief, state):
        frontier = []
        counter = 0
        heapq.heappush(
            frontier,
            (*self._belief_priority(initial_belief, 0), counter, initial_belief, []),
        )
        best_depth = {initial_belief: 0}
        expanded = 0
        best_belief = initial_belief

        while frontier and expanded < self.max_belief_nodes:
            _, _, depth, _, belief, plan = heapq.heappop(frontier)
            if depth != len(plan) or depth > best_depth.get(belief, float("inf")):
                continue

            expanded += 1
            if len(belief) < len(best_belief):
                best_belief = belief
            if belief:
                self._visited_log.append(min(belief))
            if len(belief) == 1:
                self._last_belief_size = 1
                return plan, belief
            if depth >= self.max_localization_steps:
                continue

            for action in self._actions_for_state(state):
                next_belief = self._simulate_action(belief, action, state)
                if next_belief == belief:
                    continue
                next_depth = depth + 1
                if next_depth >= best_depth.get(next_belief, float("inf")):
                    continue
                best_depth[next_belief] = next_depth
                counter += 1
                heapq.heappush(
                    frontier,
                    (*self._belief_priority(next_belief, next_depth), counter, next_belief, plan + [action]),
                )

        self._last_belief_size = len(best_belief)
        return None, None

    def _find_conformant_plan(self, state):
        initial_belief = frozenset(self._get_possible_positions(state))
        localization_plan, localized_belief = self._localize_belief(initial_belief, state)
        if localized_belief is None or len(localized_belief) != 1:
            self._last_localization_plan = []
            self._last_localized_position = None
            return []

        localized_position = next(iter(localized_belief))
        self._last_localization_plan = list(localization_plan)
        self._last_localized_position = localized_position

        route = self._astar(localized_position, state.cheese_pos, state)
        if not route:
            return localization_plan
        route_actions = [pos_to_action(a, b) for a, b in zip(route, route[1:])]
        return localization_plan + route_actions

    def _astar(self, start, goal, state):
        frontier = [(self._distance(start, goal), 0, 0, start, [start])]
        best_cost = {start: 0}
        counter = 0

        while frontier:
            _, cost, _, current, path = heapq.heappop(frontier)
            if current == goal:
                return path
            if cost > best_cost.get(current, float("inf")):
                continue

            for neighbor in state.get_neighbors(current):
                if not within_jump_limit(state, current, neighbor):
                    continue
                new_cost = cost + 1
                if new_cost >= best_cost.get(neighbor, float("inf")):
                    continue
                best_cost[neighbor] = new_cost
                counter += 1
                heapq.heappush(
                    frontier,
                    (new_cost + self._distance(neighbor, goal), new_cost, counter, neighbor, path + [neighbor]),
                )
        return []

    def _search(self, state):
        self._visited_log = []
        current = state.jerry_pos
        path = [current]
        for action in self._find_conformant_plan(state):
            current = self._apply_action_to_position(current, action, state)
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

    _pos_to_action = staticmethod(pos_to_action)
