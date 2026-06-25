from collections import deque

from agents.base_agent import BaseAgent
from core.action import Action
from core.environment import nondeterministic_outcomes


class AndOrSearchGraphAgent(BaseAgent):
    """Bounded strong-cyclic AND-OR planner for move-or-stay wind outcomes."""

    def __init__(self, max_nodes=2000):
        self.max_nodes = max_nodes
        self.plan = None
        self.current_plan_node = None
        self._current_path = []
        self._visited_log = []
        self._grid_size = 0
        self._walls = frozenset()

    def _get_transition_results(self, pos, action, state):
        return list(nondeterministic_outcomes(
            pos, action, state.walls, state.grid_size
        ))

    def _shortest_path(self, state):
        start, goal = state.jerry_pos, state.cheese_pos
        frontier = deque([[start]])
        reached = {start}
        while frontier and len(self._visited_log) < self.max_nodes:
            path = frontier.popleft()
            current = path[-1]
            self._visited_log.append(current)
            if current == goal:
                return path
            for neighbor in state.get_neighbors(current):
                # Restrict UP movement due to gravity jump limit (max 3 cells high)
                if neighbor[0] < current[0]:
                    gr = current[0]
                    while gr < state.grid_size and (gr, current[1]) not in state.walls:
                        gr += 1
                    if gr - neighbor[0] > 3:
                        continue
                
                if neighbor not in reached:
                    reached.add(neighbor)
                    frontier.append(path + [neighbor])
        return []

    def _and_or_graph_search(self, state):
        self._visited_log = []
        path = self._shortest_path(state)
        self._current_path = path
        if not path:
            return None

        plan = []
        for current, following in reversed(list(zip(path, path[1:]))):
            action = self._pos_to_action(current, following)
            outcomes = self._get_transition_results(current, action, state)
            branches = {outcome: ('LOOP' if outcome == current else plan)
                        for outcome in outcomes}
            plan = [action, branches]
        return plan

    def _extract_primary_path(self, plan, start):
        path = [start]
        current = start
        node = plan
        visited = {start}
        while isinstance(node, list) and len(node) == 2:
            action, branches = node
            outcomes = nondeterministic_outcomes(
                current, action, self._walls, self._grid_size
            )
            moved = next((outcome for outcome in outcomes if outcome != current), None)
            if moved is None or moved in visited or moved not in branches:
                break
            path.append(moved)
            visited.add(moved)
            current = moved
            node = branches[moved]
        return path

    def _search(self, state):
        self._grid_size = state.grid_size
        self._walls = state.walls
        plan = self._and_or_graph_search(state)
        if plan is None:
            return []
        return self._extract_primary_path(plan, state.jerry_pos)

    def get_action(self, state):
        self._grid_size = state.grid_size
        self._walls = state.walls
        if self.current_plan_node and hasattr(self, '_last_pos'):
            _, branches = self.current_plan_node
            outcome = branches.get(state.jerry_pos)
            if outcome != 'LOOP':
                self.current_plan_node = outcome
        if not self.current_plan_node:
            self.plan = self._and_or_graph_search(state)
            self.current_plan_node = self.plan
        if not self.current_plan_node:
            self._current_path = []
            return Action.STAY
        action, _ = self.current_plan_node
        self._last_pos = state.jerry_pos
        self._current_path = self._extract_primary_path(
            self.current_plan_node, state.jerry_pos
        )
        return action

    @staticmethod
    def _pos_to_action(pos, next_pos):
        delta = next_pos[0] - pos[0], next_pos[1] - pos[1]
        return {
            (-1, 0): Action.UP,
            (1, 0): Action.DOWN,
            (0, -1): Action.LEFT,
            (0, 1): Action.RIGHT,
        }.get(delta, Action.STAY)

    def get_visited_log(self):
        return self._visited_log
