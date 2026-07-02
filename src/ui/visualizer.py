import time
import pygame
import sys
from ui.renderer import Renderer
from ui.sound_manager import SoundManager

# Khai báo một số màu sắc tùy chỉnh bằng mã RGB (Red, Green, Blue)
COLORS = {
    'bg': (10, 8, 20),           # Màu nền (Background): Xanh tím than rất tối (gần như đen)
    'panel': (20, 15, 35),       # Màu bảng điều khiển (Panel): Tím than tối (sáng hơn nền một chút để phân biệt)
    'text': (245, 245, 250),     # Màu chữ chính (Text): Trắng ngà (sáng rõ nhưng không chói mắt)
    'text_dim': (130, 125, 150), # Màu chữ phụ (Text Dim): Xám pha tím (dùng cho đường viền hoặc thông tin mờ)
    'title': (0, 229, 255),      # Màu tiêu đề (Title): Xanh ngọc neon (Cyan) cực kỳ nổi bật
    'title_glow': (0, 150, 200), # Màu đổ bóng (Title Glow): Xanh dương sậm (dùng tạo hiệu ứng tỏa sáng cho tiêu đề)
}

class Visualizer:
    """
    Lớp điều phối Animation: Chuyên dùng để 'quay chậm' quá trình thuật toán AI tìm đường.
    Nhờ lớp này, bạn mới có thể nhìn thấy AI lan tỏa từng ô (màu xanh) trên bản đồ 
    chứ không phải bụp một phát ra kết quả luôn.
    """
    
    def __init__(self, renderer: Renderer):
        self.renderer = renderer
        self.sound_manager = SoundManager.get_instance()
        # Chuẩn bị font chữ để viết các hướng dẫn lên màn hình
        self.font_info = pygame.font.SysFont("Courier New", 16, bold=True)
        
    def animate_search(self, state, visited_log: list, path: list, algo_name: str, success: bool, clock, auto_close=False, time_ms: float = 0.0, history_states=None, algo_group: str = ""):
        """
        Hàm cốt lõi để chạy hiệu ứng (animation) dò đường.
        - visited_log: Danh sách TẤT CẢ các ô mà AI đã quét qua (do thuật toán trả về ngay lập tức).
        - path: Đường đi ngắn nhất tìm được (nếu thành công).
        - time_ms: Thời gian thực tế cực ngắn mà thuật toán đã dùng để giải bài toán (để in ra thống kê).
        """
        # Tốc độ mặc định của hiệu ứng (càng nhỏ càng nhanh). 0.05 nghĩa là dừng 0.05 giây giữa mỗi khung hình.
        speed = 0.05
        # Danh sách chứa các ô 'đã được vẽ' lên màn hình (sẽ tăng dần lên cho đến khi bằng visited_log)
        drawn_visited = []
        is_running = True
        # idx là con trỏ chỉ vị trí hiện tại trong mảng visited_log đang được lấy ra để vẽ
        idx = 0
        
        # Trạng thái ban đầu là đang quét (SCANNING)
        status = "SCANNING"
        sound_triggered = False
        
        # Bộ đếm khung hình để tạo khoảng trễ (delay) khi hiệu ứng chạy xong trước khi tự động thoát ra
        finished_frames = 0
        max_finished_frames = 60  # 60 khung hình = 2 giây (do game chạy ở 30 FPS)
        
        # Nếu có truyền vào lịch sử các bước đi (dành riêng cho các thuật toán khó có cả trạng thái thay đổi)
        if history_states:
            max_finished_frames = len(history_states) * 6 + 30 # Chờ hết animation + 1 giây

        # Vòng lặp chính của hiệu ứng (Chiếm quyền điều khiển hoàn toàn khỏi vòng lặp game gốc)
        while is_running:
            # --- KIỂM SOÁT TỐC ĐỘ VÀ ÂM THANH ---
            # Ngăn lỗi chia cho 0 khi tốc độ speed được người dùng chỉnh quá nhỏ
            safe_speed = max(0.001, speed)
            # Tính toán tần suất phát ra tiếng "bíp" (scan). Chạy càng nhanh thì bíp càng thưa lại để đỡ ồn.
            sound_throttle = max(1, int(0.08 / safe_speed))
            
            # --- XỬ LÝ SỰ KIỆN TỪ BÀN PHÍM ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        is_running = False # Phím ESC: Tắt ngang hiệu ứng
                    elif event.key == pygame.K_UP:
                        speed = max(0.005, speed - 0.01) # Mũi tên Lên: Tăng tốc độ vẽ (giảm độ trễ)
                    elif event.key == pygame.K_DOWN:
                        speed = speed + 0.01 # Mũi tên Xuống: Giảm tốc độ vẽ
                    elif event.key == pygame.K_SPACE:
                        speed = 0.0 # Phím Space: Chạy tốc độ tối đa (gần như không trễ)
                    elif event.key == pygame.K_s:
                        # Phím S (Skip): Bỏ qua hiệu ứng lan tỏa, nhảy ngay tới kết quả vẽ cuối cùng
                        idx = len(visited_log)
                        status = "FINISHED" if success else "STUCK"
                        finished_frames = max_finished_frames  # Bỏ qua luôn thời gian chờ 2s cuối

            # --- CẬP NHẬT LOGIC ANIMATION ---
            if status == "SCANNING":
                # Nếu vẫn còn ô chưa vẽ trong visited_log
                if idx < len(visited_log):
                    pos = visited_log[idx]
                    drawn_visited.append(pos) # Nhét ô đó vào mảng vẽ
                    
                    # Phát âm thanh bíp bíp tùy theo tốc độ
                    if speed > 0 and idx % sound_throttle == 0:
                        self.sound_manager.play_sfx("scan", volume=0.1)
                        
                    idx += 1 # Chuyển sang ô tiếp theo
                else:
                    # Nếu đã lấy hết ô ra vẽ, chuyển trạng thái sang hoàn thành hoặc kẹt (bế tắc)
                    status = "FINISHED" if success else "STUCK"

            # --- VẼ HÌNH LÊN MÀN HÌNH ---
            # 1. Vẽ nền map và các ô đã thăm (visited cells)
            current_draw_state = state
            # Xử lý hiệu ứng đặc biệt nếu thuật toán có lưu lại mảng trạng thái (history_states)
            if history_states and status in ["FINISHED", "STUCK"]:
                frame_idx = finished_frames // 6  # Cứ 6 khung hình (0.2s) thì đổi ảnh 1 lần
                if frame_idx >= len(history_states):
                    frame_idx = len(history_states) - 1
                current_draw_state = history_states[frame_idx]
            
            # Gọi renderer để vẽ khung cảnh game
            self.renderer.draw_state(current_draw_state, flip=False)
            # Gọi renderer để vẽ các ô sáng lan tỏa (hiệu ứng những nơi AI đã đi qua)
            self.renderer.draw_visited_cells(drawn_visited, flip=False)
            
            # 2. Vẽ đường đi cuối cùng nếu đã hoàn thành quét
            if status in ["FINISHED", "STUCK"]:
                if success and path:
                    # Vẽ đường nối nét liền màu nổi bật
                    self.renderer.draw_path(path, flip=False)
                    # Phát tiếng ting ting thành công (chỉ phát 1 lần nhờ cờ sound_triggered)
                    if not sound_triggered:
                        self.sound_manager.play_sfx("success", volume=0.5)
                        sound_triggered = True
                else:
                    # Phát tiếng è è báo thất bại (ngõ cụt)
                    if not sound_triggered:
                        self.sound_manager.play_sfx("fail", volume=0.5)
                        sound_triggered = True
                
                # Tính năng tự động đóng cửa sổ animation sau khi chạy xong
                if auto_close:
                    finished_frames += 1
                    # Đợi đủ 60 frame (2 giây) rồi tự thoát vòng lặp
                    if finished_frames >= max_finished_frames:
                        is_running = False

            # 3. Cập nhật Bảng Thống Kê (AI Stats) nằm ở cột bên trái màn hình
            self.renderer.selected_algorithm = algo_name
            self.renderer.ai_stats = {
                # Số ô đã quét hiện tại / Tổng số ô thực tế AI đã mở
                'nodes_visited': len(drawn_visited) if status == "SCANNING" else len(visited_log),
                'nodes_visited_str': f"{len(drawn_visited)} / {len(visited_log)}",
                'path_length': len(path) if success else 0,
                'path_length_str': f"{len(path)} / {len(path)}" if status in ["FINISHED", "STUCK"] and success else f"0 / {len(path) if path else 0}",
                # Chuyển đổi mili-giây sang giây để dễ đọc
                'time_taken': time_ms / 1000.0,
                'success': success,
                'status': status,
                'group': algo_group
            }
            
            # 4. Vẽ thanh Hướng dẫn phím bấm ở góc dưới màn hình
            ox = self.renderer.left_panel_width
            instr_w = self.renderer.window_width - self.renderer.left_panel_width - 20
            instr_rect = pygame.Rect(ox + 10, self.renderer.window_height - 40, instr_w, 30)
            
            # Tạo một bề mặt (Surface) có khả năng làm mờ trong suốt (Alpha)
            instr_surf = pygame.Surface((instr_rect.width, instr_rect.height), pygame.SRCALPHA)
            instr_surf.fill((20, 18, 32, 210)) # Màu nền đen hơi trong suốt
            self.renderer.screen.blit(instr_surf, instr_rect.topleft)
            # Vẽ đường viền bao quanh thanh hướng dẫn
            pygame.draw.rect(self.renderer.screen, COLORS['text_dim'], instr_rect, 1, border_radius=5)
            
            # Viết chữ hướng dẫn lên thanh
            hint_str = "UP/DOWN: Tốc độ | SPACE: Tối đa | S: Bỏ qua (Skip) | ESC: Thoát"
            hint_surf = self.font_info.render(hint_str, True, COLORS['text'])
            self.renderer.screen.blit(hint_surf, hint_surf.get_rect(center=instr_rect.center))
            
            # 5. Yêu cầu Renderer vẽ lại Cột điều khiển bên trái (Left Panel)
            self.renderer.available_algos = ["Thuật toán Benchmark"]
            self.renderer.draw_left_panel(state, is_benchmark=True)

            # --- ĐẨY HÌNH ẢNH LÊN MÀN HÌNH ---
            # Sau khi vẽ xong tất cả mọi thứ ở trong bộ nhớ máy tính, 
            # hàm này sẽ tung (flip) bức tranh đó ra màn hình thực tế cho người chơi thấy
            pygame.display.flip()
            
            # --- ĐIỀU CHỈNH TỐC ĐỘ VÒNG LẶP ---
            # Nếu đang ở tốc độ chậm (speed > 0) thì dùng time.sleep để ép chương trình nghỉ ngơi một chút
            if status == "SCANNING" and speed > 0:
                time.sleep(speed)
            # Nếu không (đang chạy cực nhanh hoặc đã quét xong) thì giới hạn vòng lặp ở mức 30 khung hình/giây
            else:
                clock.tick(30)
