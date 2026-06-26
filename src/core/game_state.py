from dataclasses import dataclass, field, replace
from typing import FrozenSet, Mapping, Optional, Tuple

from core.environment import visible_positions


Position = Tuple[int, int]


@dataclass(frozen=True)
class GameState:
    """Immutable snapshot consumed by the game engine and AI algorithms."""

    jerry_pos: Position
    jerry_hp: int
    jerry_max_hp: int
    jerry_stunned_turns: int
    enemies: Tuple[Tuple[str, str, Position, int], ...]
    walls: FrozenSet[Position]
    cheese_pos: Position
    grid_size: int
    turn: int = 0
    score: int = 0
    costs: Optional[Mapping[Position, float]] = field(
        default=None, compare=False, hash=False, repr=False
    )
    jerry_velocity_y: int = 0
    scroll_offset_y: int = 0
    loss_reason: Optional[str] = None
    fog_cells: FrozenSet[Position] = frozenset()
    vision_radius: int = 2
    last_action: Optional["Action"] = None

    def in_bounds(self, pos: Position) -> bool:
        row, column = pos
        return 0 <= row < self.grid_size and 0 <= column < self.grid_size

    def is_walkable(self, pos: Position) -> bool:
        return self.in_bounds(pos) and pos not in self.walls and self.get_cost(pos) < 3.0

    def get_neighbors(self, pos: Position) -> list:
        row, column = pos
        candidates = (
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1),
        )
        return [candidate for candidate in candidates if self.is_walkable(candidate)]

    def apply_jerry_state(
        self, new_pos: Position, hp_change: int = 0, stun_change: int = 0
    ) -> "GameState":
        new_hp = min(self.jerry_max_hp, max(0, self.jerry_hp + hp_change))
        new_stun = max(0, self.jerry_stunned_turns + stun_change)
        return replace(
            self,
            jerry_pos=new_pos,
            jerry_hp=new_hp,
            jerry_stunned_turns=new_stun,
        )

    def apply_enemies_state(self, new_enemies: Tuple) -> "GameState":
        return replace(self, enemies=new_enemies)

    def advance_turn(self) -> "GameState":
        return replace(self, turn=self.turn + 1)

    def is_win(self) -> bool:
        if self.jerry_pos == self.cheese_pos:
            return True
        bosses = [enemy for enemy in self.enemies if enemy[1] == "vacuum_boss"]
        return bool(bosses) and all(enemy[3] <= 0 for enemy in bosses)

    def is_lose(self) -> bool:
        return (
            self.loss_reason is not None
            or self.jerry_hp <= 0
            or not self.in_bounds(self.jerry_pos)
        )

    def get_cost(self, pos: Position) -> float:
        return 1.0 if self.costs is None else self.costs.get(pos, 1.0)

    def get_visible_positions(self, pos=None) -> FrozenSet[Position]:
        return visible_positions(
            pos or self.jerry_pos,
            self.grid_size,
            self.vision_radius,
        )
