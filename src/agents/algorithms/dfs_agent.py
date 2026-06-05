from agents.base_agent import BaseAgent
from core.action import Action

class DFSAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm theo chiều sâu (DFS)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer vẽ animation
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột."""
        self._visited_log = [] # Làm mới lại nhật ký duyệt đồ thị mỗi khi bắt đầu tìm
        
        path = self._dfs(state)
        
        if not path or len(path) < 2:
            return Action.STAY
            
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _dfs(self, state):
        """Hàm thuật toán DFS sử dụng ngăn xếp (Stack LIFO) để tránh tràn bộ nhớ."""
        start = state.jerry_pos
        goal  = state.cheese_pos
        
        # Trường hợp gốc: Jerry đang đứng ngay trên miếng pho mát
        if start == goal:
            return [start]
            
        # frontier là một stack lưu trữ các đường đi, khởi tạo với đường đi chứa điểm bắt đầu
        frontier = [[start]]
        # Tập hợp visited lưu các ô đã được đưa vào frontier/reached để tránh trùng lặp
        visited = {start}

        while frontier:
            # Lấy đường đi ra từ cuối danh sách (cơ chế LIFO của Stack)
            path = frontier.pop()
            current = path[-1]
            
            # Ghi vào nhật ký vẽ hình của Visualizer
            self._visited_log.append(current)
            
            # Nếu đỉnh hiện tại là đích (được lấy ra khỏi stack), trả về đường đi
            if current == goal:
                return path

            # Duyệt qua các ô kề cạnh hợp lệ của ô hiện tại
            for neighbor in state.get_neighbors(current):
                # Yêu cầu đặc biệt: Early Goal Test
                # Nếu nút kề là đích (goal) thì trả về luôn đường đi, không push vào stack nữa
                if neighbor == goal:
                    self._visited_log.append(neighbor) # Thêm đích vào log để hiển thị loang màu đẹp mắt
                    return path + [neighbor]
                    
                if neighbor not in visited:
                    visited.add(neighbor)
                    frontier.append(path + [neighbor])
                    
        return []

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
