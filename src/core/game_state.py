from dataclasses import dataclass, field, replace
from typing import FrozenSet, Mapping, Optional, Tuple

from core.environment import visible_positions


# Định nghĩa kiểu dữ liệu Position (Tọa độ) là một cặp số nguyên (hàng, cột)
Position = Tuple[int, int]


@dataclass(frozen=True)
class GameState:
    """
    Immutable snapshot consumed by the game engine and AI algorithms.
    Đây là BỨC ẢNH CHỤP "HIỆN TRƯỜNG" của game tại một thời điểm cụ thể.
    @dataclass(frozen=True) nghĩa là bức ảnh này BẤT BIẾN (không ai được phép sửa trực tiếp).
    Mỗi khi game thay đổi (di chuyển, mất máu), một "bức ảnh" mới sẽ được tạo ra.
    """

    jerry_pos: Position          # Tọa độ hiện tại của Jerry
    jerry_hp: int                # Số máu (HP) hiện tại của Jerry
    jerry_max_hp: int            # Máu tối đa của Jerry (thường là 3)
    jerry_stunned_turns: int     # Số lượt Jerry đang bị choáng (không di chuyển được)
    enemies: Tuple[Tuple[str, str, Position, int], ...] # Danh sách kẻ địch (ID, Loại, Tọa độ, Máu)
    walls: FrozenSet[Position]   # Tập hợp tọa độ các bức tường (không đi xuyên qua được)
    cheese_pos: Position         # Tọa độ của miếng phô mai (đích đến)
    grid_size: int               # Kích thước của bản đồ (ví dụ: 20 nghĩa là bản đồ 20x20)
    
    turn: int = 0                # Số lượt (Turn) đã trôi qua
    score: int = 0               # Điểm số hiện tại
    
    # Bảng giá trị thể lực (cost) của từng ô đất. (Ví dụ: vũng bùn tốn 3 điểm, đường bằng tốn 1 điểm)
    costs: Optional[Mapping[Position, float]] = field(
        default=None, compare=False, hash=False, repr=False
    )
    
    jerry_velocity_y: int = 0    # Vận tốc rơi tự do của Jerry (chỉ dùng cho màn chơi Platformer - giống Mario)
    loss_reason: Optional[str] = None # Lý do thua game (Nếu có)
    fog_cells: FrozenSet[Position] = frozenset() # Tọa độ các đám sương mù che khuất tầm nhìn
    vision_radius: int = 2       # Bán kính tầm nhìn của Jerry (mặc định là nhìn xa 2 ô)
    last_action: Optional["Action"] = None # Hành động vừa được thực hiện ở lượt trước

    def in_bounds(self, pos: Position) -> bool:
        """Kiểm tra xem tọa độ có nằm gọn bên trong bản đồ không (chưa rớt ra ngoài)."""
        row, column = pos
        return 0 <= row < self.grid_size and 0 <= column < self.grid_size

    def is_walkable(self, pos: Position) -> bool:
        """Kiểm tra xem ô này CÓ THỂ ĐI VÀO được không (trong map, không vướng tường, không phải hố sâu)."""
        # Nếu cost >= 3.0 thường được coi là chướng ngại vật/bẫy gai chết người không nên bước vào
        return self.in_bounds(pos) and pos not in self.walls and self.get_cost(pos) < 3.0

    def get_neighbors(self, pos: Position) -> list:
        """Lấy danh sách 4 ô kề cạnh (Trên, Dưới, Trái, Phải) mà Jerry có thể bước vào."""
        row, column = pos
        candidates = (
            (row - 1, column), # Phía trên
            (row + 1, column), # Phía dưới
            (row, column - 1), # Bên trái
            (row, column + 1), # Bên phải
        )
        # Chỉ giữ lại những ô nào ĐI VÀO ĐƯỢC (không phải tường)
        return [candidate for candidate in candidates if self.is_walkable(candidate)]

    def apply_jerry_state(
        self, new_pos: Position, hp_change: int = 0, stun_change: int = 0
    ) -> "GameState":
        """
        Tạo ra một 'Bức ảnh chụp' GameState MỚI, với vị trí hoặc máu của Jerry được cập nhật.
        Hàm `replace()` giữ nguyên cảnh vật cũ, chỉ thay đổi thông số của Jerry.
        """
        # Đảm bảo máu không vượt quá mức tối đa (jerry_max_hp) và không nhỏ hơn 0
        new_hp = min(self.jerry_max_hp, max(0, self.jerry_hp + hp_change))
        # Đảm bảo số lượt choáng không bị âm
        new_stun = max(0, self.jerry_stunned_turns + stun_change)
        
        return replace(
            self,
            jerry_pos=new_pos,
            jerry_hp=new_hp,
            jerry_stunned_turns=new_stun,
        )

    def apply_enemies_state(self, new_enemies: Tuple) -> "GameState":
        """Tạo ra GameState mới với vị trí kẻ địch được cập nhật."""
        return replace(self, enemies=new_enemies)

    def advance_turn(self) -> "GameState":
        """Tạo ra GameState mới với số Lượt chơi (Turn) tăng thêm 1."""
        return replace(self, turn=self.turn + 1)

    def is_win(self) -> bool:
        """Kiểm tra điều kiện THẮNG GAME."""
        # Điều kiện 1: Jerry ăn được phô mai
        if self.jerry_pos == self.cheese_pos:
            return True
        
        # Điều kiện 2: Giết được con Boss hút bụi (nếu màn chơi đó có Boss)
        bosses = [enemy for enemy in self.enemies if enemy[1] == "vacuum_boss"]
        # Thắng khi trên bản đồ có Boss VÀ tất cả Boss đều đã hết máu (hp <= 0)
        return bool(bosses) and all(enemy[3] <= 0 for enemy in bosses)

    def is_lose(self) -> bool:
        """Kiểm tra điều kiện THUA GAME."""
        return (
            self.loss_reason is not None   # Bị bắt hoặc mắc lỗi
            or self.jerry_hp <= 0          # Hết sạch máu
            or not self.in_bounds(self.jerry_pos) # Bị rơi ra khỏi bản đồ vũ trụ
        )

    def get_cost(self, pos: Position) -> float:
        """Lấy giá trị thể lực (cost) khi bước vào một ô. Nếu không khai báo gì, mặc định là tốn 1.0."""
        return 1.0 if self.costs is None else self.costs.get(pos, 1.0)

    def get_visible_positions(self, pos=None) -> FrozenSet[Position]:
        """Gọi hàm lấy tầm nhìn hình thoi để biết hiện tại Jerry đang nhìn thấy được những ô nào."""
        return visible_positions(
            pos or self.jerry_pos,
            self.grid_size,
            self.vision_radius,
        )

