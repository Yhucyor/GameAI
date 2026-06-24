from agents.base_agent import BaseAgent # Kế thừa lớp trừu tượng Agent cơ sở
from core.action import Action # Import định nghĩa các hành động (Enum)

class HillClimbingAgent(BaseAgent):
    """
    Đại diện cho Thuật toán Tìm kiếm Leo đồi Đơn giản - Simple Hill Climbing (SHC).
    Thuật toán local search: Chọn ngay trạng thái kế cận đầu tiên TỐT HƠN trạng thái hiện tại.
    """
    
    def __init__(self, max_steps=1000):
        self.max_steps = max_steps
        # Khởi tạo danh sách ghi log các ô đã đi qua phục vụ Visualizer vẽ animation
        self._visited_log = []
        # Lưu trữ đường đi hoàn chỉnh tìm được để file test UI có thể truy xuất
        self._current_path = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy hành động tiếp theo của Chuột Jerry."""
        self._visited_log = [] # Làm mới lại nhật ký duyệt đồ thị mỗi khi bắt đầu tìm
        self._current_path = []
        
        # Gọi hàm nội bộ SHC để tìm đường (path)
        path = self._shc(state)
        self._current_path = path
        
        # Nếu path rỗng hoặc chỉ có 1 ô (đang đứng ở đích hoặc bị kẹt ở cực trị cục bộ), thì đứng yên
        if not path or len(path) < 2:
            return Action.STAY
            
        # Nước đi tiếp theo chính là phần tử thứ 2 trong danh sách đường đi
        next_pos = path[1]
        
        # Chuyển đổi từ tọa độ vật lý sang Action Enum (UP/DOWN/LEFT/RIGHT)
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _manhattan_distance(self, pos1, pos2):
        """Hàm Heuristic tính khoảng cách Manhattan giữa 2 tọa độ trên Grid."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _shc(self, state):
        """Hàm cốt lõi triển khai thuật toán Simple Hill Climbing trên không gian Grid."""
        start = state.jerry_pos
        goal  = state.cheese_pos
        
        # Đường đi hiện tại khởi đầu chỉ chứa vị trí xuất phát của Jerry
        current_path = [start]
        current_pos = start
        current_cost = self._manhattan_distance(current_pos, goal)
        
        # Ghi log ô xuất phát
        self._visited_log.append(current_pos)
        
        # Kiểm tra nếu Jerry đang đứng ngay tại vị trí miếng Pho mát (Đích)
        if current_pos == goal:
            return current_path

        steps = 0
        while steps < self.max_steps:
            steps += 1
            # Cờ đánh dấu xem có tìm được hàng xóm nào tốt hơn (chi phí nhỏ hơn) không
            found_better_neighbor = False
            
            # Duyệt qua các ô kề cạnh (Hành động mở rộng tương đương với cur_node.expand())
            for neighbor in state.get_neighbors(current_pos):
                # Kiểm tra tránh Mèo (Nếu cấu trúc game yêu cầu né mèo)
                if hasattr(state, 'cat_pos') and neighbor == state.cat_pos:
                    continue
                
                # Tránh đi lặp lại các ô đã nằm trong chuỗi đường đi hiện tại (Chống loop vô hạn)
                if neighbor in current_path:
                    continue
                    
                # Tính chi phí (khoảng cách tới đích) của ô kề cận
                neighbor_cost = self._manhattan_distance(neighbor, goal)
                
                # Tiêu chuẩn Simple Hill Climbing: Chọn NGAY neighbor ĐẦU TIÊN tốt hơn current
                if neighbor_cost < current_cost:
                    current_pos = neighbor
                    current_cost = neighbor_cost
                    current_path.append(neighbor)
                    
                    # Ghi nhận ô này vào nhật ký vẽ hình của Visualizer
                    self._visited_log.append(current_pos)
                    
                    found_better_neighbor = True
                    
                    # Nếu ô kề này chính là đích, lập tức trả về đường đi thành công
                    if current_pos == goal:
                        return current_path
                        
                    # BREAK ngay lập tức khỏi vòng lặp for để di chuyển tới nút này (Tính chất của Simple HC)
                    break
            
            # Nếu đã duyệt qua tất cả hàng xóm mà KHÔNG tìm thấy ô nào có chi phí thấp hơn,
            # thuật toán bị kẹt ở Cực trị cục bộ (Local Optimum) hoặc Cao nguyên (Plateau) -> Dừng và chấp nhận kẹt.
            if not found_better_neighbor:
                break
                
        return current_path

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
