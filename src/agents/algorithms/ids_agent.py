from agents.base_agent import BaseAgent # Kế thừa lớp trừu tượng Agent cơ sở
from core.action import Action # Import định nghĩa các hành động (Enum)

class IDSAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm theo chiều sâu lặp tăng dần IDS (Iterative Deepening Search)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer vẽ animation
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột."""
        self._visited_log = [] # Làm mới lại nhật ký duyệt đồ thị mỗi khi bắt đầu tìm
        
        # Gọi hàm nội bộ IDS để tìm đường (path)
        path = self._ids(state)
        
        # Nếu path rỗng hoặc chỉ có 1 ô (đang đứng ở đích), thì đứng yên
        if not path or len(path) < 2:
            return Action.STAY
            
        # Nước đi tiếp theo chính là phần tử thứ 2 trong danh sách đường đi
        next_pos = path[1]
        
        # Chuyển đổi từ tọa độ vật lý sang Action Enum (UP/DOWN/LEFT/RIGHT)
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _ids(self, state):
        """Hàm vòng lặp IDS (ITERATIVE-DEEPENING-SEARCH trên slide)"""
        # Giới hạn độ sâu tăng dần từ 0 cho đến vô cùng (hoặc giới hạn tối đa của map)
        # Thông thường với map grid, tối đa là bằng số lượng ô trên bản đồ
        max_depth = state.grid_size * state.grid_size
        
        for depth in range(0, max_depth):
            # Gọi hàm tìm kiếm giới hạn độ sâu (DEPTH-LIMITED-SEARCH)
            result, is_cutoff = self._dls(state, depth)
            
            # Nếu kết quả trả về đường đi hợp lệ (không phải rỗng) thì trả về ngay
            if result:
                return result
                
            # Nếu không bị cutoff (tức là đã duyệt hết toàn bộ đồ thị mà không thấy đích), 
            # thuật toán sẽ dừng sớm vì tăng độ sâu thêm cũng không giải quyết được gì.
            if not is_cutoff:
                break
                
        return []

    def _dls(self, state, limit):
        """Hàm tìm kiếm giới hạn độ sâu (DEPTH-LIMITED-SEARCH trên slide)"""
        start = state.jerry_pos
        goal  = state.cheese_pos
        
        # Frontier lưu: (mảng_đường_đi_path, độ_sâu_hiện_tại)
        # Khởi tạo với nút gốc ở độ sâu 0
        frontier = [([start], 0)]
        
        is_cutoff_occurred = False
        
        # Lưu ý: Với DLS thông thường trong không gian trạng thái Grid để tránh lặp vô hạn ở mỗi tầng,
        # chúng ta lưu visited kèm theo độ sâu nhỏ nhất từng đạt tới ô đó.
        visited = {start: 0}

        while frontier:
            path, depth = frontier.pop() # Cơ chế LIFO (Stack)
            current = path[-1]
            
            # Ghi vào nhật ký vẽ hình mỗi khi một ô được xét
            self._visited_log.append(current)

            # Nếu ô hiện tại là đích -> Trả về đường đi thành công
            if current == goal:
                return path, False
                
            # Nếu chạm giới hạn độ sâu quy định của tầng này -> Báo hiệu có cutoff
            if depth >= limit:
                is_cutoff_occurred = True
                continue
                
            # Duyệt qua các ô kề cạnh
            for neighbor in state.get_neighbors(current):
                # Kiểm tra tránh Mèo (Nếu cấu trúc game của bạn yêu cầu né mèo)
                if hasattr(state, 'cat_pos') and neighbor == state.cat_pos:
                    continue
                    
                next_depth = depth + 1
                
                # Điều kiện loại bỏ chu trình (IS-CYCLE trên slide):
                # Chỉ duyệt nếu neighbor chưa đi qua, HOẶC tìm thấy đường ngắn hơn tới neighbor đó
                if neighbor not in visited or next_depth < visited[neighbor]:
                    visited[neighbor] = next_depth
                    frontier.append((path + [neighbor], next_depth))
                    
        # Trả về mảng rỗng kèm trạng thái xem có bị chặn bởi giới hạn độ sâu (cutoff) hay không
        return [], is_cutoff_occurred

    def _pos_to_action(self, pos, next_pos):
        """Hàm tiện ích: Dịch tọa độ chênh lệch thành hướng di chuyển Action Enum."""
        dr = next_pos[0] - pos[0]
        dc = next_pos[1] - pos[1]
        
        mapping = {
            (-1, 0): Action.UP, 
            (1, 0): Action.DOWN,
            (0, -1): Action.LEFT, 
            (0, 1): Action.RIGHT
        }
        return mapping.get((dr, dc), Action.STAY)

    def get_visited_log(self):
        """Getter trả về lịch sử duyệt (chỉ dùng cho mục đích vẽ Visualizer)."""
        return self._visited_log