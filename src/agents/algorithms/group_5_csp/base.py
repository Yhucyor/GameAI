from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from agents.base_agent import BaseAgent
from agents.search_utils import manhattan, next_unassigned, pos_to_action
from core.action import Action


Position = Tuple[int, int]
Assignment = Dict[int, Position]
Domains = Dict[int, List[Position]]


class CSPAgentBase(BaseAgent):
    """Shared grid/patrol plumbing for the level-5 CSP agents."""

    def __init__(self):
        self.plan = []
        self.current_step = 0
        self._visited_log = []
        self._grid_size = 0
        self._walls = frozenset()
        self._spike_patrol_path = []
        self._current_path = []

    def set_spike_patrol_path(self, patrol_path: List[Position]):
        self._spike_patrol_path = patrol_path

    def _get_spike_position_at_time(self, time: int) -> Position:
        if not self._spike_patrol_path:
            return (-1, -1)
        return self._spike_patrol_path[time % len(self._spike_patrol_path)]

    def _get_neighbors(self, pos: Position) -> List[Position]:
        row, column = pos
        neighbors = []
        for nr, nc in ((row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)):
            if (
                0 <= nr < self._grid_size
                and 0 <= nc < self._grid_size
                and (nr, nc) not in self._walls
                and self._state.get_cost((nr, nc)) < 3.0
            ):
                neighbors.append((nr, nc))
        return neighbors

    def _is_consistent(self, var: int, value: Position, assignment: Assignment) -> bool:
        if value in self._walls or value == self._get_spike_position_at_time(var):
            return False
        if var > 0 and (var - 1) in assignment:
            previous = assignment[var - 1]
            if value != previous and value not in self._get_neighbors(previous):
                return False
        return manhattan(value, self._cheese_pos) <= self._current_max_time - var

    def _record_assignment(self, assignment: Assignment):
        if assignment:
            last_pos = assignment.get(max(assignment), self._start_pos)
            if last_pos not in self._visited_log:
                self._visited_log.append(last_pos)

    def _next_var(self, assignment: Assignment, max_time: int) -> Optional[int]:
        return next_unassigned(assignment, max_time)

    def _all_non_wall_cells(self) -> List[Position]:
        return [
            (row, column)
            for row in range(self._grid_size)
            for column in range(self._grid_size)
            if (row, column) not in self._walls
        ]

    def _init_domains(self, max_time: int) -> Domains:
        cells = self._all_non_wall_cells()
        domains = {0: [self._start_pos]}
        for time in range(1, max_time + 1):
            spike_pos = self._get_spike_position_at_time(time)
            domains[time] = [cell for cell in cells if cell != spike_pos]
        return domains

    def _order_domain_values(self, var: int, domain: List[Position]) -> List[Position]:
        return sorted(
            domain,
            key=lambda value: (len(self._get_neighbors(value)) * 10 + 100 - manhattan(value, self._cheese_pos)),
            reverse=True,
        )

    def _prepare(self, state):
        self._start_pos = state.jerry_pos
        self._cheese_pos = state.cheese_pos
        self._grid_size = state.grid_size
        self._walls = state.walls
        self._state = state
        self._visited_log = []

    def _attempt_limits(self):
        distance = manhattan(self._start_pos, self._cheese_pos)
        return [distance, distance + 5, distance + 10, distance + 15]

    def _path_from_solution(self, solution: Assignment) -> List[Position]:
        return [solution[time] for time in range(len(solution))]

    def get_action(self, state) -> Action:
        if not self.plan or self.current_step >= len(self.plan):
            self.plan = self._solve_csp(state)
            self.current_step = 0
            if not self.plan:
                return Action.STAY

        if self.current_step + 1 >= len(self.plan):
            return Action.STAY
        self.current_step += 1
        return pos_to_action(state.jerry_pos, self.plan[self.current_step])
