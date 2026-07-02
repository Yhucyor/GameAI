# =====================================================================================
# FILE: app_controller.py
# MÔ TẢ: Bộ điều khiển trung tâm (Controller) của game Tom & Jerry AI Escape.
#         Quản lý toàn bộ luồng: Menu → Chọn Map → Chơi thủ công → AI tìm đường → Chuyển màn.
# =====================================================================================

# ─── IMPORT CÁC THƯ VIỆN ────────────────────────────────────────────────────────
import pygame              # Thư viện game 2D: vẽ đồ họa, xử lý âm thanh, bàn phím, chuột
import sys                 # Module hệ thống Python — dùng sys.exit() để thoát chương trình hoàn toàn
import os                  # Module hệ điều hành — ghép đường dẫn (os.path.join), kiểm tra file tồn tại
import time                # Module đo thời gian — dự phòng cho tính năng tính thời gian thực thi
import random              # Module số ngẫu nhiên — dùng cho hiệu ứng UI hoặc tính năng ngẫu nhiên
import math                # Module toán học — cung cấp sin, cos, sqrt cho tính toán hoạt ảnh
import glob                # Module tìm kiếm file theo mẫu — ví dụ: tìm tất cả file *.json

# ─── IMPORT CÁC MODULE NỘI BỘ CỦA PROJECT ──────────────────────────────────────
from core.game_engine import GameEngine     # "Động cơ logic" — đọc map JSON, xử lý step(action), di chuyển kẻ thù
from ui.renderer import Renderer           # "Họa sĩ" — vẽ lưới ô, tường, nhân vật, phô mai, HUD lên Pygame
from ui.sound_manager import SoundManager  # Quản lý âm thanh (Singleton) — nhạc nền, hiệu ứng scan/success/fail
from core.ai_evaluator import AIEvaluator  # "Giám khảo AI" — chạy thuật toán tìm đường, trả kết quả tốt nhất
from core.action import Action             # Enum hành động: UP, DOWN, LEFT, RIGHT, STAY, JUMP, JUMP_LEFT, JUMP_RIGHT
from paths import ASSETS_DIR, MAP_LEVELS_DIR, PROJECT_ROOT  # Đường dẫn thư mục: assets, maps, project root
MAPS_DIR = str(MAP_LEVELS_DIR)             # Chuyển đường dẫn thư mục bản đồ sang string để dùng os.path.join
from ui.menu_renderer import MenuRenderer  # Chuyên vẽ giao diện Menu chính & màn hình chọn bản đồ

# ─── BẢNG MÀU TOÀN CỤC — Phong cách Synthwave / Neon ───────────────────────────
# Mỗi key = vai trò màu sắc, value = tuple (R, G, B) từ 0-255
COLORS = {
    'bg': (10, 8, 20),              # Nền chính: tối sâu tím-đen kiểu Synthwave
    'panel': (20, 15, 35),          # Nền panel thông tin: tím than đậm
    'text': (245, 245, 250),        # Chữ chính: trắng sáng, dễ đọc trên nền tối
    'text_dim': (130, 125, 150),    # Chữ phụ/mờ: xám tím, dùng cho thông tin thứ yếu
    'title': (0, 229, 255),         # Tiêu đề: Cyan neon sáng rực (phát sáng)
    'title_glow': (0, 150, 200),    # Hiệu ứng glow tiêu đề: Cyan nhạt hơn, làm bóng mờ
    'btn_normal': (35, 30, 55),     # Nút bấm mặc định: tím than, hòa lẫn nền
    'btn_hover': (255, 64, 129),    # Nút khi rê chuột qua (hover): Hồng neon (Magenta)
    'btn_active': (0, 229, 255),    # Nút đang chọn/kích hoạt: Cyan neon
    'play_btn': (255, 64, 129),     # Nút Play chính: Hồng neon nổi bật
    'play_hover': (255, 110, 165),  # Nút Play khi hover: Hồng nhạt hơn (sáng lên)
    'disabled': (20, 20, 25)        # Nút bị vô hiệu hóa: gần đen, không thể click
}


