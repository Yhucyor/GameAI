import heapq # Dùng Hàng đợi ưu tiên để lấy ô có chi phí tích lũy g(n) nhỏ nhất
from agents.base_agent import BaseAgent
from core.action import Action

class UCSAgent(BaseAgent):
    """Đại diện cho Thuật toán Tìm kiếm Chi phí Đồng nhất UCS (Uniform Cost Search)."""
    
    def __init__(self):
        # Khởi tạo danh sách ghi nhật ký duyệt ô phục vụ cho Visualizer vẽ hoạt ảnh
        self._visited_log = []

    def get_action(self, state):
        """Hàm chính được Engine gọi để lấy nước đi tiếp theo của Chuột."""
        self._visited_log = [] # Làm mới nhật ký trước mỗi lần tìm kiếm
        
        # Tìm đường đi bằng thuật toán UCS
        path = self._ucs(state)
        
        # Nếu không có đường đi hoặc đã ở Đích, đứng yên
        if not path or len(path) < 2:
            return Action.STAY
            
        # Lấy ô tiếp theo trên lộ trình tìm được
        next_pos = path[1]
        return self._pos_to_action(state.jerry_pos, next_pos)

    def _ucs(self, state):
        """Hàm xử lý duyệt đồ thị core của thuật toán UCS bám sát logic code của bạn."""
        start = state.jerry_pos
        goal  = state.cheese_pos
        
        # Biến đếm counter giúp heapq không so sánh trực tiếp mảng path khi trùng chi phí
        counter = 0
        
        # frontier lưu dạng Heap chứa các tuple: (chi_phí_g, counter, mảng_đường_đi)
        # Khởi đầu tại vị trí xuất phát với chi phí g = 0
        frontier = []
        heapq.heappush(frontier, (0, counter, [start]))
        
        # tập reached lưu chi phí thấp nhất từng tìm thấy tới mỗi ô: { tọa_độ: chi_phí_g }
        reached = {start: 0}

        while frontier:
            # Lấy ô có chi phí g thấp nhất ra khỏi hàng đợi ưu tiên
            g_cost, _, path = heapq.heappop(frontier)
            current = path[-1]

            if g_cost > reached.get(current, float('inf')):
                continue
            
            # Ghi nhận ô vừa được bốc ra xét vào nhật ký
            self._visited_log.append(current)

            # if node.isGoal(): -> Trả về kết quả đường đi thành công
            if current == goal:
                return path
                
            # Duyệt qua các ô kề cạnh (node.expand())
            for neighbor in state.get_neighbors(current):
                # Bỏ qua ô nếu có Mèo (Né vật cản động)
                if hasattr(state, 'cat_pos') and neighbor == state.cat_pos:
                    continue
                    
                new_cost = g_cost + state.get_cost(neighbor)
                
                # Kiểm tra điều kiện tối ưu chi phí
                if neighbor not in reached or new_cost < reached[neighbor]:
                    reached[neighbor] = new_cost
                    counter += 1
                    # Đẩy ô kề kèm lộ trình mới vào hàng đợi ưu tiên
                    heapq.heappush(frontier, (new_cost, counter, path + [neighbor]))
                    
        return [] # Trả về mảng rỗng nếu thất bại không tìm thấy đường

    def _pos_to_action(self, pos, next_pos):
        """Dịch tọa độ chênh lệch thành hướng di chuyển Action Enum."""
        dr, dc = next_pos[0] - pos[0], next_pos[1] - pos[1]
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
