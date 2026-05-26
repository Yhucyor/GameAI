from dataclasses import dataclass, replace
from typing import FrozenSet, Tuple

@dataclass(frozen=True)   # frozen=True = không ai sửa được!
class GameState:
    cat_pos: Tuple[int, int]          # (row, col)
    jerry_pos: Tuple[int, int]
    walls: FrozenSet[Tuple[int, int]] # dùng frozenset để immutable
    cheese_pos: Tuple[int, int]
    grid_size: int
    turn: int = 0
    score: int = 0

    def get_neighbors(self, pos):
        """Trả về các ô hợp lệ từ vị trí pos"""
        r, c = pos
        moves = [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]
        return [(nr,nc) for nr,nc in moves
                if 0 <= nr < self.grid_size
                and 0 <= nc < self.grid_size
                and (nr,nc) not in self.walls]

    def apply_jerry_move(self, new_pos):
        """Trả về STATE MỚI, không sửa state hiện tại"""
        return replace(self, jerry_pos=new_pos, turn=self.turn+1)

    def is_win(self):
        return self.jerry_pos == self.cheese_pos

    def is_lose(self):
        return self.jerry_pos == self.cat_pos