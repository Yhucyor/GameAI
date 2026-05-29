import pygame # Thư viện đồ họa chuyên làm game 2D
from core.game_state import GameState

# Định nghĩa các màu sắc cơ bản sử dụng bảng mã màu RGB (Red, Green, Blue)
COLORS = {
    'background': (30, 30, 30),      # Nền màu xám đen (Gần giống mã HEX #1E1E1E)
    'grid': (70, 70, 70),            # Viền lưới màu xám nhạt hơn một chút
    'wall': (120, 120, 120),         # Màu xám trung tính cho chướng ngại vật/tường
    'jerry': (139, 69, 19),          # Màu nâu (SaddleBrown) tượng trưng cho Chuột
    'cat': (100, 100, 255),          # Màu xanh dương đại diện cho Mèo
    'cheese': (255, 215, 0),         # Màu vàng (Gold) cho Pho mát
    'visited': (150, 150, 255)       # Màu xanh dương nhạt cho các ô mà thuật toán đã loang qua
}

class Renderer:
    """Lớp quản lý việc vẽ hình và xử lý cửa sổ Pygame, không được phép chứa logic AI (mô hình MVC/Strategy)."""
    
    def __init__(self, cell_size=40, grid_size=15):
        pygame.init() # Khởi động các module nội bộ của Pygame
        self.cell_size = cell_size # Kích thước mỗi ô vuông (tính bằng pixel)
        self.grid_size = grid_size # Tổng số ô vuông trên mỗi cạnh (ví dụ 15 ô)
        
        # Tính toán kích thước cửa sổ game tổng thể
        window_width = self.grid_size * self.cell_size
        window_height = self.grid_size * self.cell_size
        
        # Mở cửa sổ hiển thị với kích thước tương ứng
        self.screen = pygame.display.set_mode((window_width, window_height))
        # Cài đặt tiêu đề cửa sổ
        pygame.display.set_caption("Tom & Jerry: AI Escape - Visualizer")

    def draw_state(self, state: GameState, flip=True):
        """Vẽ trạng thái tĩnh hiện tại của lưới lên màn hình (Tường, Jerry, Tom, Pho mát)."""
        # Bước 1: Xóa sạch khung hình cũ bằng cách đổ màu nền đen/xám
        self.screen.fill(COLORS['background'])
        
        # Bước 2: Dùng 2 vòng lặp (hàng r, cột c) duyệt qua toàn bộ lưới để vẽ ô vuông và tường
        for r in range(state.grid_size):
            for c in range(state.grid_size):
                # Tạo một đối tượng hình chữ nhật đại diện cho tọa độ hiển thị của ô này
                rect = pygame.Rect(c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size)
                
                # Nếu tọa độ này nằm trong danh sách tường
                if (r, c) in state.walls:
                    pygame.draw.rect(self.screen, COLORS['wall'], rect) # Vẽ một khối đặc
                else:
                    # Nếu là ô trống, vẽ viền lưới. Số '1' ở cuối chỉ độ dày viền.
                    pygame.draw.rect(self.screen, COLORS['grid'], rect, 1)

        # Bước 3: Vẽ Pho mát (Hình tròn màu vàng)
        # Tính toán tọa độ trung tâm của hình tròn để căn giữa ô
        cheese_center = (
            state.cheese_pos[1] * self.cell_size + self.cell_size // 2,
            state.cheese_pos[0] * self.cell_size + self.cell_size // 2
        )
        # Lệnh vẽ hình tròn, bán kính bằng 1/3 kích thước ô
        pygame.draw.circle(self.screen, COLORS['cheese'], cheese_center, self.cell_size // 3)

        # Bước 4: Vẽ Chuột Jerry (Hình tròn màu nâu)
        jerry_center = (
            state.jerry_pos[1] * self.cell_size + self.cell_size // 2,
            state.jerry_pos[0] * self.cell_size + self.cell_size // 2
        )
        # Bán kính bằng nửa ô, thu nhỏ lại 4 pixel cho gọn
        pygame.draw.circle(self.screen, COLORS['jerry'], jerry_center, self.cell_size // 2 - 4)

        # Bước 5: Vẽ Mèo Tom (Hình tròn màu xanh) - Chỉ vẽ nếu state khai báo vị trí của Mèo
        if hasattr(state, 'tom_pos') and state.tom_pos is not None:
            tom_center = (
                state.tom_pos[1] * self.cell_size + self.cell_size // 2,
                state.tom_pos[0] * self.cell_size + self.cell_size // 2
            )
            pygame.draw.circle(self.screen, COLORS['cat'], tom_center, self.cell_size // 2 - 4)

        # Bước 6: Cập nhật bộ đệm hình ảnh ra mắt người dùng.
        # Tham số flip=False dùng khi Visualizer muốn vẽ thêm màu loang trước khi thực sự lật hình ra.
        if flip:
            pygame.display.flip()
            
    def draw_visited_cells(self, visited_cells: list, flip=True):
        """Chức năng vẽ đè các màu sắc nhạt dần lên các ô đã duyệt qua (hiệu ứng vết dầu loang)."""
        total = len(visited_cells)
        # enumerate giúp lấy cả số thứ tự i và tọa độ (r, c)
        for i, (r, c) in enumerate(visited_cells):
            if (r, c) == visited_cells[-1]: 
                # Riêng ô mới được duyệt nhất (đang quét) thì bôi màu thật nổi
                color = (200, 200, 255)
            else:
                # Tính toán công thức mờ dần (fade): 
                # Ô quét sớm nhất (i=0) -> intensity nhỏ -> màu tối lại hòa vào nền
                # Ô quét gần đây -> intensity cao -> màu sáng hơn
                intensity = 0.3 + 0.7 * (i / max(1, total - 1))
                base_color = COLORS['visited']
                
                # Tính giá trị RGB mới sau khi áp dụng cường độ
                color = (int(base_color[0] * intensity), 
                         int(base_color[1] * intensity), 
                         int(base_color[2] * intensity))
                         
            rect = pygame.Rect(c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size)
            pygame.draw.rect(self.screen, color, rect)
            
        if flip:
            pygame.display.flip()

    def draw_path(self, path: list, flip=True):
        """Vẽ một đường kẻ màu đỏ minh họa con đường di chuyển liên tục từ đầu đến cuối."""
        if not path or len(path) < 2:
            return
            
        points = [] # Danh sách lưu các điểm mốc cần vẽ
        # Chuyển đổi tọa độ mảng (r, c) thành pixel (x, y) trung tâm
        for r, c in path:
            center_x = c * self.cell_size + self.cell_size // 2
            center_y = r * self.cell_size + self.cell_size // 2
            points.append((center_x, center_y))
            
        # Vẽ một đường đa giác (lines) đi qua danh sách điểm (points), màu đỏ, độ dày 4
        pygame.draw.lines(self.screen, (255, 100, 100), False, points, 4)
        
        if flip:
            pygame.display.flip()
        
    def handle_events(self):
        """Lắng nghe tương tác của người dùng. Trả về False nếu họ bấm nút X tắt cửa sổ."""
        for event in pygame.event.get():
            # event.type == pygame.QUIT được kích hoạt khi click dấu X đỏ
            if event.type == pygame.QUIT:
                return False
        return True

    def quit(self):
        """Tắt thư viện đồ họa an toàn và giải phóng RAM"""
        pygame.quit()
