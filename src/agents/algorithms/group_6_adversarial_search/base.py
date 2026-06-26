from __future__ import annotations

from typing import List, Tuple

from agents.base_agent import BaseAgent
from agents.search_utils import legal_cardinal_actions, manhattan
from core.action import Action
from core.boss_logic import BossLogic
from core.environment import apply_grid_action
from core.game_state import GameState


Position = Tuple[int, int]
BossEntry = Tuple[int, Tuple[str, str, Position, int]]


class AdversarialAgentBase(BaseAgent):
    BOSS_TYPES = frozenset({"vacuum_boss", "enemy_adversarial", "tom"})

    def __init__(self, depth: int = 4):
        self._max_depth = depth
        self._visited_log = []
        self._current_path = []
        self._grid_size = 0
        self._walls = frozenset()

    def _get_valid_moves(self, pos: Position, state: GameState, etype: str = None) -> List[Position]:
        return BossLogic.valid_moves(state, etype or "", pos)

    def _get_jerry_actions(self, state: GameState) -> List[Action]:
        return legal_cardinal_actions(state, include_stay=True)

    def _apply_jerry_action(self, state: GameState, action: Action) -> GameState:
        next_pos = apply_grid_action(state.jerry_pos, action, state.walls, state.grid_size)
        return state.apply_jerry_state(next_pos)

    def _apply_boss_move(self, state: GameState, boss_idx: int, new_pos: Position) -> GameState:
        enemies = list(state.enemies)
        enemy_id, enemy_type, _, hp = enemies[boss_idx]
        enemies[boss_idx] = (enemy_id, enemy_type, new_pos, hp)
        return state.apply_enemies_state(tuple(enemies))

    def _get_boss_entry(self, state: GameState) -> BossEntry | None:
        for index, enemy in enumerate(state.enemies):
            if enemy[1] in self.BOSS_TYPES:
                return index, enemy
        return None

    def _get_boss_index(self, state: GameState) -> int:
        entry = self._get_boss_entry(state)
        return -1 if entry is None else entry[0]

    def _get_boss_pos(self, state: GameState) -> Position | None:
        entry = self._get_boss_entry(state)
        return None if entry is None else entry[1][2]

    def _evaluate(self, state: GameState) -> float:
        jerry_pos = state.jerry_pos
        cheese_pos = state.cheese_pos
        boss_entry = self._get_boss_entry(state)

        if jerry_pos == cheese_pos:
            return 10000

        dist_to_boss = 0
        if boss_entry is not None:
            _, (_, boss_type, boss_pos, _) = boss_entry
            if BossLogic.hits_jerry(state, boss_type, boss_pos):
                return -10000
            dist_to_boss = BossLogic.distance_to_jerry(state, boss_type, boss_pos)

        trap_penalty = -200 if state.get_cost(jerry_pos) >= 3.0 else 0
        return -10 * manhattan(jerry_pos, cheese_pos) + 3 * dist_to_boss + trap_penalty

    def _mark_visited(self, state: GameState):
        if state.jerry_pos not in self._visited_log:
            self._visited_log.append(state.jerry_pos)

    def _boss_collision_score(self, state: GameState):
        boss_entry = self._get_boss_entry(state)
        if boss_entry is None:
            return None
        _, (_, boss_type, boss_pos, _) = boss_entry
        return self._evaluate(state) if BossLogic.hits_jerry(state, boss_type, boss_pos) else None

    def _reset_for_search(self, state: GameState):
        self._visited_log = []
        self._grid_size = state.grid_size
        self._walls = state.walls

    def _finish_action(self, state: GameState, action: Action | None) -> Action:
        action = action or Action.STAY
        self._current_path = [state.jerry_pos]
        if action != Action.STAY:
            self._current_path.append(self._apply_jerry_action(state, action).jerry_pos)
        return action
