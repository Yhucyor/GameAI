from typing import List, Optional, Tuple

from agents.algorithms.group_5_csp.base import Assignment, CSPAgentBase, Domains, Position
from agents.search_utils import clone_domains, manhattan


class ForwardCheckingCSPAgent(CSPAgentBase):
    def _forward_check(
        self,
        domains: Domains,
        assignment: Assignment,
        var: int,
        value: Position,
    ) -> Optional[Domains]:
        next_var = var + 1
        if next_var > self._current_max_time:
            return domains

        new_domains = clone_domains(domains)
        allowed_positions = set(self._get_neighbors(value)) | {value}
        spike_pos = self._get_spike_position_at_time(next_var)
        pruned = [
            candidate
            for candidate in new_domains.get(next_var, [])
            if candidate in allowed_positions
            and candidate != spike_pos
            and manhattan(candidate, self._cheese_pos) <= self._current_max_time - next_var
        ]
        if not pruned:
            return None
        new_domains[next_var] = pruned
        return new_domains

    def _backtrack_fc(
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
            new_domains = self._forward_check(domains, assignment, var, value)
            if new_domains is not None:
                result = self._backtrack_fc(assignment, new_domains, max_time)
                if result is not None:
                    return result
            del assignment[var]
        return None

    def _solve_csp(self, state) -> Optional[List[Tuple[int, int]]]:
        self._prepare(state)
        for max_time in self._attempt_limits():
            self._current_max_time = max_time
            domains = self._forward_check(self._init_domains(max_time), {0: self._start_pos}, 0, self._start_pos)
            if domains is None:
                continue
            solution = self._backtrack_fc({0: self._start_pos}, domains, max_time)
            if solution:
                self._current_path = self._path_from_solution(solution)
                return self._current_path
        self._current_path = []
        return None
