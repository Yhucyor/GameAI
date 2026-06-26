from collections import deque
from typing import List, Tuple

from core.game_state import GameState


Position = Tuple[int, int]


class BossLogic:
    TWO_BY_TWO_TYPES = frozenset({"tom", "spike"})
    CHASER_TYPES = frozenset({"tom", "vacuum_boss", "enemy_adversarial"})

    @staticmethod
    def footprint(enemy_type: str, position: Position) -> Tuple[Position, ...]:
        row, col = position
        if enemy_type in BossLogic.TWO_BY_TWO_TYPES:
            return (
                (row, col),
                (row, col + 1),
                (row + 1, col),
                (row + 1, col + 1),
            )
        return (position,)

    @staticmethod
    def is_valid_position(state: GameState, enemy_type: str, position: Position) -> bool:
        for row, col in BossLogic.footprint(enemy_type, position):
            if not (0 <= row < state.grid_size and 0 <= col < state.grid_size):
                return False
            if (row, col) in state.walls:
                return False
        return True

    @staticmethod
    def hits_jerry(state: GameState, enemy_type: str, position: Position) -> bool:
        return state.jerry_pos in BossLogic.footprint(enemy_type, position)

    @staticmethod
    def distance_to_jerry(state: GameState, enemy_type: str, position: Position) -> int:
        return min(
            abs(row - state.jerry_pos[0]) + abs(col - state.jerry_pos[1])
            for row, col in BossLogic.footprint(enemy_type, position)
        )

    @staticmethod
    def valid_moves(state: GameState, enemy_type: str, position: Position) -> List[Position]:
        row, col = position
        moves = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (0, 0)]:
            next_pos = (row + dr, col + dc)
            if BossLogic.is_valid_position(state, enemy_type, next_pos):
                moves.append(next_pos)
        return moves

    @staticmethod
    def move(state: GameState, enemy_type: str, position: Position) -> Position:
        if enemy_type not in BossLogic.CHASER_TYPES:
            return position

        queue = deque([(position, [])])
        visited = {position}

        while queue:
            current, path = queue.popleft()
            if BossLogic.hits_jerry(state, enemy_type, current):
                return path[0] if path else current

            row, col = current
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                next_pos = (row + dr, col + dc)
                if next_pos in visited:
                    continue
                if BossLogic.is_valid_position(state, enemy_type, next_pos):
                    visited.add(next_pos)
                    queue.append((next_pos, path + [next_pos]))

        return BossLogic._greedy_move(state, enemy_type, position)

    @staticmethod
    def _greedy_move(state: GameState, enemy_type: str, position: Position) -> Position:
        best_pos = position
        best_dist = BossLogic.distance_to_jerry(state, enemy_type, position)

        row, col = position
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            next_pos = (row + dr, col + dc)
            if not BossLogic.is_valid_position(state, enemy_type, next_pos):
                continue
            dist = BossLogic.distance_to_jerry(state, enemy_type, next_pos)
            if dist < best_dist:
                best_dist = dist
                best_pos = next_pos

        return best_pos
