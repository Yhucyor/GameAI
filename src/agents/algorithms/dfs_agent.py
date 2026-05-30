from agents.base_agent import BaseAgent # Kế thừa lớp trừu tượng Agent cơ sở
from core.action import Action # Import định nghĩa các hành động (Enum)

class DFSAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm theo chiều sâu DFS (Depth-First Search)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer vẽ animation
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột."""
        self._visited_log = [] # Làm mới lại nhật ký duyệt đồ thị mỗi khi bắt đầu tìm
        
        # Gọi hàm nội bộ để tìm đường (path)
        path = self._dfs(state)
        
        # Nếu path rỗng hoặc chỉ có 1 ô (đang đứng ở đích), thì đứng yên
        if not path or len(path) < 2:
            return Action.STAY
            
        # Nước đi tiếp theo chính là phần tử thứ 2 trong danh sách đường đi
        next_pos = path[1]
        
        # Chuyển đổi từ tọa độ vật lý sang Action Enum (UP/DOWN/LEFT/RIGHT)
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _dfs(self, state):
        """Hàm thuật toán DFS xử lý duyệt đồ thị cốt lõi bằng cấu trúc Ngăn xếp (Stack)."""
        start = state.jerry_pos # Điểm xuất phát
        goal  = state.cheese_pos # Đích đến
        
        # Sử dụng một list Python thông thường đóng vai trò như một Stack (LIFO)
        # Mỗi phần tử trong Stack là một mảng đường đi 'path' dẫn từ start đến ô hiện tại
        frontier = [[start]]
        
        # Tập hợp visited lưu các ô đã duyệt qua
        visited = {start}

        # Vòng lặp chạy cho đến khi Stack không còn phần tử nào
        while frontier:
            # LẤY PHẦN TỬ CUỐI CÙNG RA (Cơ chế LIFO của Stack - Khác biệt duy nhất với BFS)
            path = frontier.pop() 
            current = path[-1] # Ô cuối cùng trong mảng đường đi là ô hiện đang đứng
            
            # Ghi vào nhật ký vẽ hình mỗi khi một ô được rút ra từ frontier
            self._visited_log.append(current)

            # Nếu ô hiện tại là đích thì ngưng và trả về đường đi
            if current == goal:
                return path
                
            # Duyệt qua 4 ô kề cạnh (hợp lệ, không phải tường)
            for neighbor in state.get_neighbors(current):
                # Nếu ô này chưa từng được khám phá
                if neighbor not in visited:
                    visited.add(neighbor) # Đánh dấu đã cho vào Stack để không bị lặp
                    
                    # Thêm đường đi mới kéo dài tới neighbor vào CUỐI của frontier (Stack)
                    frontier.append(path + [neighbor])
                    
        # Trả về mảng rỗng nếu không tìm được đường đi
        return []

    def _pos_to_action(self, pos, next_pos):
        """Hàm tiện ích: Dịch tọa độ chênh lệch thành hướng di chuyển Action Enum."""
        dr = next_pos[0] - pos[0] # Độ chênh lệch hàng
        dc = next_pos[1] - pos[1] # Độ chênh lệch cột
        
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