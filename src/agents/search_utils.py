from __future__ import annotations  # Cho phép sử dụng gợi ý kiểu dữ liệu tự tham chiếu (ví dụ sử dụng tên Class trước khi nó định nghĩa xong)

from typing import Dict, Iterable, List, Mapping, Sequence, Tuple, TypeVar  # Import các thư viện bổ trợ gợi ý kiểu dữ liệu (Type hints)

from core.action import Action  # Import Enum Action đại diện cho các hành động di chuyển trong game
from core.environment import ACTION_DELTAS, apply_grid_action  # ACTION_DELTAS: Độ lệch toạ độ. apply_grid_action: hàm di chuyển thực tế trên lưới.


Position = Tuple[int, int]  # Định nghĩa kiểu dữ liệu Position là một tuple gồm 2 số nguyên (hàng, cột) hoặc (y, x)
T = TypeVar("T")  # Khai báo một biến kiểu Generic (Type Variable) phục vụ khai báo kiểu đa dụng


# Định nghĩa bộ các hành động di chuyển theo 4 hướng chính (Không bao gồm hành động đứng yên STAY)
CARDINAL_ACTIONS = (Action.UP, Action.DOWN, Action.LEFT, Action.RIGHT)


# Ánh xạ các hành động đối nghịch nhau nhằm phục vụ việc kiểm soát hướng đi lùi
OPPOSITE_ACTION = {
    Action.UP: Action.DOWN,      # Đối nghịch của LÊN là XUỐNG
    Action.DOWN: Action.UP,      # Đối nghịch của XUỐNG là LÊN
    Action.LEFT: Action.RIGHT,    # Đối nghịch của SANG TRÁI là SANG PHẢI
    Action.RIGHT: Action.LEFT,    # Đối nghịch của SANG PHẢI là SANG TRÁI
}


# Tạo bảng tra cứu ngược: Nhận vào độ lệch toạ độ (delta) và trả về Action tương ứng trong 4 hướng chính
ACTION_BY_DELTA = {
    delta: action
    for action, delta in ACTION_DELTAS.items()
    if action in CARDINAL_ACTIONS
}


def manhattan(start: Position, goal: Position) -> int:
    """Tính toán khoảng cách Manhattan giữa 2 điểm trên lưới vuông (Hàm heuristic phổ biến)."""
    # Khoảng cách Manhattan = |x1 - x2| + |y1 - y2|
    return abs(start[0] - goal[0]) + abs(start[1] - goal[1])


def pos_to_action(pos: Position, next_pos: Position) -> Action:
    """Xác định hành động di chuyển cần thực hiện khi đi từ toạ độ pos sang toạ độ next_pos kề cạnh."""
    # Tính toán chênh lệch tọa độ X và Y giữa hai ô
    delta = next_pos[0] - pos[0], next_pos[1] - pos[1]
    # Trả về hành động tương ứng từ bảng tra cứu ngược, mặc định là STAY (đứng yên) nếu không khớp hướng chính
    return ACTION_BY_DELTA.get(delta, Action.STAY)


def first_step_action(start: Position, path: Sequence[Position]) -> Action:
    """Lấy ra hành động đầu tiên cần thực thi trên đường đi tìm thấy (path) từ toạ độ bắt đầu."""
    # Nếu đường đi có ít nhất 2 toạ độ (bắt đầu và ô kế tiếp), tính hành động di chuyển sang ô tiếp theo. Ngược lại đứng yên.
    return pos_to_action(start, path[1]) if len(path) >= 2 else Action.STAY


def minimum_step_cost(state) -> float:
    """Lấy ra chi phí (cost) di chuyển nhỏ nhất trong tất cả các ô đi qua được trên bản đồ hiện tại."""
    # Lọc tất cả các giá trị cost lớn hơn 0 và nhỏ hơn 3.0 (các ô đi được, bỏ qua ô tường/bẫy chết người >= 3.0)
    costs = [cost for cost in (state.costs or {}).values() if 0 < cost < 3.0]
    # Trả về giá trị chi phí nhỏ nhất tìm được, mặc định trả về 1.0 nếu danh sách rỗng
    return min(costs, default=1.0)


def neighbors_without_cat(state, pos: Position) -> List[Position]:
    """Tìm danh sách các ô lân cận hợp lệ có thể di chuyển đến mà không chứa con mèo Tom."""
    # Lấy tọa độ hiện tại của con mèo từ state (mặc định là None nếu không có)
    cat_pos = getattr(state, "cat_pos", None)
    # Lọc bỏ ô có mèo ra khỏi danh sách các ô lân cận di chuyển được
    return [neighbor for neighbor in state.get_neighbors(pos) if neighbor != cat_pos]


