from collections import deque
from typing import List, Optional, Tuple

from agents.algorithms.group_5_csp.base import Assignment, CSPAgentBase, Domains, Position
from agents.search_utils import clone_domains


class AC3CSPAgent(CSPAgentBase):
    def _satisfies_constraint(self, xi: int, val_i: Position, xj: int, val_j: Position) -> bool:
        if abs(xi - xj) != 1:
            return True
        if xi < xj:
            return val_j == val_i or val_j in self._get_neighbors(val_i)
        return val_i == val_j or val_i in self._get_neighbors(val_j)

    def _revise(self, domains: Domains, xi: int, xj: int) -> bool:
        unsupported = [
            val_i
            for val_i in domains.get(xi, [])
            if not any(
                self._satisfies_constraint(xi, val_i, xj, val_j)
                for val_j in domains.get(xj, [])
            )
        ]
        for value in unsupported:
            domains[xi].remove(value)
        return bool(unsupported)

    def _ac3(self, domains: Domains, arcs: List[Tuple[int, int]] = None) -> bool:
        if arcs is None:
            queue = deque(
                arc
                for time in range(self._current_max_time)
                if time in domains and time + 1 in domains
                for arc in ((time, time + 1), (time + 1, time))
            )
        else:
            queue = deque(arcs)

        while queue:
            xi, xj = queue.popleft()
            if not self._revise(domains, xi, xj):
                continue
            if not domains.get(xi, []):
                return False
            for xk in (xi - 1, xi + 1):
                if xk != xj and 0 <= xk <= self._current_max_time and xk in domains:
                    queue.append((xk, xi))
        return True

    def _backtrack_mac(
        self, assignment: Assignment, domains: Domains, max_time: int
    ) -> Optional[Assignment]:
        self._record_assignment(assignment)
        if len(assignment) == max_time + 1:
            return assignment if assignment[max_time] == self._cheese_pos else None

        var = self._next_var(assignment, max_time)
        if var is None:
            return None

        for value in self._order_domain_values(var, domains.get(var, [])):
            if not self._is_consistent(var, value, assignment):
                continue
            assignment[var] = value
            new_domains = clone_domains(domains)
            new_domains[var] = [value]
            arcs = [
                (neighbor_var, var)
                for neighbor_var in (var - 1, var + 1)
                if 0 <= neighbor_var <= max_time and neighbor_var not in assignment
            ]
            if self._ac3(new_domains, arcs or None):
                result = self._backtrack_mac(assignment, new_domains, max_time)
                if result is not None:
                    return result
            del assignment[var]
        return None

    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        self._prepare(state)
        for max_time in self._attempt_limits():
            self._current_max_time = max_time
            domains = self._init_domains(max_time)
            if not self._ac3(domains):
                continue
            solution = self._backtrack_mac({0: self._start_pos}, domains, max_time)
            if solution:
                self._current_path = self._path_from_solution(solution)
                return self._current_path
        self._current_path = []
        return None
