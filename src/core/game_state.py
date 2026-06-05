from dataclasses import dataclass, replace # Nhập thư viện để tạo class tự động và hàm tạo bản sao (replace)
from typing import FrozenSet, Tuple # Nhập các kiểu dữ liệu (kiểu gợi ý) giúp code rõ ràng và an toàn hơn

@dataclass(frozen=True)   # Đánh dấu đây là Data Class bất biến (frozen=True = không thay đổi được biến sau khi tạo)
class GameState:
    tom_pos: Tuple[int, int]          # Vị trí mèo Tom, là một tuple chứa 2 số nguyên (hàng, cột)
    jerry_pos: Tuple[int, int]        # Vị trí chuột Jerry, là một tuple chứa 2 số nguyên (hàng, cột)
    walls: FrozenSet[Tuple[int, int]] # Tập hợp các tọa độ bức tường, dùng frozenset (tập hợp bất biến) để tránh vô tình chỉnh sửa
    cheese_pos: Tuple[int, int]       # Vị trí pho mát, là một tuple chứa 2 số nguyên (hàng, cột)
    grid_size: int                    # Kích thước ma trận bản đồ (ví dụ 10 nghĩa là bảng 10x10 ô)
    turn: int = 0                     # Lượt hiện tại của trò chơi, giá trị mặc định lúc khởi tạo là 0
    score: int = 0                    # Điểm số hiện tại của game, giá trị mặc định là 0
    
    # Từ điển lưu chi phí từng ô. Tọa độ (hàng, cột) -> cost. Dành cho các bản đồ phức tạp ở Chặng 2.
    costs: dict = None

    def get_neighbors(self, pos):
        """Trả về danh sách các ô kề cạnh hợp lệ (không phải tường, không lọt khỏi bản đồ) từ vị trí 'pos'."""
        r, c = pos # Giải nén tọa độ hàng (r) và cột (c) từ vị trí đầu vào
        # Tạo danh sách các tọa độ 4 hướng (Lên, Xuống, Trái, Phải)
        moves = [(r-1,c), (r+1,c), (r,c-1), (r,c+1)]
        
        # Duyệt qua từng tọa độ mới, chỉ giữ lại tọa độ thỏa mãn điều kiện
        return [(nr,nc) for nr,nc in moves
                if 0 <= nr < self.grid_size  # Tọa độ hàng (nr) không bị âm và không vượt quá lưới
                and 0 <= nc < self.grid_size # Tọa độ cột (nc) không bị âm và không vượt quá lưới
                and (nr,nc) not in self.walls] # Tọa độ không được trùng với bất kỳ ô tường nào

    def apply_jerry_move(self, new_pos):
        """Tạo ra một GameState hoàn toàn mới sau khi Jerry đi, State cũ giữ nguyên không bị thay đổi."""
        # Dùng hàm replace() để sao chép object hiện tại, sau đó ghi đè giá trị jerry_pos mới và tăng turn lên 1
        return replace(self, jerry_pos=new_pos, turn=self.turn+1)

    def is_win(self):
        """Hàm kiểm tra thắng lợi: Trả về True nếu vị trí Jerry trùng với pho mát."""
        return self.jerry_pos == self.cheese_pos

    def is_lose(self):
        """Hàm kiểm tra thất bại: Trả về True nếu vị trí Jerry trùng với Tom."""
        return self.jerry_pos == self.tom_pos
        
    def get_cost(self, pos):
        """Lấy chi phí khi bước vào ô 'pos'. Dùng cho UCS, A*, v.v."""
        if self.costs is None: # Nếu bản đồ này không cấu hình mảng chi phí
            return 1.0         # Mặc định đi vào mọi ô đều tốn 1 đơn vị chi phí
        # Nếu có từ điển chi phí, lấy chi phí của ô đó ra. Nếu ô không có trong danh sách thì lấy 1.0.
        return self.costs.get(pos, 1.0)