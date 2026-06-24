import heapq # Import thư viện heapq cung cấp cấu trúc dữ liệu Hàng Đợi Ưu Tiên (Priority Queue)
from agents.base_agent import BaseAgent # Kế thừa lớp trừu tượng Agent cơ sở
from core.action import Action # Import định nghĩa các hành động (Enum)

class GreedyAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm Greedy Best-First (Tham lam)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer vẽ animation
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột."""
        self._visited_log = [] # Làm mới lại nhật ký duyệt đồ thị mỗi khi bắt đầu tìm
        
        # Gọi hàm nội bộ để tìm đường (path) trả về danh sách các ô từ đích về xuất phát
        path = self._greedy(state)
        
        # Nếu path rỗng hoặc chỉ có 1 ô (đang đứng ở đích), thì đứng yên
        if not path or len(path) < 2:
            return Action.STAY
            
        # Nước đi tiếp theo chính là phần tử thứ 2 trong danh sách đường đi
        next_pos = path[1]
        
        # Chuyển đổi từ tọa độ vật lý sang Action Enum (UP/DOWN/LEFT/RIGHT)
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _heuristic(self, pos, goal):
        """Tính toán giá trị Heuristic - Khoảng cách Manhattan từ ô hiện tại tới đích."""
        # Trị tuyệt đối hiệu của hàng + trị tuyệt đối hiệu của cột
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def _greedy(self, state):
        """Hàm thuật toán Greedy Best-First Search xử lý duyệt đồ thị cốt lõi."""
        start = state.jerry_pos # Điểm xuất phát
        goal  = state.cheese_pos # Đích đến
        
        # Sử dụng biến đếm counter để tránh trường hợp 2 node có cùng heuristic, 
        # Python sẽ cố gắng đi so sánh 2 cái 'path' với nhau gây lỗi logic ngầm.
        counter = 0
        
        # Hàng đợi ưu tiên sẽ tự động xếp ô có heuristic nhỏ nhất lên đầu.
        frontier = []
        
        # Đẩy trạng thái ban đầu vào hàng đợi. 
        # Cấu trúc: (Giá trị Heuristic, Biến đếm, Đường đi tính đến hiện tại)
        heapq.heappush(frontier, (self._heuristic(start, goal), counter, [start]))
        
        # Tập hợp visited lưu các ô đã duyệt (tập hợp set xử lý rất nhanh O(1))
        visited = {start}

        # Vòng lặp sẽ chạy cho đến khi hàng đợi không còn phần tử nào
        while frontier:
            # Lấy ô có giá trị heuristic (khoảng cách ước lượng) NHỎ NHẤT ra khỏi hàng đợi.
            # Dấu _ dùng để bỏ qua không đọc các biến không cần thiết (heuristic và counter)
            _, _, path = heapq.heappop(frontier)
            current = path[-1] # Ô cuối cùng trong mảng đường đi là ô hiện đang đứng
            
            # Ghi vào nhật ký vẽ hình mỗi khi một ô được xét (rút ra từ frontier)
            self._visited_log.append(current)

            # Nếu ô hiện tại là đích thì ngưng và trả về đường đi
            if current == goal:
                return path
                
            # Duyệt qua 4 ô kề cạnh (hợp lệ, không phải tường)
            for neighbor in state.get_neighbors(current):
                # Nếu ô này chưa từng được khám phá (cho vào hàng đợi)
                if neighbor not in visited:
                    visited.add(neighbor) # Đánh dấu đã cho vào hàng đợi để không bị lặp
                    counter += 1          # Tăng bộ đếm cho phần tử mới
                    
                    # Tính khoảng cách Manhattan của ô kề cạnh này so với đích
                    h_val = self._heuristic(neighbor, goal)
                    
                    # Đẩy ô kề cạnh này vào hàng đợi ưu tiên kèm theo đường đi nối dài thêm 1 ô
                    heapq.heappush(frontier, (h_val, counter, path + [neighbor]))
                    
        # Trả về mảng rỗng nếu không có bất cứ con đường nào tìm được
        return []

    def _pos_to_action(self, pos, next_pos):
        """Hàm tiện ích: Dịch tọa độ chênh lệch thành hướng di chuyển Action Enum."""
        dr = next_pos[0] - pos[0] # Độ chênh lệch hàng
        dc = next_pos[1] - pos[1] # Độ chênh lệch cột
        
        # Từ điển ánh xạ
        mapping = {
            (-1, 0): Action.UP, 
            (1, 0): Action.DOWN,
            (0, -1): Action.LEFT, 
            (0, 1): Action.RIGHT
        }
        # Nếu lệch khớp vào từ điển thì trả về hướng đó, ngược lại trả về STAY
        return mapping.get((dr, dc), Action.STAY)

    def get_visited_log(self):
        """Getter trả về lịch sử duyệt (chỉ dùng cho mục đích vẽ Visualizer)."""
        return self._visited_log
