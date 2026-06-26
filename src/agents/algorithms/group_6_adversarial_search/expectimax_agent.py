from typing import List, Optional, Tuple

from agents.algorithms.group_6_adversarial_search.base import AdversarialAgentBase
from core.action import Action
from core.boss_logic import BossLogic
from core.game_state import GameState


class ExpectimaxAgent(AdversarialAgentBase):
    def _get_boss_move_probabilities(
        self,
        boss_pos: Tuple[int, int],
        jerry_pos: Tuple[int, int],
        state: GameState,
        etype: str = None,
    ) -> List[Tuple[Tuple[int, int], float]]:
        moves = self._get_valid_moves(boss_pos, state, etype)
        if not moves:
            return [(boss_pos, 1.0)]

        current_dist = BossLogic.distance_to_jerry(state, etype or "", boss_pos)
        chase_moves = [
            move for move in moves
            if BossLogic.distance_to_jerry(state, etype or "", move) < current_dist
        ] or moves

        probabilities = {}
        chase_prob = 0.7 / len(chase_moves)
        random_prob = 0.3 / len(moves)
        for move in moves:
            probabilities[move] = random_prob + (chase_prob if move in chase_moves else 0.0)

        total = sum(probabilities.values())
        return [(move, probability / total) for move, probability in probabilities.items()]

    def _expectimax(self, state: GameState, depth: int, is_max_turn: bool) -> Tuple[float, Optional[Action]]:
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
                score, _ = self._expectimax(self._apply_jerry_action(state, action), depth - 1, False)
                if score > best_score:
                    best_score = score
                    best_action = action
            return best_score, best_action

        boss_entry = self._get_boss_entry(state)
        if boss_entry is None:
            return self._evaluate(state), None

        boss_idx, (_, boss_type, boss_pos, _) = boss_entry
        expected_score = 0.0
        for move, probability in self._get_boss_move_probabilities(boss_pos, state.jerry_pos, state, boss_type):
            score, _ = self._expectimax(
                self._apply_boss_move(state, boss_idx, move), depth - 1, True
            )
            expected_score += probability * score
        return expected_score, None

    def get_action(self, state: GameState) -> Action:
        self._reset_for_search(state)
        _, action = self._expectimax(state, self._max_depth, True)
        return self._finish_action(state, action)
