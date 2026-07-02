from core.action import Action


# Bản đồ các hành động di chuyển sang sự thay đổi tọa độ (delta_row, delta_column)
ACTION_DELTAS = {
    Action.UP: (-1, 0),     # Đi lên: Hàng giảm 1, cột giữ nguyên
    Action.DOWN: (1, 0),    # Đi xuống: Hàng tăng 1, cột giữ nguyên
    Action.LEFT: (0, -1),   # Sang trái: Hàng giữ nguyên, cột giảm 1
    Action.RIGHT: (0, 1),   # Sang phải: Hàng giữ nguyên, cột tăng 1
    Action.STAY: (0, 0),    # Đứng im: Hàng và cột giữ nguyên
}


def apply_grid_action(position, action, walls, grid_size):
    """Apply one cardinal action; blocked actions leave the agent in place."""
    # Lấy tọa độ hiện tại
    row, column = position
    # Lấy độ lệch (delta) tương ứng với hành động, mặc định là (0,0) nếu hành động không hợp lệ
    delta_row, delta_column = ACTION_DELTAS.get(action, (0, 0))
    # Tính toán tọa độ vị trí tiếp theo (ứng viên)
    candidate = row + delta_row, column + delta_column
    
    # Kiểm tra xem vị trí ứng viên có nằm trong ranh giới bản đồ và không đâm vào tường hay không
    if (0 <= candidate[0] < grid_size
            and 0 <= candidate[1] < grid_size
            and candidate not in walls):
        return candidate # Nếu hợp lệ thì di chuyển tới vị trí mới
    return position # Nếu không hợp lệ (đâm tường, ra ngoài bản đồ), giữ nguyên vị trí cũ


def nondeterministic_outcomes(position, action, walls, grid_size):
    """Wind model: an intended move either succeeds or leaves Jerry in place."""
    # Thử tính toán kết quả của việc di chuyển bình thường
    moved = apply_grid_action(position, action, walls, grid_size)
    
    # Nếu bị vướng tường/bản đồ và không thể di chuyển, chắc chắn 100% sẽ ở lại vị trí cũ
    if moved == position:
        return (position,)
    
    # Nếu đường đi hợp lệ, trả về 2 kết quả khả thi: di chuyển thành công HOẶC trượt ngã và ở lại vị trí cũ
    return moved, position


def visible_positions(position, grid_size, radius):
    # Lấy tọa độ trung tâm (vị trí hiện tại)
    row, column = position
    visible = set()
    
    # Duyệt qua một khu vực hình vuông có kích thước (2*radius) bao quanh vị trí hiện tại
    for delta_row in range(-radius, radius + 1):
        for delta_column in range(-radius, radius + 1):
            # Lọc theo khoảng cách Manhattan để tạo thành hình thoi (kim cương) thay vì hình vuông
            if abs(delta_row) + abs(delta_column) > radius:
                continue
            
            # Tính toán tọa độ của ô đang xét
            candidate = row + delta_row, column + delta_column
            
            # Nếu ô đang xét nằm trong bản đồ, thêm nó vào danh sách các ô có thể nhìn thấy
            if 0 <= candidate[0] < grid_size and 0 <= candidate[1] < grid_size:
                visible.add(candidate)
                
    # Trả về một tập hợp (frozenset - không thể chỉnh sửa) chứa tất cả các tọa độ nhìn thấy
    return frozenset(visible)
