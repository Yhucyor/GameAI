from dataclasses import dataclass  # Import thư viện dataclass giúp tạo nhanh lớp chứa dữ liệu (data class) trong Python
from typing import Iterator, Optional, Tuple  # Import các kiểu gợi ý (type hint) phục vụ định nghĩa kiểu dữ liệu


# Định nghĩa kiểu dữ liệu Position (Tọa độ) là một tuple chứa 2 số nguyên đại diện cho (hàng, cột) hoặc (y, x)
Position = Tuple[int, int]


# Thiết lập decorator @dataclass với tham số frozen=True để biến đối tượng thành bất biến (không thể chỉnh sửa giá trị sau khi tạo)
@dataclass(frozen=True)
class SearchResult:
    """
    Lớp đóng gói kết quả tìm kiếm chung.
    Được trả về bởi tất cả các thuật toán tìm đường thông qua lớp giám khảo AIEvaluator.
    """

    algorithm: str  # Tên định danh của thuật toán tìm kiếm được sử dụng (ví dụ: 'bfs', 'dfs', 'astar')
    group: str      # Tên nhóm phân loại của thuật toán (ví dụ: 'group_1_uninformed_search', 'group_2_informed_search')
    path: Tuple[Position, ...] = ()       # Tuple chứa danh sách tọa độ các bước đi trên đường đi tìm thấy (mặc định là rỗng)
    visited: Tuple[Position, ...] = ()    # Tuple chứa danh sách tọa độ các ô lưới đã được duyệt qua trong quá trình tìm kiếm
    success: bool = False                 # Trạng thái tìm đường thành công hay thất bại (mặc định là False)
    elapsed_ms: float = 0.0               # Thời gian chạy thực thi của thuật toán tính bằng mili-giây (mặc định là 0.0)
    path_cost: float = 0.0                # Tổng chi phí (trọng số di chuyển) của con đường tìm thấy (mặc định là 0.0)
    error: Optional[str] = None           # Lưu thông tin lỗi dạng chuỗi nếu quá trình tìm đường gặp sự cố (mặc định là None)
    history_states: Optional[tuple] = None  # Tuple chứa lịch sử các trạng thái game đi qua (dành cho thuật toán đối kháng/môi trường phức tạp)
    actions: Tuple = ()                   # Tuple chứa danh sách các Action cụ thể (UP, DOWN, LEFT, RIGHT...) tương ứng với đường đi

    def __iter__(self) -> Iterator:
        """
        Phương thức hỗ trợ giải nén (unpacking) đối tượng.
        Giúp giữ khả năng tương thích với giao diện hiển thị cũ vốn chỉ cần 4 thông số cơ bản:
        ví dụ: `name, path, visited, success = search_result`
        """
        yield self.algorithm  # Trả về lần lượt tên thuật toán đầu tiên khi được lặp qua
        yield list(self.path)  # Trả về danh sách đường đi (chuyển đổi từ tuple sang list)
        yield list(self.visited)  # Trả về danh sách các ô đã duyệt (chuyển đổi từ tuple sang list)
        yield self.success  # Trả về trạng thái tìm kiếm thành công cuối cùng