# ═════════════════════════════════════════════════════════════════════════════════
# CLASS AppController — BỘ NÃO TRUNG TÂM CỦA GAME
# ═════════════════════════════════════════════════════════════════════════════════
# Vai trò trong mô hình MVC (Model-View-Controller):
#   • Model      = GameState + GameEngine (dữ liệu + logic game)
#   • View       = Renderer + MenuRenderer (hiển thị đồ họa)
#   • Controller = AppController (CHÍNH LÀ CLASS NÀY — điều phối tất cả)
#
# Hoạt động như State Machine với 4 trạng thái:
#   MAIN_MENU      → Hiển thị menu chính (Play, Map Select, Exit)
#   MAP_SELECT     → Hiển thị lưới 6 ô chọn bản đồ (Level 1-6)
#   PLAYING_MANUAL → Người chơi điều khiển Jerry bằng bàn phím
#   PLAYING_AI     → AI đang tìm đường và hiển thị animation (chế độ cũ)
# ═════════════════════════════════════════════════════════════════════════════════
class AppController:
    """
    AppController - Bộ điều khiển trung tâm (Controller) của toàn bộ ứng dụng Game.
    
    Lớp này đóng vai trò điều phối trong mô hình MVC, chịu trách nhiệm:
    - Khởi tạo và quản lý cửa sổ hiển thị chính (Pygame Window).
    - Quản lý các luồng trạng thái (State Machine): MAIN_MENU, MAP_SELECT, PLAYING_MANUAL, PLAYING_AI.
    - Lắng nghe các tương tác của người chơi (chuột, phím tắt) và điều hướng.
    - Gọi GameEngine để chạy logic và Renderer để cập nhật hình ảnh.
    """
    
    @staticmethod
    def _center_window():
        """Đặt cửa sổ ở giữa màn hình — phải gọi TRƯỚC pygame.init() mới có hiệu lực"""
        os.environ['SDL_VIDEO_CENTERED'] = '1'  # Biến môi trường SDL: '1' = căn giữa cửa sổ
    
    def __init__(self):
        """Hàm khởi tạo — chạy khi tạo đối tượng AppController(). Thiết lập mọi thứ cần thiết."""
        
        # ── Bước 0: Căn giữa cửa sổ TRƯỚC KHI khởi tạo Pygame ──
        self._center_window()  # Đặt biến môi trường SDL_VIDEO_CENTERED = '1'
        
        # ── Bước 1: Khởi tạo Pygame ──
        pygame.init()          # Khởi tạo TẤT CẢ module Pygame (video, audio, font, timer...)
        pygame.font.init()     # Khởi tạo riêng module font (gọi thêm cho an toàn — defensive programming)
        
        # ── Bước 2: Tạo cửa sổ hiển thị ──
        self.width, self.height = 800, 600  # Kích thước cửa sổ menu mặc định: 800×600 pixel
        self.screen = pygame.display.set_mode((self.width, self.height))  # Tạo cửa sổ Pygame → trả về Surface chính (canvas vẽ)
        pygame.display.set_caption("Tom & Jerry: AI Escape - Pixel Art")  # Đặt tiêu đề trên thanh tiêu đề cửa sổ
        
        # ── Bước 3: Tạo các font chữ (kiểu Pixel Art dùng Courier New) ──
        self.font_title = pygame.font.SysFont("Courier New", 70, bold=True)  # Font tiêu đề lớn, cỡ 70 — dùng cho "TOM & JERRY"
        self.font_btn = pygame.font.SysFont("Courier New", 28, bold=True)    # Font nút bấm, cỡ 28 — dùng cho "PLAY", "EXIT"
        self.font_info = pygame.font.SysFont("Courier New", 18, bold=True)   # Font thông tin, cỡ 18 — dùng cho stats, thông báo nhỏ
        
        # ── Bước 4: Thiết lập trạng thái ban đầu ──
        self.state = "MAIN_MENU"   # Trạng thái khởi động = menu chính. Khi chạy run(), game hiển thị menu trước.
        self.selected_level = 1    # Level mặc định = 4. Bấm Play mà chưa đổi map → vào Level 4.
        
        # ── Bước 5: Biến lưu trữ kết quả AI (dùng cho chế độ Auto-Follow F4) ──
        self.ai_path = None            # Đường đi AI tìm được: [(row,col), ...]. None = chưa có.
        self.ai_actions = []           # Danh sách Action cụ thể (dùng cho Level 4 có trọng lực): [Action.JUMP, ...]
        self.auto_follow_enabled = False  # Cờ bật/tắt chế độ "Tự động đi theo AI" (F4). True = Jerry tự di chuyển.
        self.auto_follow_index = 0     # Con trỏ: Jerry đang ở bước thứ mấy trong ai_path
        self.auto_action_index = 0     # Con trỏ: tương tự nhưng cho ai_actions (Level 4)
        self.ai_anim = None            # Dictionary chứa trạng thái animation AI. None = không có animation đang chạy.
        
        # ── Bước 6: Bảng thuật toán AI cho từng Level ──
        # Mỗi level có 3 thuật toán thuộc cùng 1 nhóm AI:
        self.level_algos = {
            1: ["BFS", "DFS", "UCS"],                    # Nhóm 1: Tìm kiếm Không thông tin (Uninformed Search)
            2: ["Greedy Best-First", "A*", "IDA*"],      # Nhóm 2: Tìm kiếm Có thông tin (Informed Search — dùng heuristic)
            3: ["Hill Climbing", "Simulated Annealing", "Local Beam Search"],  # Nhóm 3: Tìm kiếm Cục bộ (Local Search)
            4: ["Partial Observation", "No Observation", "AND-OR Search"],     # Nhóm 4: Môi trường Không chắc chắn
            5: ["Backtracking", "Forward Checking", "AC-3"],                   # Nhóm 5: Thỏa mãn Ràng buộc (CSP)
            6: ["Minimax", "Alpha-Beta", "Expectimax"]   # Nhóm 6: Tìm kiếm Đối kháng (Adversarial Search)
        }
        
        # ── Bước 7: Khởi tạo hệ thống âm thanh ──
        self.sound_manager = SoundManager.get_instance()  # Lấy Singleton: chỉ có 1 instance quản lý âm thanh toàn app
        self.sound_manager.load_sfx("scan", "scan.wav")       # Nạp hiệu ứng "scan" — tiếng bíp khi AI quét từng ô
        self.sound_manager.load_sfx("success", "success.wav") # Nạp hiệu ứng "success" — tiếng khi AI tìm thấy đường / Jerry thắng
        self.sound_manager.load_sfx("fail", "fail.wav")       # Nạp hiệu ứng "fail" — tiếng khi AI thất bại / Jerry thua
        
        # ── Bước 8: GameEngine & Renderer (chưa tạo — đợi đến khi bấm Play) ──
        self.engine = None    # GameEngine: chưa tạo vì cần biết file map nào trước
        self.renderer = None  # Renderer: cũng chưa tạo, phụ thuộc vào grid_size từ Engine
        
        # ── Bước 9: Thuật toán AI đang được chọn ──
        self.selected_algo_index = 0     # Index trong danh sách level_algos[level]. 0 = thuật toán đầu tiên.
        self.selected_algo_name = None   # Tên thuật toán đang chọn (string). None = chưa vào game.

        # ── Bước 10: Đường dẫn dự án ──
        self.project_root = str(PROJECT_ROOT)  # Đường dẫn gốc dự án (string)
        self.assets_dir = str(ASSETS_DIR)      # Đường dẫn thư mục assets (string)
        self.menu_renderer = MenuRenderer(self.screen, self.width, self.height, self.assets_dir)
        # → Tạo MenuRenderer — chuyên vẽ giao diện menu. Truyền: canvas vẽ, kích thước, đường dẫn assets.
        
        # ── Bước 11: Phát nhạc nền menu ──
        self.sound_manager.play_music("bgm_menu.mp3", loops=-1, volume=0.3)
        # → loops=-1: lặp vô hạn. volume=0.3: âm lượng 30% (nhẹ nhàng).
        
        # ── Bước 12: Tạo hitbox (Rect) cho các nút bấm trên menu ──
        btn_w, btn_h = 240, 50      # Kích thước mỗi nút: 240px rộng × 50px cao
        start_x, start_y = 50, 250  # Vị trí góc trên-trái của nút đầu tiên
        spacing = 70                # Khoảng cách dọc giữa các nút: 70px (nút 50 + trống 20)
        self.btn_play_rect = pygame.Rect(start_x, start_y, btn_w, btn_h)             # Hitbox nút "PLAY"
        self.btn_map_rect = pygame.Rect(start_x, start_y + spacing, btn_w, btn_h)    # Hitbox nút "MAP SELECT" (dưới Play)
        self.btn_exit_rect = pygame.Rect(start_x, start_y + spacing*2, btn_w, btn_h) # Hitbox nút "EXIT" (dưới Map Select)
        
        # ── Bước 13: Tạo lưới 6 ô chọn bản đồ (2 hàng × 3 cột) ──
        self.map_grid_rects = {}        # Từ điển {level_number: Rect}
        grid_w, grid_h = 200, 140       # Mỗi ô chọn map: 200×140 pixel
        gap_x, gap_y = 30, 40           # Khoảng cách giữa các ô: ngang 30px, dọc 40px
        grid_start_x = (self.width - (3*grid_w + 2*gap_x)) // 2  # Căn giữa lưới theo chiều ngang
        # → Tổng rộng = 3×200 + 2×30 = 660px. Thừa = 800-660 = 140. Start = 140/2 = 70px.
        grid_start_y = 180              # Vị trí Y bắt đầu (dưới tiêu đề)
        for i in range(6):              # Duyệt 6 level (0 đến 5)
            row = i // 3                # Hàng: 0,1,2 → hàng 0; 3,4,5 → hàng 1
            col = i % 3                 # Cột: lặp 0, 1, 2
            x = grid_start_x + col * (grid_w + gap_x)  # Tọa độ X từng ô
            y = grid_start_y + row * (grid_h + gap_y)   # Tọa độ Y từng ô
            self.map_grid_rects[i+1] = pygame.Rect(x, y, grid_w, grid_h)  # Lưu Rect cho level (1-6)
            
        self.btn_back_rect = pygame.Rect(30, 30, 120, 40)  # Nút "← Back" ở góc trên trái màn chọn map

        # ── Bước 14: Font bổ sung ──
        self.font_subtitle = pygame.font.SysFont("Courier New", 24, bold=True)  # Font phụ đề cỡ 24 — thông báo trên game
        self.font_info = pygame.font.SysFont("Courier New", 16, bold=True)      # Font info cỡ 16 (ghi đè font cỡ 18 ở trên)

    # ═════════════════════════════════════════════════════════════════════════════
    # HÀM RUN() — VÒNG LẶP CHÍNH CỦA TOÀN BỘ ỨNG DỤNG
    # ═════════════════════════════════════════════════════════════════════════════
    def run(self):
        """Khởi động vòng lặp game vô hạn. Mọi thứ xuất phát từ đây."""
        clock = pygame.time.Clock()  # Tạo đối tượng Clock để kiểm soát FPS (clock.tick(60) = max 60 FPS)
        
        while True:  # Vòng lặp vô hạn — mỗi lần lặp = 1 frame. Thoát bằng sys.exit().
            
            # ═══════════════════════════════════════════════════════
            # TRẠNG THÁI 1: MAIN_MENU — Màn hình menu chính
            # ═══════════════════════════════════════════════════════
            if self.state == "MAIN_MENU":
                mouse_pos = pygame.mouse.get_pos()  # Lấy vị trí chuột hiện tại (x, y) — dùng cho hiệu ứng hover
                
                for event in pygame.event.get():  # Duyệt TẤT CẢ sự kiện Pygame đang chờ xử lý (event queue)
                    if event.type == pygame.QUIT:     # Người dùng bấm nút X (đóng cửa sổ)
                        pygame.quit()                 # Giải phóng tài nguyên Pygame
                        sys.exit()                    # Kết thúc chương trình hoàn toàn
                    elif event.type == pygame.MOUSEBUTTONDOWN:  # Có sự kiện click chuột
                        if event.button == 1:                    # Chỉ xử lý nút chuột TRÁI (1)
                            if self.btn_play_rect.collidepoint(event.pos):    # Click vào nút Play?
                                self.start_game()                              # → Bắt đầu chơi game
                            elif self.btn_map_rect.collidepoint(event.pos):   # Click vào nút Map Select?
                                self.state = "MAP_SELECT"                      # → Chuyển sang màn chọn bản đồ
                            elif self.btn_exit_rect.collidepoint(event.pos):  # Click vào nút Exit?
                                pygame.quit()                                  # → Thoát game
                                sys.exit()
                
                # Vẽ lại menu chính (truyền vị trí chuột để highlight nút đang hover)
                self.menu_renderer.draw_main_menu(mouse_pos, self.btn_play_rect, self.btn_map_rect, self.btn_exit_rect)
                clock.tick(60)  # Giới hạn 60 FPS cho menu — mượt và không tốn CPU
                
            # ═══════════════════════════════════════════════════════
            # TRẠNG THÁI 2: MAP_SELECT — Màn hình chọn bản đồ
            # ═══════════════════════════════════════════════════════
            elif self.state == "MAP_SELECT":
                mouse_pos = pygame.mouse.get_pos()  # Lấy vị trí chuột
                
                for event in pygame.event.get():  # Duyệt hàng đợi sự kiện
                    if event.type == pygame.QUIT:          # Đóng cửa sổ
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.KEYDOWN:     # Bấm phím
                        if event.key == pygame.K_ESCAPE:   # ESC → quay lại menu chính
                            self.state = "MAIN_MENU"
                    elif event.type == pygame.MOUSEBUTTONDOWN:  # Click chuột
                        if event.button == 1:                    # Chuột trái
                            if self.btn_back_rect.collidepoint(event.pos):  # Click nút "← Back"
                                self.state = "MAIN_MENU"                    # → Về menu chính
                            else:
                                # Duyệt 6 ô chọn level — kiểm tra click vào ô nào
                                for lvl, rect in self.map_grid_rects.items():
                                    if rect.collidepoint(event.pos):    # Click vào ô level này?
                                        self.selected_level = lvl       # → Lưu level đã chọn
                                        self.state = "MAIN_MENU"        # → Quay về menu (sẵn sàng bấm Play)
                
                # Vẽ màn hình chọn bản đồ (highlight ô đang chọn)
                self.menu_renderer.draw_map_select(mouse_pos, self.btn_back_rect, self.map_grid_rects, self.selected_level)
                clock.tick(60)  # 60 FPS
                
            # ═══════════════════════════════════════════════════════
            # TRẠNG THÁI 3: PLAYING_MANUAL — Đang chơi (điều khiển thủ công)
            # ═══════════════════════════════════════════════════════
            elif self.state == "PLAYING_MANUAL":
                self.run_manual_game_loop(clock)  # Gọi vòng lặp game chính (hàm dài nhất trong file)
                
            # ═══════════════════════════════════════════════════════
            # TRẠNG THÁI 4: PLAYING_AI — AI đang chạy và hiển thị animation (chế độ cũ)
            # ═══════════════════════════════════════════════════════
            elif self.state == "PLAYING_AI":
                self.run_ai_visualization_loop(clock)  # Gọi hàm AI animation (legacy)

    # ═════════════════════════════════════════════════════════════════════════════
    # HÀM START_GAME() — KHỞI TẠO MỌI THỨ KHI BẤM NÚT "PLAY"
    # ═════════════════════════════════════════════════════════════════════════════
    def start_game(self):
        """Khởi tạo Engine, Renderer, load assets, rồi chuyển sang trạng thái PLAYING_MANUAL."""
        
        # ── Bước 1: Xác định file bản đồ ──
        map_path = os.path.join(MAPS_DIR, f"level_{self.selected_level}.json")
        # → Ghép đường dẫn đầy đủ. Ví dụ: "assets/maps/levels/level_4.json"
        
        if not os.path.exists(map_path):       # Kiểm tra file map có tồn tại không
            print(f"Không tìm thấy file map: {map_path}")  # In cảnh báo
            return                              # Hủy — không crash game, quay về menu
        
        # ── Bước 2: Chuẩn bị Loading Screen ──
        start_time = pygame.time.get_ticks()    # Ghi mốc thời gian bắt đầu (ms)
        min_loading_time = 1500                 # Thời gian loading TỐI THIỂU = 1.5 giây (để người chơi thấy animation)
        
        # ── Bước 3: Hiển thị loading + Tải từng thành phần ──
        self._show_loading_screen()             # Vẽ "Loading Level X..."
        pygame.time.wait(100)                   # Tạm dừng 100ms cho Pygame kịp render
        
        # 3a. Tạo GameEngine — đọc file JSON, tạo GameState ban đầu (BƯỚC NẶNG NHẤT)
        self.engine = GameEngine(map_path)
        self._show_loading_screen()             # Cập nhật animation loading
        pygame.time.wait(100)
        
        # 3b. Tạo Renderer — khởi tạo "họa sĩ" vẽ game
        self.renderer = Renderer(grid_size=self.engine.state.grid_size)
        # → grid_size: kích thước lưới ô (ví dụ: 15 = lưới 15×15). Renderer tự tính kích thước cửa sổ.
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # 3c. Nạp tài nguyên hình ảnh riêng cho level (sprite, background, tile)
        self.renderer.load_level_assets(self.selected_level)
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # 3d. Đọc lại file JSON để lấy thông tin tile grid (ô nào vẽ gạch nào)
        self.renderer.load_tile_grid_from_map(map_path)
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # ── Bước 4: Đảm bảo loading hiển thị đủ 1.5 giây ──
        elapsed = pygame.time.get_ticks() - start_time  # Thời gian đã trôi
        if elapsed < min_loading_time:                   # Nếu tải xong quá nhanh
            remaining = min_loading_time - elapsed       # Còn thiếu bao nhiêu ms
            end_time = pygame.time.get_ticks() + remaining
            while pygame.time.get_ticks() < end_time:    # Tiếp tục vẽ animation loading
                self._show_loading_screen()
                pygame.time.wait(50)                     # Mỗi 50ms vẽ 1 lần (≈20 FPS)
        
        # ── Bước 5: Chuyển nhạc nền ──
        self.sound_manager.play_music("bgm_chase.mp3", loops=-1, volume=0.25)
        # → Đổi từ nhạc menu sang nhạc "chase" (rượt đuổi kịch tính). Lặp vô hạn, volume 25%.
        
        # ── Bước 6: Reset tất cả trạng thái AI từ lần chơi trước ──
        self.ai_path = None                # Xóa đường đi AI cũ
        self.ai_actions = []               # Xóa danh sách actions cũ
        self.ai_anim = None                # Xóa animation cũ
        self.auto_follow_enabled = False   # Tắt chế độ tự động
        self.auto_action_index = 0         # Reset con trỏ action
        if self.renderer:
            self.renderer.set_auto_mode_status("")  # Xóa hiển thị "[AUTO: ON]" trên giao diện
        
        # ── Bước 7: Cập nhật thuật toán AI cho level mới ──
        self._update_algorithm_for_level(self.selected_level)
        
        # ── Bước 8: Chuyển trạng thái → Bắt đầu chơi! ──
        self.state = "PLAYING_MANUAL"  # Vào vòng lặp run_manual_game_loop()
    
    # ─────────────────────────────────────────────────────────────────────────────
    # HÀM _UPDATE_ALGORITHM_FOR_LEVEL() — Cập nhật thuật toán mặc định khi đổi level
    # ─────────────────────────────────────────────────────────────────────────────
    def _update_algorithm_for_level(self, level):
        """Cập nhật danh sách thuật toán và chọn thuật toán mặc định cho level."""
        algos = self.level_algos.get(level, [])    # Lấy danh sách thuật toán. Ví dụ: level 1 → ["BFS", "DFS", "UCS"]
        self.selected_algo_index = 0               # Reset index về 0 (chọn thuật toán đầu tiên)
        self.selected_algo_name = algos[0] if algos else None  # Lấy tên thuật toán đầu tiên (hoặc None nếu rỗng)
        if self.renderer:
            self.renderer.set_available_algorithms(algos)      # Gửi danh sách thuật toán cho Renderer vẽ các nút
            if self.selected_algo_name:
                self.renderer.set_algorithm(self.selected_algo_name)  # Highlight thuật toán đang chọn trên HUD
    
    def _show_loading_screen(self, text="Loading", show_level=True):
        """Hiển thị màn hình chờ (loading screen) đơn giản với hiệu ứng dấu chấm động."""
        # Tô đen toàn bộ màn hình để xóa các frame cũ
        self.screen.fill((0, 0, 0))
        
        # Lấy kích thước thực tế của màn hình (có thể thay đổi nếu cửa sổ bị thu phóng)
        screen_width = self.screen.get_width()
        screen_height = self.screen.get_height()
        
        # Tạo font chữ cơ bản (Arial, cỡ 40) cho dòng chữ Loading
        font = pygame.font.SysFont("Arial", 40, bold=False)
        
        # Tính toán hiệu ứng dấu chấm động: 1 chấm -> 2 chấm -> 3 chấm -> quay lại 1
        # Sử dụng thời gian thực pygame.time.get_ticks() để tự động lặp mỗi 400ms
        dots_count = ((pygame.time.get_ticks() // 400) % 3) + 1
        dots = "." * dots_count
        
        # Xây dựng chuỗi văn bản hiển thị. VD: "Loading Level 4..."
        if show_level and hasattr(self, 'selected_level'):
            display_text = f"Loading Level {self.selected_level}{dots}"
        else:
            display_text = f"{text}{dots}"
        
        # Biến chuỗi văn bản thành một "bức ảnh" (Surface) với màu trắng (255, 255, 255)
        text_surface = font.render(display_text, True, (255, 255, 255))
        
        # Lấy khung chứa (Rect) của text_surface và căn giữa nó trên màn hình
        text_rect = text_surface.get_rect()
        text_rect.centerx = screen_width // 2
        text_rect.centery = screen_height // 2
        
        # Vẽ (blit) bức ảnh văn bản lên màn hình chính tại vị trí đã căn giữa
        self.screen.blit(text_surface, text_rect)
        
        # Cập nhật màn hình để hiển thị thay đổi ngay lập tức
        pygame.display.flip()

    def _show_victory_screen(self):
        """Hiển thị màn hình chúc mừng chiến thắng khi người chơi vượt qua toàn bộ các Level."""
        # Đường dẫn tới ảnh nền chiến thắng (nếu có chuẩn bị sẵn file PNG)
        victory_img_path = os.path.join(ASSETS_DIR, 'ui', 'victory_bg.png')
        if os.path.exists(victory_img_path):
            try:
                # Tải ảnh, chuyển đổi định dạng pixel để tăng tốc độ vẽ (convert), rồi ép kích thước vừa màn hình
                img = pygame.image.load(victory_img_path).convert()
                img = pygame.transform.scale(img, (self.screen.get_width(), self.screen.get_height()))
                self.screen.blit(img, (0, 0)) # Vẽ ảnh lên góc trên-trái (0, 0)
            except Exception as e:
                print(f"Lỗi tải ảnh victory: {e}")
                self.screen.fill((150, 0, 0)) # Fallback nếu lỗi tải ảnh: Tô nền đỏ sậm
        else:
            # Fallback: Nếu không có file ảnh, tự vẽ bằng code (vẽ đồ họa kiểu hoạt hình cổ điển)
            self.screen.fill((150, 0, 0))  # Tô nền màu đỏ sậm
            
            # Lấy tâm màn hình để vẽ các vòng tròn
            cx, cy = self.screen.get_width() // 2, self.screen.get_height() // 2
            
            # Vẽ 5 vòng tròn đồng tâm xen kẽ màu đỏ tươi và đỏ sậm (giống đoạn kết phim Looney Tunes)
            for i in range(5, 0, -1):
                color = (200, 20, 20) if i % 2 == 0 else (150, 0, 0)
                pygame.draw.circle(self.screen, color, (cx, cy), i * 100)
                
            # Khởi tạo các font chữ với kích cỡ lớn nhỏ khác nhau
            font_large = pygame.font.SysFont("Courier New", 60, bold=True)
            font_small = pygame.font.SysFont("Courier New", 30, bold=True)
            
            # --- Vẽ chữ có hiệu ứng đổ bóng (Shadow Text) ---
            # Chữ "CONGRATULATION!"
            text1_bg = font_large.render("CONGRATULATION!", True, (0, 0, 0)) # Bóng đen
            text1 = font_large.render("CONGRATULATION!", True, (255, 215, 0)) # Chữ vàng
            self.screen.blit(text1_bg, text1_bg.get_rect(center=(cx+3, cy - 100+3))) # Vẽ bóng lệch 3px
            self.screen.blit(text1, text1.get_rect(center=(cx, cy - 100))) # Vẽ chữ thật
            
            # Chữ "TOM and JERRY"
            text2_bg = font_large.render("TOM and JERRY", True, (0, 0, 0)) # Bóng đen
            text2 = font_large.render("TOM and JERRY", True, (255, 255, 255)) # Chữ trắng
            self.screen.blit(text2_bg, text2_bg.get_rect(center=(cx+3, cy + 50+3)))
            self.screen.blit(text2, text2.get_rect(center=(cx, cy + 50)))
            
            # Chữ phụ "for you win game"
            text3_bg = font_small.render("for you win game", True, (0, 0, 0))
            text3 = font_small.render("for you win game", True, (255, 255, 255))
            self.screen.blit(text3_bg, text3_bg.get_rect(center=(cx+2, cy + 120+2)))
            self.screen.blit(text3, text3.get_rect(center=(cx, cy + 120)))
            
        # Cập nhật màn hình để hiển thị
        pygame.display.flip()
        
        # Phát âm thanh chiến thắng (success.wav) âm lượng tối đa 1.0
        self.sound_manager.play_sfx("success", volume=1.0)
        
        # Vòng lặp chờ: Đóng băng màn hình và đợi người chơi nhấn phím hoặc click chuột để thoát
        waiting = True
        while waiting:
            for event in pygame.event.get():
                # Nếu người chơi nhấn tắt cửa sổ, ấn phím bất kỳ, hoặc click chuột -> thoát vòng chờ
                if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    waiting = False
        pygame.event.pump()  # Xử lý các event còn tồn đọng để hệ điều hành không báo cửa sổ bị "Not Responding"

    def _draw_ai_stats_panel(self, anim):
        """Vẽ bảng thông số (Stats Panel) đè lên màn hình hiển thị quá trình AI đang chạy.
        Hiển thị số node đã duyệt, trạng thái, và tên thuật toán."""
        
        # 1. Tạo hình chữ nhật đại diện cho khung Panel ở góc trên-trái (10, 10), rộng 360, cao 120
        panel_rect = pygame.Rect(10, 10, 360, 120)
        
        # 2. Tạo một bức vẽ nền (Surface) hỗ trợ kênh alpha (độ trong suốt)
        panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        panel_surf.fill((20, 18, 32, 210)) # Màu nền xám-tím than với độ mờ (alpha) = 210/255
        
        # 3. Đổ lớp nền mờ đó lên màn hình game chính
        self.renderer.screen.blit(panel_surf, panel_rect.topleft)
        
        # 4. Vẽ một khung viền (border) nét liền, màu cyan sáng (title) vòng quanh cái panel, bo góc 5px
        pygame.draw.rect(self.renderer.screen, COLORS['title'], panel_rect, 2, border_radius=5)

        # 5. Khởi tạo các dòng chữ nội dung bên trong Panel
        # - Dòng 1: Tên thuật toán
        algo_surf = self.font_info.render(f"Thuật Toán: {anim['algo_name']}", True, COLORS['title'])
        
        # - Dòng 2: Trạng thái (SCANNING, FINISHED, STUCK) và phối màu tương ứng
        status = anim['status']
        status_color = (100, 255, 100) if status == "FINISHED" else ((255, 64, 129) if status == "STUCK" else (0, 229, 255))
        status_surf = self.font_info.render(f"Trạng Thái: {status}", True, status_color)
        
        # - Dòng 3: Tiến độ quét node (Số node đã vẽ trên hoạt ảnh / Tổng số node thực tế đã sinh)
        nodes_surf = self.font_info.render(f"Ô đã quét: {len(anim['drawn_visited'])} / {len(anim['visited_log'])}", True, COLORS['text'])
        
        # - Dòng 4: Độ dài quãng đường AI tìm được (Chỉ hiển thị con số nếu thành công, ngược lại in N/A)
        path_len_str = str(len(anim['path'])) if anim['success'] and anim['path'] else "N/A"
        path_surf = self.font_info.render(f"Độ dài đường đi: {path_len_str}", True, COLORS['text'])
        
        # 6. Lần lượt vẽ các dòng chữ này lên màn hình, cách nhau theo chiều dọc Y (15 -> 40 -> 65 -> 90)
        self.renderer.screen.blit(algo_surf, (20, 15))
        self.renderer.screen.blit(status_surf, (20, 40))
        self.renderer.screen.blit(nodes_surf, (20, 65))
        self.renderer.screen.blit(path_surf, (20, 90))

    def _is_followable_ai_result(self, result):
        """Kiểm tra xem kết quả AI trả về có thể dùng để chạy chế độ Auto-Follow (F4) được không."""
        path = list(result.path)
        # Nếu AI báo tìm thấy đích và có lộ trình -> Hợp lệ
        if result.success and path:
            return True
        # Nếu là Level 3 (Thuật toán Tìm kiếm Cục bộ - Local Search), AI có thể không tới đích ngay,
        # nhưng vẫn trả về đường đi tốt nhất tạm thời. Do đó, nếu có ít nhất 2 bước đi thì vẫn hợp lệ.
        if self.selected_level != 3 or result.group != "Local Search" or len(path) < 2:
            return False
        # Kiểm tra xem bước đầu tiên của AI có trùng với vị trí hiện tại của Jerry không
        if self.engine is None or path[0] != self.engine.state.jerry_pos:
            return False
        # Đảm bảo bước tiếp theo (path[1]) là một ô kề liền hợp lệ của Jerry
        return path[1] in self.engine.state.get_neighbors(self.engine.state.jerry_pos)

    def _store_ai_result(self, result):
        """Lưu trữ kết quả từ AIEvaluator vào các biến nội bộ của AppController để dùng cho việc hiển thị và Auto-Follow."""
        followable = self._is_followable_ai_result(result)
        # Nếu đường đi hợp lệ, lưu lại mảng lộ trình, nếu không thì gán None
        self.ai_path = list(result.path) if followable else None
        # Lưu trữ mảng Action cụ thể (dành riêng cho Level 4 có nhảy)
        self.ai_actions = list(getattr(result, "actions", ()) or ()) if followable else []
        if followable:
            # Reset lại con trỏ bước đi tự động về vị trí 0
            self.auto_follow_index = 0
            self.auto_action_index = 0
        return followable

    @staticmethod
    def _action_toward(current_pos, target_pos):
        """Hàm trợ giúp: Tính toán hướng di chuyển (Action) để đi từ vị trí hiện tại đến vị trí mục tiêu.
        Ví dụ: Đang ở (1, 1), muốn đi (2, 1) -> Tăng hàng -> Trả về Action.DOWN."""
        row_diff = target_pos[0] - current_pos[0]
        col_diff = target_pos[1] - current_pos[1]
        if row_diff < 0:
            return Action.UP
        if row_diff > 0:
            return Action.DOWN
        if col_diff < 0:
            return Action.LEFT
        if col_diff > 0:
            return Action.RIGHT
        return Action.STAY


    def _recalculate_ai_path_silently(self):
        """Chạy lại thuật toán AI một cách ngầm định (không hiện animation).
        Dùng cho chế độ Auto-Follow ở Level 3 hoặc Level 4 khi Jerry đi sai lệch so với dự tính."""
        algo_name_to_use = self.selected_algo_name
        if not algo_name_to_use:
            algos = self.level_algos.get(self.selected_level, [])
            algo_name_to_use = algos[0] if algos else None

        if not algo_name_to_use:
            return

        # Yêu cầu Evaluator chạy thuật toán
        result = AIEvaluator.run(algo_name_to_use, self.engine.state, self.engine)
        algo_name, path, visited_log, success = result
        followable = self._store_ai_result(result)
        
        # Nếu AI tìm được đường đi mới, cập nhật lại biến hoạt ảnh (ai_anim) để màn hình không bị khựng
        if followable:
            if getattr(self, 'ai_anim', None) and self.ai_anim['active']:
                self.ai_anim['path'] = path
                self.ai_anim['algo_name'] = algo_name
                self.ai_anim['success'] = followable
        else:
            # Nếu chạy ngầm mà vẫn thất bại -> Hủy chế độ Auto-Follow
            if getattr(self, 'auto_follow_enabled', False):
                self.auto_follow_enabled = False
                if getattr(self, 'renderer', None):
                    self.renderer.set_auto_mode_status("")
            if getattr(self, 'ai_anim', None) and self.ai_anim['active']:
                self.ai_anim['path'] = None
                self.ai_anim['success'] = False

    def _trigger_ai_search_with_anim(self, instant=False):
        """Kích hoạt chạy AI và chuẩn bị dữ liệu để hiển thị hoạt ảnh (quét ô).
        Nếu instant=True, sẽ hiển thị ngay kết quả mà không cần vẽ quá trình quét từ từ."""
        # Không kích hoạt AI nếu game đã kết thúc
        if self.engine and (self.engine.state.is_win() or self.engine.state.is_lose()):
            return

        algo_name_to_use = self.selected_algo_name
        if not algo_name_to_use:
            algos = self.level_algos.get(self.selected_level, [])
            algo_name_to_use = algos[0] if algos else None

        if not algo_name_to_use:
            return

        # Thực thi Thuật toán
        result = AIEvaluator.run(algo_name_to_use, self.engine.state, self.engine)
        algo_name, path, visited_log, success = result
        followable = self._store_ai_result(result)
        display_success = success or followable

        # Gửi thống kê cho Renderer để cập nhật hiển thị lên màn hình (Panel thông tin)
        if self.renderer:
            self.renderer.update_ai_stats(
                nodes_visited=len(visited_log),
                path_length=len(path) if path else 0,
                time_taken=result.elapsed_ms / 1000.0,
                success=display_success
            )

        # Cài đặt cấu trúc Dictionary để lưu trạng thái Animation (Ai_Anim)
        self.ai_anim = {
            'active': True,                             # Đang chạy animation
            'visited_log': visited_log,                 # Toàn bộ danh sách các ô nháp
            'path': path,                               # Lộ trình cuối cùng
            'success': display_success,                 # Có thành công hay không
            'algo_name': algo_name,                     # Tên thuật toán
            'idx': len(visited_log) if instant else 0,  # Vị trí đang vẽ (nếu instant=True thì vẽ xong luôn)
            'drawn_visited': visited_log.copy() if instant else [], # Danh sách ô ĐÃ VẼ lên màn hình
            'status': "FINISHED" if instant else "SCANNING", # Trạng thái ban đầu
            'sound_triggered': False                    # Đã phát âm thanh kết thúc chưa?
        }
        
        # Tắt chế độ F4 nếu AI chạy mà không tìm thấy đường
        if not followable and getattr(self, 'auto_follow_enabled', False):
            self.auto_follow_enabled = False
            if getattr(self, 'renderer', None):
                self.renderer.set_auto_mode_status("")

    def _should_advance_turn(self, action: Action) -> bool:
        """Kiểm tra xem hành động của người chơi có làm trôi qua 1 lượt (turn) không.
        Đặc biệt quan trọng ở Level 6 (Adversarial Search), Tom chỉ di chuyển khi Jerry tốn 1 lượt hợp lệ."""
        if self.selected_level != 6:
            return True # Các level khác luôn tự do qua turn
            
        # Không làm gì hoặc engine chưa khởi tạo -> Không tính là 1 turn
        if action == Action.STAY or self.engine is None:
            return False

        # Mô phỏng nháp xem nếu đi hướng đó thì Jerry sẽ rơi vào tọa độ nào
        row, col = self.engine.state.jerry_pos
        dr, dc = 0, 0
        if action == Action.UP:
            dr = -1
        elif action == Action.DOWN:
            dr = 1
        elif action == Action.LEFT:
            dc = -1
        elif action == Action.RIGHT:
            dc = 1
        else:
            return False

        next_pos = (row + dr, col + dc)
        # Chỉ tính là 1 turn nếu vị trí mục tiêu nằm trong bản đồ VÀ không đâm vào tường
        return (
            0 <= next_pos[0] < self.engine.state.grid_size
            and 0 <= next_pos[1] < self.engine.state.grid_size
            and next_pos not in self.engine.state.walls
        )

    def run_manual_game_loop(self, clock):
        """Vòng lặp chính của Game khi đang ở trạng thái PLAYING.
        Xử lý mọi thứ: Phím bấm, Cập nhật trạng thái Game, AI, Hoạt ảnh chuyển cảnh, và Vẽ đồ họa."""
        running = True
        message = ""                 # Thông báo hiển thị giữa màn hình (VD: "JERRY LAY DUOC PHO MAI!")
        msg_color = COLORS['title']  # Màu chữ thông báo (mặc định Cyan)
        win_sound_played = False     # Cờ đánh dấu để chỉ phát âm thanh Win 1 lần
        lose_sound_played = False    # Cờ đánh dấu để chỉ phát âm thanh Lose 1 lần
        transition_timer = 0         # Bộ đếm thời gian cho hiệu ứng chờ trước khi chuyển sang Level tiếp theo
        last_movement_time = 0       # Thời điểm Jerry di chuyển lần cuối (dùng để tạo Cooldown, tránh đi quá nhanh)
        movement_cooldown = 200      # Thời gian chờ giữa 2 bước đi liên tiếp (ms) - Mặc định 200ms

        while running:
            current_time = pygame.time.get_ticks()
            
            # Kiểm tra xem màn chơi (level) hiện tại có phải là màn 4 hay không
            if self.selected_level == 4:
                # Ở màn 4, giảm thời gian hồi chiêu (cooldown) di chuyển xuống 150ms 
                # để nhân vật di chuyển nhanh hơn, tăng độ khó và nhịp độ game
                movement_cooldown = 150
            else:
                # Các màn chơi khác giữ nguyên thời gian hồi chiêu mặc định là 200ms
                movement_cooldown = 200

            # Check for keyboard state continuously to detect when keys are released
            if not self.engine.state.is_win() and not self.engine.state.is_lose() and transition_timer == 0:
                action = Action.STAY
                
                # Chế độ tự động đi theo đường AI (F4)
                # Nếu chế độ Tự động di chuyển (Auto Follow) đang được bật
                if getattr(self, 'auto_follow_enabled', False):
                    # TRƯỜNG HỢP 1: Tạm dừng di chuyển nếu AI đang bận tính toán/mô phỏng đường đi (hiệu ứng quét)
                    if getattr(self, 'ai_anim', None) and self.ai_anim.get('status') == "SCANNING":
                        action = Action.STAY
                    
                    # TRƯỜNG HỢP 2: Đã có sẵn lộ trình (ai_path) do AI tìm ra
                    elif getattr(self, 'ai_path', None) and len(self.ai_path) > 0:
                        
                        # Xử lý đặc biệt cho màn 4: Dùng danh sách HÀNH ĐỘNG (ai_actions) thay vì tọa độ đường đi (ai_path)
                        if self.selected_level == 4 and getattr(self, "ai_actions", None):
                            # Kiểm tra xem đã thực hiện hết các hành động trong danh sách AI đưa ra chưa
                            if self.auto_action_index >= len(self.ai_actions):
                                # Nếu đã đi hết hành động mà vẫn chưa thắng -> Bắt AI tìm kiếm đường đi mới ngay lập tức
                                if not self.engine.state.is_win():
                                    self._trigger_ai_search_with_anim(instant=True)
                                # Nếu đã thắng -> Tự động tắt chế độ Auto và xóa thông báo trên màn hình
                                else:
                                    self.auto_follow_enabled = False
                                    if self.renderer:
                                        self.renderer.set_auto_mode_status("")
                            
                            # Nếu vẫn còn hành động trong danh sách, lấy hành động tiếp theo ra để thực hiện
                            else:
                                action = self.ai_actions[self.auto_action_index]
                                print(f"[Auto] Action plan: index={self.auto_action_index}, current={self.engine.state.jerry_pos}, action={action}")
                        
                        # Xử lý cho các màn chơi bình thường: Chạy dọc theo danh sách TỌA ĐỘ (ai_path)
                        elif self.auto_follow_index < len(self.ai_path):
                            target_pos = self.ai_path[self.auto_follow_index]
                            current_pos = self.engine.state.jerry_pos
                            
                            # Cập nhật index nếu đến đích HOẶC nhảy lố (overshoot) do trọng lực ở Map 4
                            if self.selected_level == 4:
                                while self.auto_follow_index < len(self.ai_path):
                                    nt = self.ai_path[self.auto_follow_index]
                                    if current_pos == nt or (current_pos[1] == nt[1] and current_pos[0] <= nt[0] and (nt[0] - current_pos[0]) <= 3):
                                        self.auto_follow_index += 1
                                        if current_pos == nt:
                                            print(f"[Auto] Đã đến vị trí {current_pos}, chuyển sang index={self.auto_follow_index}")
                                        else:
                                            print(f"[Auto] Đã nhảy lố qua {nt}, update index={self.auto_follow_index}")
                                    else:
                                        break
                            else:
                                if current_pos == target_pos:
                                    self.auto_follow_index += 1
                                    print(f"[Auto] Đã đến vị trí {current_pos}, chuyển sang index={self.auto_follow_index}")
                            
                            # Kiểm tra xem AI đã đi hết danh sách các điểm trong lộ trình chưa
                            if self.auto_follow_index >= len(self.ai_path):
                                print("[Auto] Da hoan thanh duong di hien tai!")
                                # Nếu đã đi hết, tắt chế độ tự động di chuyển và xóa thông báo
                                self.auto_follow_enabled = False
                                if self.renderer:
                                    self.renderer.set_auto_mode_status("")
                            
                            # Nếu vẫn còn điểm cần đi tiếp trong lộ trình
                            else:
                                target_pos = self.ai_path[self.auto_follow_index]
                                
                                # Tính độ chênh lệch hàng (row) và cột (column) giữa mục tiêu và vị trí hiện tại
                                # row_diff < 0: Mục tiêu ở TRÊN | row_diff > 0: Mục tiêu ở DƯỚI
                                row_diff = target_pos[0] - current_pos[0]
                                # col_diff < 0: Mục tiêu ở TRÁI | col_diff > 0: Mục tiêu ở PHẢI
                                col_diff = target_pos[1] - current_pos[1]
                                
                                # Logic di chuyển đặc biệt cho màn 4 (gameplay kiểu đi cảnh có nhảy và trọng lực)
                                if self.selected_level == 4:
                                    if row_diff < 0 and col_diff < 0:
                                        action = Action.JUMP_LEFT    # Mục tiêu ở trên và bên trái -> Nhảy trái
                                    elif row_diff < 0 and col_diff > 0:
                                        action = Action.JUMP_RIGHT   # Mục tiêu ở trên và bên phải -> Nhảy phải
                                    elif row_diff < 0:
                                        action = Action.JUMP         # Mục tiêu nằm thẳng bên trên -> Nhảy thẳng
                                    elif col_diff < 0:
                                        action = Action.LEFT         # Mục tiêu ngang hàng, bên trái -> Đi trái
                                    elif col_diff > 0:
                                        action = Action.RIGHT        # Mục tiêu ngang hàng, bên phải -> Đi phải
                                    elif row_diff > 0:
                                        # Mục tiêu ở bên dưới -> Không nhấn nút gì (STAY) để nhân vật tự rơi xuống do trọng lực
                                        action = Action.STAY
                                # Tính toán hướng đi (dành cho Level 1, 2, 3, 5, 6 - Không có trọng lực)
                                else:
                                    action = self._action_toward(current_pos, target_pos)
                                
                                print(f"[Auto] Di chuyển: current={current_pos}, target={target_pos}, action={action}")
                    else:
                        # Nếu danh sách lộ trình đã rỗng -> Tắt chế độ Auto
                        self.auto_follow_enabled = False
                        if self.renderer:
                            self.renderer.set_auto_mode_status("")
                        print("[Auto] Đã hoàn thành đường đi!")
                
                # --- TRƯỜNG HỢP B: Chế độ thủ công (Người chơi dùng bàn phím) ---
                elif not self.auto_follow_enabled:
                    keys = pygame.key.get_pressed() # Lấy trạng thái TẤT CẢ các phím đang được nhấn
                    
                    # Level 4 là platformer (có trọng lực), nên hỗ trợ nhấn tổ hợp phím (Vừa nhảy vừa sang ngang)
                    if self.selected_level == 4:
                        # Kiểm tra các tổ hợp nhảy trước
                        if keys[pygame.K_UP] and keys[pygame.K_LEFT]:
                            action = Action.JUMP_LEFT
                        elif keys[pygame.K_UP] and keys[pygame.K_RIGHT]:
                            action = Action.JUMP_RIGHT
                        elif keys[pygame.K_UP]:
                            action = Action.JUMP
                        elif keys[pygame.K_DOWN]:
                            action = Action.DOWN
                        elif keys[pygame.K_LEFT]:
                            action = Action.LEFT
                        elif keys[pygame.K_RIGHT]:
                            action = Action.RIGHT
                    else:
                        # Các Level khác: Di chuyển top-down bình thường 4 hướng
                        if keys[pygame.K_UP]:
                            action = Action.UP
                        elif keys[pygame.K_DOWN]:
                            action = Action.DOWN
                        elif keys[pygame.K_LEFT]:
                            action = Action.LEFT
                        elif keys[pygame.K_RIGHT]:
                            action = Action.RIGHT
                
                # 3. Áp dụng di chuyển nếu đã hết thời gian Cooldown
                if current_time - last_movement_time >= movement_cooldown:
                    # _should_advance_turn() đặc biệt để chặn Spam lượt đi ảo trong Level 6 (Adversarial)
                    if self._should_advance_turn(action):
                        self.engine.step(action) # Thực thi lệnh (Di chuyển Jerry, Update Tom)
                        last_movement_time = current_time # Reset bộ đếm thời gian

                        if action != Action.STAY:
                            if getattr(self, 'auto_follow_enabled', False):
                                if self.selected_level == 4:
                                    self.auto_action_index += 1
                                    if not self.engine.state.is_win():
                                        self._trigger_ai_search_with_anim(instant=True)

            # 4. Duyệt các sự kiện Pygame (Bấm X tắt cửa sổ, Bấm phím chức năng)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: # Thoát màn chơi về Menu
                        running = False
                    elif event.key == pygame.K_r:    # R (Restart) - Chơi lại Level hiện tại
                        self.start_game()
                    elif event.key == pygame.K_F1:
                        # F1: Cuộn (Cycle) qua danh sách các Thuật toán AI có sẵn của Level hiện tại
                        algos = self.level_algos.get(self.selected_level, [])
                        if algos:
                            self.selected_algo_index = (self.selected_algo_index + 1) % len(algos)
                            self.selected_algo_name = algos[self.selected_algo_index]
                            if self.renderer:
                                self.renderer.set_algorithm(self.selected_algo_name) # Highlight trên HUD
                            print(f"[F1] Đổi thuật toán: {self.selected_algo_name}")
                    elif event.key == pygame.K_F3:
                        # F3: Kích hoạt AI vẽ đường đi có hoạt ảnh quét từng ô
                        if not self.engine.state.is_win() and not self.engine.state.is_lose():
                            self._trigger_ai_search_with_anim()
                            if self.ai_path:
                                print(f"[AI] Đã tìm thấy đường đi với {len(self.ai_path)} bước.")
                            else:
                                print("[AI] Không tìm thấy đường đi.")
                    elif event.key == pygame.K_F4:
                        # F4: Kích hoạt chế độ Auto-Follow (Jerry tự động đi theo chỉ dẫn AI)
                        if getattr(self, 'auto_follow_enabled', False):
                            self.auto_follow_enabled = False
                            if self.renderer:
                                self.renderer.set_auto_mode_status("")
                            print("[F4] Tắt chế độ tự động")
                        else:
                            self.auto_follow_enabled = True
                            if self.renderer:
                                self.renderer.set_auto_mode_status("[AUTO: ON]")
                            print("[F4] Bật chế độ tự động - đi ngay tới đích")
                            if self.selected_level == 3:
                                self._trigger_ai_search_with_anim(instant=False)
                            else:
                                self._trigger_ai_search_with_anim(instant=True)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and self.renderer:
                        # Kiểm tra click chuột vào các nút chọn thuật toán trên HUD
                        clicked_algo = self.renderer.get_clicked_algorithm(event.pos)
                        if clicked_algo:
                            algos = self.level_algos.get(self.selected_level, [])
                            if clicked_algo in algos:
                                self.selected_algo_index = algos.index(clicked_algo)
                                self.selected_algo_name = clicked_algo
                                self.renderer.set_algorithm(clicked_algo)
                                print(f"[Click] Chọn thuật toán: {clicked_algo}")

            # 5. Kiểm tra trạng thái THẮNG (JERRY ĂN PHÔ MAI) -> Chuẩn bị chuyển màn
            if self.engine.state.is_win() and transition_timer == 0:
                if not win_sound_played:
                    self.sound_manager.play_sfx("success", volume=0.5)
                    win_sound_played = True
                transition_timer = pygame.time.get_ticks()
                message = "JERRY LAY DUOC PHO MAI!"
                msg_color = (100, 255, 100)
                self.renderer.jerry_thought = "Ngon qua! Di tiep thoi!"

            # Sau khi thắng, đợi 2000ms (2 giây) rồi mới bắt đầu chuyển sang màn tiếp theo
            if transition_timer > 0 and pygame.time.get_ticks() - transition_timer > 2000:
                next_level = self.selected_level + 1
                
                # Kiểm tra xem có màn tiếp theo không (tối đa là 6 màn)
                if next_level <= 6:
                    next_map = os.path.join(MAPS_DIR, f"level_{next_level}.json")
                    if os.path.exists(next_map):
                        # Cập nhật số thứ tự màn chơi hiện tại
                        self.selected_level = next_level
                        
                        # Chuẩn bị cho màn hình Loading
                        start_time = pygame.time.get_ticks()
                        min_loading_time = 1500 # Thời gian loading tối thiểu là 1.5s
                        
                        # Bắt đầu quá trình tải dữ liệu màn mới
                        # Ghi chú: Việc gọi self._show_loading_screen() và wait(100) xen kẽ giữa các bước
                        # là để ép Pygame liên tục cập nhật màn hình Loading (vẽ các chấm ...), 
                        # giúp game không bị đơ/treo khung hình trong lúc tải dữ liệu nặng.
                        
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        # Bước 1: Khởi tạo lại Game Engine với bản đồ mới (logic game, vị trí vật thể)
                        self.engine = GameEngine(next_map)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        # Bước 2: Khởi tạo lại Renderer để vẽ đồ họa phù hợp với kích thước bản đồ mới
                        self.renderer = Renderer(grid_size=self.engine.state.grid_size)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        # Bước 3: Tải các tài nguyên hình ảnh đặc trưng (assets) cho màn chơi này
                        self.renderer.load_level_assets(self.selected_level)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        # Bước 4: Tải và vẽ sẵn các ô nền (tiles) của bản đồ
                        self.renderer.load_tile_grid_from_map(next_map)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        # --- BƯỚC 5: ĐẢM BẢO THỜI GIAN LOADING TỐI THIỂU ---
                        # Tính xem từ lúc bắt đầu loading đến giờ đã mất bao nhiêu thời gian
                        elapsed = pygame.time.get_ticks() - start_time
                        
                        # Nếu máy tính xử lý quá nhanh (chưa tới 1.5 giây đã tải xong)
                        if elapsed < min_loading_time:
                            remaining = min_loading_time - elapsed # Tính thời gian còn thiếu
                            end_time = pygame.time.get_ticks() + remaining
                            # Tạo vòng lặp để kéo dài thời gian loading cho đủ 1.5 giây
                            # Giúp màn hình chuyển cảnh không bị nhấp nháy chớp nhoáng (gây khó chịu)
                            while pygame.time.get_ticks() < end_time:
                                self._show_loading_screen()
                                pygame.time.wait(50)
                        
                        # --- BƯỚC 6: XÓA DỮ LIỆU CŨ & CHUẨN BỊ CHO MÀN MỚI ---
                        # Xóa bỏ toàn bộ dữ liệu dò đường của AI ở màn chơi trước
                        self.ai_path = None
                        self.ai_actions = []
                        self.ai_anim = None
                        self.auto_follow_enabled = False
                        self.auto_action_index = 0
                        
                        # Xóa sạch các chỉ số thống kê của AI (thời gian chạy, số node mở rộng...) trên màn hình
                        if self.renderer:
                            self.renderer.set_auto_mode_status("")
                            self.renderer.reset_ai_stats()
                            
                        # Cập nhật thuật toán tìm đường phù hợp (mặc định) cho màn chơi mới
                        self._update_algorithm_for_level(next_level)
                        
                        # Reset lại dòng chữ thông báo chiến thắng, âm thanh, và thời gian chờ
                        message = ""
                        win_sound_played = False
                        transition_timer = 0
                        
                        # Bỏ qua phần còn lại của vòng lặp hiện tại, chính thức bắt đầu màn mới ngay lập tức
                        continue
                # Hết game (qua hết 6 màn hoặc không có màn tiếp)
                self._show_victory_screen()
                self.state = "MAIN_MENU"
                running = False

            # 7. VẼ ĐỒ HỌA RA MÀN HÌNH (RENDER)
            if self.engine:
                # Vẽ bức tranh game hiện tại (Bản đồ, Tường, Tom, Jerry, Cheese)
                self.renderer.draw_state(self.engine.state, flip=False)
                
                # NẾU CÓ HOẠT ẢNH AI ĐANG CHẠY: Vẽ đè lên bức tranh game
                if getattr(self, 'ai_anim', None) and self.ai_anim['active']:
                    anim = self.ai_anim
                    if anim['status'] == "SCANNING":
                        # Tùy chỉnh tốc độ Animation dựa vào loại thuật toán
                        is_local_search = anim.get('algo_name') in ['Hill Climbing', 'Simulated Annealing', 'Local Beam Search']
                        anim_speed = 0.1 if is_local_search else max(1, len(anim['visited_log']) // 60)
                        
                        anim['idx'] += anim_speed
                        
                        # --- BƯỚC 1: XỬ LÝ HIỆU ỨNG AI ĐANG "SUY NGHĨ" TÌM ĐƯỜNG ---
                        # Thực tế thuật toán AI đã tìm xong đường đi chỉ trong 0.01 giây và lưu toàn bộ 
                        # các ô nó đã quét qua vào mảng `visited_log`.
                        # Đoạn code này nhằm mục đích làm "chậm" lại quá trình đó để vẽ lên màn hình (animation).
                        current_idx = int(anim['idx']) # Lấy chỉ số tiến trình hiện tại của hiệu ứng
                        
                        # Từ từ "đổ" các ô đã quét từ danh sách tổng `visited_log` sang danh sách hiển thị `drawn_visited`
                        while len(anim['drawn_visited']) < current_idx and len(anim['drawn_visited']) < len(anim['visited_log']):
                            anim['drawn_visited'].append(anim['visited_log'][len(anim['drawn_visited'])])
                            # Cứ mỗi 3 ô được quét, phát ra một âm thanh "bíp" nhỏ (scan) để tạo cảm giác AI đang dò đường
                            if len(anim['drawn_visited']) % 3 == 0:
                                self.sound_manager.play_sfx("scan", volume=0.05)
                        
                        # Nếu đã vẽ hiệu ứng quét qua toàn bộ số ô trong visited_log
                        if current_idx >= len(anim['visited_log']):
                            # Đổi trạng thái: "FINISHED" nếu tìm thấy đường, "STUCK" (kẹt) nếu ngõ cụt
                            anim['status'] = "FINISHED" if anim['success'] else "STUCK"
                    
                    # --- BƯỚC 2: VẼ CÁC Ô ĐÃ QUÉT ---
                    # Yêu cầu Renderer vẽ các ô trong `drawn_visited` lên màn hình (thường là các vùng sáng lan rộng ra)
                    self.renderer.draw_visited_cells(anim['drawn_visited'], flip=False)
                    
                    # --- BƯỚC 3: XỬ LÝ KẾT QUẢ KHI HIỆU ỨNG QUÉT KẾT THÚC ---
                    if anim['status'] in ["FINISHED", "STUCK"]:
                        # NẾU TÌM THẤY ĐƯỜNG (success):
                        if anim['success'] and anim['path']:
                            # Vẽ một đường nét liền (đường đi cuối cùng) nối từ Jerry đến Phô mai
                            self.renderer.draw_path(anim['path'], flip=False)
                            # Phát âm thanh báo tìm thấy đường (chỉ phát 1 lần nhờ cờ sound_triggered)
                            if not anim['sound_triggered']:
                                self.sound_manager.play_sfx("success", volume=0.3)
                                anim['sound_triggered'] = True
                        
                        # NẾU TÌM ĐƯỜNG THẤT BẠI (ngõ cụt):
                        else:
                            # Phát âm thanh báo lỗi
                            if not anim['sound_triggered']:
                                self.sound_manager.play_sfx("fail", volume=0.3)
                                anim['sound_triggered'] = True
                    
                    self._draw_ai_stats_panel(anim)

                

                
                # Banner thông báo giữa màn hình
                if message:
                    ox = self.renderer.left_panel_width
                    grid_w = self.renderer.grid_size * self.renderer.cell_size
                    grid_mid_x = ox + grid_w // 2  # Tính tọa độ X trung tâm của ô đang hiển thị (ox là offset trái, grid_w là chiều rộng ô)
                    grid_mid_y = self.renderer.hud_height + (self.renderer.grid_size * self.renderer.cell_size) // 2  # Tọa độ Y trung tâm: cộng chiều cao HUD + nửa kích thước lưới
                    txt_surf = self.font_subtitle.render(message, True, msg_color)  # Render chuỗi message thành surface, anti‑alias bật, màu = msg_color
                    rect = txt_surf.get_rect(center=(grid_mid_x, grid_mid_y))  # Lấy khung hình (rect) của text, căn giữa vào vị trí trung tâm vừa tính
                    bg_rect = pygame.Rect(rect.left - 15, rect.top - 8, rect.width + 30, rect.height + 16)  # Tạo hình chữ nhật nền lớn hơn text (các padding) để làm hộp thoại
                    pygame.draw.rect(self.renderer.screen, (20, 18, 32), bg_rect, border_radius=8)  # Vẽ nền đen‑xám cho hộp thoại, bo tròn 8px
                    pygame.draw.rect(self.renderer.screen, msg_color, bg_rect, width=2, border_radius=8)  # Vẽ viền quanh hộp thoại bằng màu msg_color, độ dày 2px
                    self.renderer.screen.blit(txt_surf, rect)  # Đổ (blit) surface text lên vị trí đã tính

                pygame.display.flip()  # Cập nhật toàn bộ buffer lên cửa sổ (swap buffers) để hiển thị hộp thoại

            clock.tick(30)  # Giới hạn tốc độ vòng lặp ~30 FPS để CPU không bị quá tải
            
        if self.state == "PLAYING_MANUAL":  # Khi người chơi đang trong chế độ thao tác thủ công, chuyển về menu
            self.state = "MAIN_MENU"  # Đặt trạng thái nội bộ thành MENU
            self.screen = pygame.display.set_mode((self.width, self.height))  # Khởi tạo lại cửa sổ với kích thước đã lưu
            pygame.display.set_caption("Tom & Jerry: AI Escape - Launcher")  # Đặt tiêu đề cửa sổ
            self.sound_manager.play_music("bgm_menu.mp3", loops=-1, volume=0.3)  # Phát nhạc nền menu, lặp vô hạn, âm lượng nhẹ

    @staticmethod
    def action_for_key(key):  # Hàm tĩnh chuyển mã phím Pygame sang enum Action
        return {  # Bản đồ phím → hành động
            pygame.K_UP: Action.UP,  # Mũi tên lên
            pygame.K_DOWN: Action.DOWN,  # Mũi tên xuống
            pygame.K_LEFT: Action.LEFT,  # Mũi tên trái
            pygame.K_RIGHT: Action.RIGHT,  # Mũi tên phải
        }.get(key, Action.STAY)  # Nếu không phải mũi tên, trả về Action.STAY (đứng yên)

    def run_ai_visualization_loop(self, clock):  # Hàm chính khi nhấn Space: chạy AI và vẽ animation
        """Hàm kích hoạt Thuật toán AI và biểu diễn quá trình suy nghĩ của nó lên màn hình (khi người chơi nhấn phím Space)"""
        # 1. Lấy danh sách các thuật toán AI được phép dùng cho vòng chơi này
        algos = self.level_algos.get(self.selected_level, [])  # Lấy list các AI cho level hiện tại
        state = self.engine.state # Lấy bức ảnh chụp trạng thái hiện tại của bàn cờ (immutable GameState)

        # 2. Gọi vị Giám Khảo (AIEvaluator) để thả AI vào tìm đường
        result = AIEvaluator.evaluate(algos, state, self.engine)  # AI trả về (algo_name, path, visited_log, success)
        
        # 3. Phân tách kết quả mà AI vừa nộp bài
        algo_name, path, visited_log, success = result # Tên thuật toán, Lộ trình đi, Các ô đã dùng nháp để dò đường, Có tới đích không?
        followable = self._store_ai_result(result) # Lưu lại lộ trình để lát nữa xài tính năng "Tự động đi" (Auto‑play)
        display_success = success or followable  # Hiển thị thành công nếu AI đạt đích hoặc có lộ trình khả dụng

        # 4. In thông báo ra màn hình đen (Console)
        if followable:
            print(f"[AI] Đã tìm thấy bước đi với {len(path)} ô. Nhấn F4 để Jerry tự động đi tiếp.")
        else:
            print("[AI] Không tìm thấy bước đi.")

        # 5. Cập nhật số liệu thống kê lên bảng điểm (Góc trái màn hình Game)
        if self.renderer:
            self.renderer.update_ai_stats(
                nodes_visited=len(visited_log), # Số ô đã lan tỏa
                path_length=len(path) if path else 0, # Độ dài quãng đường
                time_taken=0.0,
                success=display_success
            )

        # 6. Biểu diễn (Animation) quá trình lan tỏa tìm đường của AI từng ô một
        from ui.visualizer import Visualizer
        visualizer = Visualizer(self.renderer)
        visualizer.animate_search(state, visited_log, path, algo_name, display_success, clock)

        # 7. Cuối cùng, trả lại quyền điều khiển (bàn phím) cho người chơi
        self.state = "PLAYING_MANUAL"
