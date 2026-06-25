from dataclasses import dataclass, field, replace
from typing import FrozenSet, Mapping, Optional, Tuple

from core.environment import visible_positions

@dataclass(frozen=True)
class GameState:
    """
    Lớp lưu trữ trạng thái bất biến (Immutable State) của trò chơi tại một thời điểm.
    Được thiết kế dưới dạng Dataclass (frozen=True) để đảm bảo tính toàn vẹn dữ liệu
    trong quá trình các thuật toán AI duyệt cây trạng thái (Search Tree).
    
    Thuộc tính:
        jerry_pos (Tuple[int, int]): Tọa độ (hàng, cột) hiện tại của Jerry.
        jerry_hp (int): Số lượng máu (HP) hiện tại của Jerry.
        jerry_max_hp (int): Số lượng máu tối đa.
        jerry_stunned_turns (int): Số lượt Jerry bị bất động (Stun) do nhận sát thương.
        enemies (Tuple): Danh sách kẻ thù trên bản đồ. Mỗi phần tử là tuple: (id, loại, vị_trí, máu).
        walls (FrozenSet[Tuple[int, int]]): Tập hợp tọa độ các bức tường không thể đi qua.
        cheese_pos (Tuple[int, int]): Tọa độ (hàng, cột) của miếng phô mai (Mục tiêu).
        grid_size (int): Kích thước của ma trận bản đồ (N x N).
        turn (int): Lượt chơi hiện tại (Dùng để đếm số bước đã thực hiện).
        score (int): Điểm số hiện tại của người chơi.
        costs (dict): Từ điển lưu trữ chi phí (Cost) của từng ô, phục vụ cho thuật toán UCS/A*.
    """
    jerry_pos: Tuple[int, int]
    jerry_hp: int
    jerry_max_hp: int
    jerry_stunned_turns: int
    enemies: Tuple[Tuple[str, str, Tuple[int, int], int], ...]
    walls: FrozenSet[Tuple[int, int]]
    cheese_pos: Tuple[int, int]
    grid_size: int
    turn: int = 0
    score: int = 0
    costs: Optional[Mapping[Tuple[int, int], float]] = field(
        default=None, compare=False, hash=False, repr=False
    )
    jerry_velocity_y: int = 0  # Vận tốc trục dọc (Gravity)
    scroll_offset_y: int = 0
    loss_reason: Optional[str] = None
    fog_cells: FrozenSet[Tuple[int, int]] = frozenset()
    vision_radius: int = 2
    last_action: Optional['Action'] = None  # Track Jerry's last action for animation

    def get_neighbors(self, pos: Tuple[int, int]) -> list:
        """
        Tìm kiếm và trả về danh sách các ô kề cạnh có thể đi tới (Hợp lệ).
        
        Tham số:
            pos (Tuple[int, int]): Tọa độ (hàng, cột) của ô cần tìm hàng xóm.
            
        Trả về:
            list: Danh sách tọa độ (hàng, cột) các ô hợp lệ (không vượt rào, không là tường).
        """
        r, c = pos
        moves = [(r-1,c), (r+1,c), (r,c-1), (r,c+1)]
        return [(nr,nc) for nr,nc in moves
                if 0 <= nr < self.grid_size
                and 0 <= nc < self.grid_size
                and (nr,nc) not in self.walls
                and self.get_cost((nr, nc)) < 3.0]

    def apply_jerry_state(self, new_pos: Tuple[int, int], hp_change: int = 0, stun_change: int = 0) -> 'GameState':
        """
        Tạo và trả về một bản sao mới của GameState với trạng thái được cập nhật của Jerry.
        
        Tham số:
            new_pos (Tuple[int, int]): Tọa độ mới của Jerry.
            hp_change (int): Lượng HP thay đổi (âm hoặc dương).
            stun_change (int): Số lượt bị choáng tăng/giảm thêm.
            
        Trả về:
            GameState: Trạng thái trò chơi mới hoàn toàn độc lập với trạng thái cũ.
        """
        new_hp = min(self.jerry_max_hp, max(0, self.jerry_hp + hp_change))
        new_stun = max(0, self.jerry_stunned_turns + stun_change)
        return replace(self, jerry_pos=new_pos, jerry_hp=new_hp, jerry_stunned_turns=new_stun)

    def apply_enemies_state(self, new_enemies: Tuple) -> 'GameState':
        """
        Tạo bản sao GameState mới với danh sách kẻ thù đã được cập nhật.
        """
        return replace(self, enemies=new_enemies)

    def advance_turn(self) -> 'GameState':
        """Chuyển sang lượt chơi tiếp theo."""
        return replace(self, turn=self.turn + 1)

    def is_win(self) -> bool:
        """
        Kiểm tra điều kiện thắng (Jerry đã nhặt được phô mai).
        
        Trả về:
            bool: True nếu thắng, ngược lại False.
        """
        if self.jerry_pos == self.cheese_pos:
            return True
        bosses = [enemy for enemy in self.enemies if enemy[1] == 'vacuum_boss']
        return bool(bosses) and all(enemy[3] <= 0 for enemy in bosses)

    def is_lose(self) -> bool:
        """
        Jerry thua khi hết HP hoặc rơi ra ngoài ranh giới lưới đang chơi.
        """
        row, column = self.jerry_pos
        outside_grid = not (
            0 <= row < self.grid_size and 0 <= column < self.grid_size
        )
        return self.loss_reason is not None or self.jerry_hp <= 0 or outside_grid

    def get_cost(self, pos: Tuple[int, int]) -> float:
        """
        Lấy chi phí di chuyển (Movement Cost) của một ô cụ thể trên bản đồ.
        Dành cho các thuật toán Informed Search như Uniform Cost Search hoặc A*.
        
        Trả về:
            float: Mức chi phí của ô. Trả về 1.0 nếu ô không có chi phí đặc biệt.
        """
        if self.costs is None:
            return 1.0
        return self.costs.get(pos, 1.0)

    def get_visible_positions(self, pos=None) -> FrozenSet[Tuple[int, int]]:
        return visible_positions(
            pos or self.jerry_pos,
            self.grid_size,
            self.vision_radius,
        )
