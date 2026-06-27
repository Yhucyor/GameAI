from typing import Optional, Tuple

from agents.algorithms.group_6_adversarial_search.base import AdversarialAgentBase
from core.action import Action
from core.game_state import GameState


class AlphaBetaAgent(AdversarialAgentBase):
    def __init__(self, depth: int = 4):
        super().__init__(depth)
        self._nodes_pruned = 0

    def _alpha_beta(
        self,
        state: GameState,
        depth: int,
        alpha: float,
        beta: float,
        is_max_turn: bool,
    ) -> Tuple[float, Optional[Action]]:
        self._mark_visited(state)
        if depth == 0 or state.jerry_pos == state.cheese_pos:
            return self._evaluate(state), None

        collision_score = self._boss_collision_score(state)
        if collision_score is not None:
            return collision_score, None

        if is_max_turn:
            best_score = float("-inf")
            best_action = Action.STAY
            for action in self._get_jerry_actions(state):
                score, _ = self._alpha_beta(
                    self._apply_jerry_action(state, action), depth - 1, alpha, beta, False
                )
                if score > best_score:
                    best_score = score
                    best_action = action
                alpha = max(alpha, best_score)
                if alpha >= beta:
                    self._nodes_pruned += 1
                    break
            return best_score, best_action

        boss_entry = self._get_boss_entry(state)
        if boss_entry is None:
            return self._evaluate(state), None

        boss_idx, (_, boss_type, boss_pos, _) = boss_entry
        moves = self._get_valid_moves(boss_pos, state, boss_type)
        if not moves:
            return self._evaluate(state), None

        best_score = float("inf")
        for move in moves:
            score, _ = self._alpha_beta(
                self._apply_boss_move(state, boss_idx, move), depth - 1, alpha, beta, True
            )
            best_score = min(best_score, score)
            beta = min(beta, best_score)
            if alpha >= beta:
                self._nodes_pruned += 1
                break
        return best_score, None

    def get_action(self, state: GameState) -> Action:
        self._reset_for_search(state)
        self._nodes_pruned = 0
        _, action = self._alpha_beta(state, self._max_depth, float("-inf"), float("inf"), True)
        return self._finish_action(state, action)
