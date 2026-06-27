from agents.base_agent import BaseAgent
from agents.search_utils import manhattan, pos_to_action, within_jump_limit
from core.action import Action
from core.environment import nondeterministic_outcomes


class AndOrSearchGraphAgent(BaseAgent):
    """Bounded AND-OR graph search for move-or-stay nondeterministic wind."""

    def __init__(self, max_nodes=2000):
        self.max_nodes = max_nodes
        self.plan = None
        self.current_plan_node = None
        self._current_path = []
        self._visited_log = []
        self._grid_size = 0
        self._walls = frozenset()

    def _get_transition_results(self, pos, action, state):
        return list(nondeterministic_outcomes(pos, action, state.walls, state.grid_size))

    def _actions_from(self, pos, state):
        actions = []
        for neighbor in state.get_neighbors(pos):
            if within_jump_limit(state, pos, neighbor):
                actions.append(pos_to_action(pos, neighbor))
        return sorted(set(actions), key=lambda action: action.value)

    def _outcome_score(self, pos, state):
        return manhattan(pos, state.cheese_pos)

    def _and_or_graph_search(self, state):
        self._visited_log = []
        self._grid_size = state.grid_size
        self._walls = state.walls
        plan = self._or_search(state.jerry_pos, state, frozenset())
        self._current_path = [] if plan is None else self._extract_primary_path(plan, state.jerry_pos)
        return plan

    def _or_search(self, pos, state, path):
        if len(self._visited_log) >= self.max_nodes:
            return None
        self._visited_log.append(pos)

        if pos == state.cheese_pos:
            return []
        if pos in path:
            return None

        next_path = path | {pos}
        actions = sorted(
            self._actions_from(pos, state),
            key=lambda action: min(
                self._outcome_score(outcome, state)
                for outcome in self._get_transition_results(pos, action, state)
            ),
        )
        for action in actions:
            plan = self._and_search(self._get_transition_results(pos, action, state), state, next_path, pos)
            if plan is not None:
                return [action, plan]
        return None

    def _and_search(self, outcomes, state, path, source_pos):
        plan = {}
        for outcome in outcomes:
            if outcome == source_pos:
                plan[outcome] = "LOOP"
                continue
            subplan = self._or_search(outcome, state, path)
            if subplan is None:
                return None
            plan[outcome] = subplan
        return plan

    def _extract_primary_path(self, plan, start):
        path = [start]
        current = start
        node = plan
        visited = {start}

        while isinstance(node, list) and len(node) == 2:
            action, branches = node
            outcomes = self._get_transition_results_from_grid(current, action)
            moved = next((outcome for outcome in outcomes if outcome != current), None)
            if moved is None or moved in visited or moved not in branches:
                break
            path.append(moved)
            visited.add(moved)
            current = moved
            node = branches[moved]
        return path

    def _get_transition_results_from_grid(self, pos, action):
        return list(nondeterministic_outcomes(pos, action, self._walls, self._grid_size))

    def _search(self, state):
        plan = self._and_or_graph_search(state)
        return [] if plan is None else self._current_path

    def get_action(self, state):
        self._grid_size = state.grid_size
        self._walls = state.walls

        if self.current_plan_node and hasattr(self, "_last_pos"):
            _, branches = self.current_plan_node
            outcome = branches.get(state.jerry_pos)
            if outcome == "LOOP":
                pass
            else:
                self.current_plan_node = outcome

        if not self.current_plan_node:
            self.plan = self._and_or_graph_search(state)
            self.current_plan_node = self.plan
        if not self.current_plan_node:
            self._current_path = []
            return Action.STAY

        action, _ = self.current_plan_node
        self._last_pos = state.jerry_pos
        self._current_path = self._extract_primary_path(self.current_plan_node, state.jerry_pos)
        return action

    _pos_to_action = staticmethod(pos_to_action)