def legal_cardinal_actions(state, include_stay: bool = True) -> List[Action]:
    """Lấy ra danh sách các hành động di chuyển hợp lệ trong 4 hướng chính tại vị trí hiện tại của Jerry."""
    # Chỉ giữ các hành động mà khi di chuyển, vị trí mới của Jerry thay đổi (không bị chặn bởi tường hay biên bản đồ)
    actions = [
        action
        for action in CARDINAL_ACTIONS
        if apply_grid_action(
            state.jerry_pos, action, state.walls, state.grid_size
        ) != state.jerry_pos
    ]
    # Nếu yêu cầu bao gồm cả hành động đứng yên, chèn thêm STAY vào danh sách hành động
    if include_stay:
        actions.append(Action.STAY)
    return actions


def walkable_cells(state) -> List[Position]:
    """Lấy danh sách tọa độ của toàn bộ các ô có thể đi lại được trên bản đồ (loại bỏ ô tường)."""
    return [
        (row, column)
        for row in range(state.grid_size)
        for column in range(state.grid_size)
        if (row, column) not in state.walls
    ]


def within_jump_limit(state, current: Position, neighbor: Position, max_jump: int = 3) -> bool:
    """Kiểm tra xem Jerry có nằm trong giới hạn nhảy thẳng đứng hay không (dùng cho cơ chế nhảy có trọng lực)."""
    # Nếu ô lân cận nằm cùng hàng hoặc ở phía dưới hàng hiện tại (rơi tự do/đi ngang) -> luôn hợp lệ
    if neighbor[0] >= current[0]:
        return True
    
    # Trường hợp nhảy hướng lên (hàng nhỏ hơn hàng hiện tại)
    ground_row = current[0]
    # Tìm hàng đất vững/hàng tường gần nhất ngay phía dưới cột hiện tại để làm điểm tựa nhảy
    while ground_row < state.grid_size and (ground_row, current[1]) not in state.walls:
        ground_row += 1
    # Trả về True nếu khoảng cách từ mặt đất gần nhất tới ô đích nhảy nhỏ hơn hoặc bằng giới hạn max_jump (mặc định 3 ô)
    return ground_row - neighbor[0] <= max_jump


def next_unassigned(assignment: Mapping[int, T], max_time: int) -> int | None:
    """(Phục vụ thuật toán CSP) Tìm lượt thời gian tiếp theo chưa được phân bổ/gán giá trị tọa độ di chuyển."""
    # Trả về lượt thời gian nhỏ nhất (từ 0 đến max_time) chưa có trong từ điển assignment. Mặc định trả về None.
    return next((time for time in range(max_time + 1) if time not in assignment), None)


def clone_domains(domains: Mapping[int, Iterable[Position]]) -> Dict[int, List[Position]]:
    """(Phục vụ thuật toán CSP) Tạo bản sao sâu (deep clone) của miền giá trị Domains để dùng cho quay lui Backtracking."""
    # Chuyển đổi các iterable chứa tọa độ tại mỗi mốc thời gian thành các list độc lập hoàn toàn
    return {time: list(values) for time, values in domains.items()}


def local_search_neighbors(state, pos: Position) -> List[Position]:
    """Tìm các ô lân cận phục vụ các thuật toán tìm kiếm cục bộ (chặn di chuyển giật lùi ngược lại ô vừa đi qua)."""
    # Lấy danh sách ô lân cận không có mèo
    neighbors = neighbors_without_cat(state, pos)
    # Xác định hành động đảo ngược của hành động cuối cùng mà Jerry vừa làm ở lượt trước
    reverse_action = OPPOSITE_ACTION.get(getattr(state, "last_action", None))
    # Nếu không có hành động cũ hoặc hành động cũ không có hướng ngược lại hợp lệ, trả về danh sách lân cận gốc
    if reverse_action is None:
        return neighbors

    # Tính tọa độ ô cũ mà Jerry đứng ở lượt trước bằng cách áp dụng hành động đảo ngược
    previous_pos = apply_grid_action(pos, reverse_action, state.walls, state.grid_size)
    # Lọc bỏ tọa độ ô cũ này khỏi danh sách ô lân cận để ngăn Jerry đi giật lùi (Looping)
    filtered = [neighbor for neighbor in neighbors if neighbor != previous_pos]
    # Trả về danh sách đã lọc, nếu lọc xong bị trống thì trả về danh sách lân cận gốc ban đầu
    return filtered or neighbors
