from typing import Dict, List, Optional, Tuple

from agents.algorithms.group_5_csp.base import Assignment, CSPAgentBase, Position
from agents.search_utils import manhattan


class BacktrackingCSPAgent(CSPAgentBase):
    def _get_domain(self, var: int, assignment: Assignment) -> List[Position]:
        if var == 0:
            return [assignment.get(0, self._start_pos)]
        previous = assignment.get(var - 1)
        if previous is None:
            return []
        return [
            value
            for value in [*self._get_neighbors(previous), previous]
            if self._is_consistent(var, value, assignment)
        ]

    def _order_domain_values(
        self, var: int, assignment: Assignment, domain: List[Position]
    ) -> List[Position]:
        scored = []
        for value in domain:
            next_assignment = dict(assignment)
            next_assignment[var] = value
            score = len(self._get_domain(var + 1, next_assignment))
            score += 100 - manhattan(value, self._cheese_pos)
            scored.append((value, score))
        return [value for value, _ in sorted(scored, key=lambda item: item[1], reverse=True)]

    def _backtrack(self, assignment: Assignment, max_time: int, depth: int = 0) -> Optional[Assignment]:
        self._record_assignment(assignment)
        if len(assignment) == max_time + 1:
            return assignment if assignment[max_time] == self._cheese_pos else None

        var = self._next_var(assignment, max_time)
        if var is None:
            return None

        domain = self._get_domain(var, assignment)
        for value in self._order_domain_values(var, assignment, domain):
            if self._is_consistent(var, value, assignment):
                assignment[var] = value
                result = self._backtrack(assignment, max_time, depth + 1)
                if result is not None:
                    return result
                del assignment[var]
        return None

    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        self._prepare(state)
        for max_time in self._attempt_limits():
            self._current_max_time = max_time
            solution = self._backtrack({0: self._start_pos}, max_time)
            if solution:
                self._current_path = self._path_from_solution(solution)
                return self._current_path
        self._current_path = []
        return None
