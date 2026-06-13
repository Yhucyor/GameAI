from dataclasses import dataclass, replace
from typing import FrozenSet, Tuple, Optional

@dataclass(frozen=True)
class GameState:
    jerry_pos: Tuple[int, int]
    jerry_hp: int
    jerry_max_hp: int
    jerry_stunned_turns: int
    
    # Danh sách kẻ thù: Tuple chứa các Tuple (id, loại, vị_trí, máu)
    # Ví dụ: (("tom_1", "tom", (2, 3), 3),)
    enemies: Tuple[Tuple[str, str, Tuple[int, int], int], ...]
    
    walls: FrozenSet[Tuple[int, int]]
    cheese_pos: Tuple[int, int]
    grid_size: int
    turn: int = 0
    score: int = 0
    costs: dict = None

    def get_neighbors(self, pos):
        """Trả về danh sách các ô kề cạnh hợp lệ."""
        r, c = pos
        moves = [(r-1,c), (r+1,c), (r,c-1), (r,c+1)]
        return [(nr,nc) for nr,nc in moves
                if 0 <= nr < self.grid_size
                and 0 <= nc < self.grid_size
                and (nr,nc) not in self.walls]

    def apply_jerry_state(self, new_pos, hp_change=0, stun_change=0):
        """Cập nhật trạng thái của Jerry."""
        new_hp = min(self.jerry_max_hp, max(0, self.jerry_hp + hp_change))
        # Nếu hp giảm xuống 0, bất động (stun)
        new_stun = max(0, self.jerry_stunned_turns + stun_change)
        return replace(self, jerry_pos=new_pos, jerry_hp=new_hp, jerry_stunned_turns=new_stun)

    def apply_enemies_state(self, new_enemies):
        """Cập nhật danh sách kẻ thù."""
        return replace(self, enemies=new_enemies)

    def advance_turn(self):
        return replace(self, turn=self.turn + 1)

    def is_win(self):
        """Hàm kiểm tra thắng lợi."""
        return self.jerry_pos == self.cheese_pos

    def is_lose(self):
        """Hàm kiểm tra thất bại: Hết máu."""
        # Hiện tại cơ chế là hết máu thì bất động 1 turn rồi hồi 1 máu, nên game không thua ngay lập tức.
        # Chúng ta có thể cấu hình thua nếu hết máu mà không thể hồi sinh. 
        # Tạm thời cứ để là False nếu bạn muốn Endless Revival.
        return False

    def get_cost(self, pos):
        if self.costs is None:
            return 1.0
        return self.costs.get(pos, 1.0)