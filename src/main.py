import pygame
import sys
import os
import time
import random
import math
import glob

from core.game_engine import GameEngine
from ui.renderer import Renderer
from ui.sound_manager import SoundManager
from core.game_state import GameState

# Khởi tạo các Agent AI
from agents.algorithms.bfs_agent import BFSAgent
from agents.algorithms.dfs_agent import DFSAgent
from agents.algorithms.ucs_agent import UCSAgent
from agents.algorithms.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.local_beam_search_agent import LocalBeamSearchAgent

# Thiết lập đường dẫn tương đối để tìm thư mục maps
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAPS_DIR = os.path.join(BASE_DIR, "maps")

# Định nghĩa các màu sắc cho Menu cao cấp
COLORS = {
    'bg': (10, 8, 20),              # Tối sâu đậm chất Synthwave
    'panel': (20, 15, 35),          # Nền panel
    'text': (245, 245, 250),        # Chữ sáng
    'text_dim': (130, 125, 150),    # Chữ mờ
    'title': (0, 229, 255),         # Màu Cyan sáng neon
    'title_glow': (0, 150, 200),    # Glow cyan
    'btn_normal': (35, 30, 55),     # Nút bình thường
    'btn_hover': (255, 64, 129),    # Nút khi hover (Hồng neon)
    'btn_active': (0, 229, 255),    # Nút active (Cyan neon)
    'play_btn': (255, 64, 129),     # Nút Play hồng
    'play_hover': (255, 110, 165),  # Nút Play hover
    'disabled': (20, 20, 25)        # Nút bị vô hiệu hóa
}

class MainApp:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.width, self.height = 800, 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Console Launcher")
        
        # Sử dụng Segoe UI chuẩn tiếng Việt cực đẹp
        self.font_title = pygame.font.SysFont("Segoe UI", 34, bold=True)
        self.font_subtitle = pygame.font.SysFont("Segoe UI", 18, bold=True)
        self.font_btn = pygame.font.SysFont("Segoe UI", 15, bold=True)
        self.font_info = pygame.font.SysFont("Segoe UI", 13, bold=True)
        
        self.state = "MENU"
        self.selected_level = 1
        
        self.level_algos = {
            1: ["BFS", "DFS", "UCS"],
            2: ["BFS", "DFS", "UCS"],
            3: ["Hill Climbing", "Simulated Annealing", "Local Beam Search"]
        }

        
        # Khởi tạo âm thanh
        self.sound_manager = SoundManager.get_instance()
        self.sound_manager.load_sfx("scan", "scan.wav")
        self.sound_manager.load_sfx("success", "success.wav")
        self.sound_manager.load_sfx("fail", "fail.wav")
        
        self.engine = None
        self.renderer = None

        # Tải Assets
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.assets_dir = os.path.join(self.project_root, "Assets")

        # 1. Sprite đứng yên trong Preview Card
        self.menu_jerry_stand = []
        jerry_stand_dir = os.path.join(self.assets_dir, "Jerry", "Standing")
        if os.path.exists(jerry_stand_dir):
            files = sorted(glob.glob(os.path.join(jerry_stand_dir, "*.png")))
            for f in files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    self.menu_jerry_stand.append(img)
                except Exception as e:
                    print(e)
                    
        self.menu_tom_stand = []
        tom_stand_dir = os.path.join(self.assets_dir, "Tom", "Standing")
        if os.path.exists(tom_stand_dir):
            files = sorted(glob.glob(os.path.join(tom_stand_dir, "*.png")))
            for f in files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    self.menu_tom_stand.append(img)
                except Exception as e:
                    print(e)

        # 2. Sprite chạy cho Perspective Synthwave Grid
        self.menu_jerry_run = []
        jerry_run_dir = os.path.join(self.assets_dir, "Jerry", "Running")
        if os.path.exists(jerry_run_dir):
            files = sorted(glob.glob(os.path.join(jerry_run_dir, "*.png")))
            for f in files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (60, 60))
                    self.menu_jerry_run.append(img)
                except Exception as e:
                    print(e)

        self.menu_tom_run = []
        tom_run_dir = os.path.join(self.assets_dir, "Tom", "Running")
        if os.path.exists(tom_run_dir):
            files = sorted(glob.glob(os.path.join(tom_run_dir, "Tom_Running_East_*.png")))
            if not files:
                files = sorted(glob.glob(os.path.join(tom_run_dir, "Tom_Running_*.png")))
            for f in files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (72, 72))
                    self.menu_tom_run.append(img)
                except Exception as e:
                    print(e)

        # Tọa độ đuổi bắt
        self.chase_jerry_x = -50
        self.chase_y = 350 # Chạy trên lưới 3D

        # Cấu trúc Lưới perspective chuyển động (Synthwave Grid)
        self.grid_offset = 0.0

        # Tọa độ các nút dạng Slanted (Hình bình hành nghiêng)
        self.level_buttons = {
            1: pygame.Rect(40, 85, 140, 36),
            2: pygame.Rect(195, 85, 140, 36),
            3: pygame.Rect(350, 85, 140, 36)
        }
        self.algo_buttons_rects = [
            pygame.Rect(40, 145, 155, 36),
            pygame.Rect(210, 145, 165, 36),
            pygame.Rect(390, 145, 165, 36)
        ]
        
        # Nút Play
        self.play_rect = pygame.Rect(280, 480, 240, 55)

    def draw_synthwave_grid(self):
        """Vẽ sàn lưới 3D Perspective chuyển động liên tục cực kỳ hiện đại."""
        horizon_y = 210
        
        # Vẽ bầu trời phía trên đường chân trời
        for y in range(horizon_y):
            t = y / horizon_y
            r = int(12 * (1 - t) + 8 * t)
            g = int(8 * (1 - t) + 5 * t)
            b = int(24 * (1 - t) + 12 * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))
            
        # Nền đất tối dưới đường chân trời
        floor_rect = pygame.Rect(0, horizon_y, self.width, self.height - horizon_y)
        pygame.draw.rect(self.screen, (8, 6, 15), floor_rect)
        
        # Tia laser đường chân trời (Neon Pink)
        pygame.draw.line(self.screen, (255, 64, 129), (0, horizon_y), (self.width, horizon_y), 3)
        
        # Đường chéo chiều sâu (Perspective lines)
        num_lines = 16
        horizon_center_x = self.width // 2
        for i in range(num_lines + 1):
            x_bottom = (i / num_lines) * self.width
            pygame.draw.line(self.screen, (60, 25, 85), (horizon_center_x, horizon_y), (x_bottom, self.height), 2)
            
        # Đường kẻ ngang co cụm theo chiều sâu chuyển động
        self.grid_offset += 0.015
        if self.grid_offset >= 1.0:
            self.grid_offset = 0.0
            
        for i in range(12):
            t = (i + self.grid_offset) / 12
            y = horizon_y + (self.height - horizon_y) * (t ** 2.5) # Khoảng cách giãn dần ra
            intensity = int(85 * (t ** 2.2)) # Càng xa càng mờ
            color = (intensity, int(intensity * 0.2), intensity + 30)
            pygame.draw.line(self.screen, color, (0, int(y)), (self.width, int(y)), 1)

    def draw_slanted_button(self, rect, label, is_active, is_hover, is_disabled=False):
        """Vẽ nút bấm hình bình hành nghiêng phong cách Esports."""
        x, y, w, h = rect.x, rect.y, rect.width, rect.height
        slant = 12
        
        pts = [
            (x + slant, y),
            (x + w, y),
            (x + w - slant, y + h),
            (x, y + h)
        ]
        
        if is_disabled:
            bg_color = (25, 25, 30, 80)
            border_color = (45, 45, 50, 100)
            text_color = COLORS['text_dim']
        elif is_active:
            bg_color = (0, 229, 255, 50)
            border_color = (0, 229, 255, 255)
            text_color = COLORS['title']
        elif is_hover:
            bg_color = (255, 64, 129, 50)
            border_color = (255, 64, 129, 255)
            text_color = COLORS['text']
        else:
            bg_color = (35, 30, 55, 180)
            border_color = (70, 60, 95, 180)
            text_color = COLORS['text']
            
        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.polygon(surf, bg_color, pts)
        pygame.draw.polygon(surf, border_color, pts, width=2)
        
        # Thanh nhấn nổi bật nhỏ ở cạnh trái nghiêng
        if (is_active or is_hover) and not is_disabled:
            accent_pts = [
                (x + slant // 2, y + 2),
                (x + slant, y + 2),
                (x + slant // 2, y + h - 2),
                (x, y + h - 2)
            ]
            pygame.draw.polygon(surf, border_color, accent_pts)
            
        self.screen.blit(surf, (0, 0))
        
        # Text
        text_surf = self.font_btn.render(label, True, text_color)
        text_rect = text_surf.get_rect(center=(x + w // 2, y + h // 2))
        self.screen.blit(text_surf, text_rect)

    def draw_slanted_start_button(self, mouse_pos):
        """Vẽ nút khởi động lớn nghiêng phát sáng theo nhịp."""
        x, y, w, h = self.play_rect.x, self.play_rect.y, self.play_rect.width, self.play_rect.height
        is_hover = self.play_rect.collidepoint(mouse_pos)
        
        pulse = int(5 * (1 + math.sin(pygame.time.get_ticks() * 0.007)))
        base_color = COLORS['play_hover'] if is_hover else COLORS['play_btn']
        
        slant = 15
        
        # Quầng sáng ngoài hình bình hành
        for i in range(3):
            alpha = 90 - i * 30 - pulse * 4
            if alpha > 0:
                surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                glow_pts = [
                    (x + slant - i * 2 - pulse, y - i * 2 - pulse),
                    (x + w + i * 2 + pulse, y - i * 2 - pulse),
                    (x + w - slant + i * 2 + pulse, y + h + i * 2 + pulse),
                    (x - i * 2 - pulse, y + h + i * 2 + pulse)
                ]
                pygame.draw.polygon(surf, (255, 64, 129, alpha), glow_pts)
                self.screen.blit(surf, (0, 0))
                
        # Thân nút chính
        pts = [
            (x + slant, y),
            (x + w, y),
            (x + w - slant, y + h),
            (x, y + h)
        ]
        pygame.draw.polygon(self.screen, base_color, pts)
        pygame.draw.polygon(self.screen, (255, 255, 255), pts, width=2)
        
        # Text
        play_text = "BẮT ĐẦU CHƠI"
        play_surf = self.font_subtitle.render(play_text, True, COLORS['text'])
        self.screen.blit(play_surf, play_surf.get_rect(center=(x + w // 2, y + h // 2)))

    def draw_preview_card(self):
        """Vẽ thẻ Preview thông tin màn chơi góc bên phải trên."""
        rect = pygame.Rect(570, 20, 205, 175)
        
        # Khung thẻ kính mờ
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        surf.fill((20, 15, 30, 210))
        pygame.draw.rect(surf, (90, 80, 130), (0, 0, rect.width, rect.height), width=2, border_radius=12)
        self.screen.blit(surf, rect.topleft)
        
        # Tiêu đề card
        title_text = f"MÀN CHƠI: LV {self.selected_level}"
        title_surf = self.font_subtitle.render(title_text, True, COLORS['title'])
        self.screen.blit(title_surf, (rect.left + 15, rect.top + 10))
        
        # Mô tả
        desc_lines = []
        if self.selected_level == 1:
            desc_lines = ["Bản đồ: Nhà Bếp", "Mục tiêu: Phô Mai", "Độ phức tạp: Thấp", "(Tìm kiếm mù)"]
        elif self.selected_level == 2:
            desc_lines = ["Bản đồ: Phòng Khách", "Mục tiêu: Phô Mai", "Độ phức tạp: Vừa", "(Tìm kiếm mù)"]
        else:
            desc_lines = ["Bản đồ: Mái Nhà", "Mục tiêu: Ống Khói", "Độ phức tạp: Cao", "(Tìm kiếm cục bộ)"]
            
        for idx, line in enumerate(desc_lines):
            line_surf = self.font_info.render(line, True, COLORS['text'] if idx < 2 else COLORS['text_dim'])
            self.screen.blit(line_surf, (rect.left + 15, rect.top + 42 + idx * 20))
            
        # Nhân vật hoạt ảnh thu nhỏ hiển thị trong thẻ preview
        if self.selected_level in [1, 2] and self.menu_jerry_stand:
            frame = (pygame.time.get_ticks() // 150) % len(self.menu_jerry_stand)
            img = pygame.transform.scale(self.menu_jerry_stand[frame], (50, 50))
            self.screen.blit(img, (rect.right - 65, rect.top + 10))
        elif self.selected_level == 3 and self.menu_tom_stand:
            frame = (pygame.time.get_ticks() // 150) % len(self.menu_tom_stand)
            img = pygame.transform.scale(self.menu_tom_stand[frame], (55, 55))
            self.screen.blit(img, (rect.right - 65, rect.top + 8))

    def draw_menu(self, mouse_pos):
        # 1. Vẽ sàn lưới perspective chuyển động
        self.draw_synthwave_grid()
        
        # 2. Vẽ Tiêu đề chính góc trái
        # Glow tiêu đề
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            glow_surf = self.font_title.render("TOM & JERRY: AI ESCAPE", True, COLORS['title_glow'])
            self.screen.blit(glow_surf, (40 + dx, 25 + dy))
        main_title = self.font_title.render("TOM & JERRY: AI ESCAPE", True, COLORS['text'])
        self.screen.blit(main_title, (40, 25))
        
        # 3. Vẽ Nhãn phân nhóm
        lvl_lbl = self.font_info.render("MÀN CHƠI:", True, COLORS['title'])
        self.screen.blit(lvl_lbl, (40, 68))
        
        algo_lbl = self.font_info.render("CÁC THUẬT TOÁN AI SẼ PHÂN TÍCH TRONG GAME (F3 ĐỂ GỌI AI):", True, COLORS['title'])
        self.screen.blit(algo_lbl, (40, 128))
        
        # 4. Vẽ các Nút bấm Level
        for lvl, rect in self.level_buttons.items():
            is_active = (self.selected_level == lvl)
            is_hover = rect.collidepoint(mouse_pos)
            lvl_name = f"Level {lvl}"
            if lvl == 1: lvl_name += ": Nhà Bếp"
            elif lvl == 2: lvl_name += ": P. Khách"
            elif lvl == 3: lvl_name += ": Ống Khói"
            self.draw_slanted_button(rect, lvl_name, is_active, is_hover)
            
        # 5. Vẽ các Nhãn Thuật toán (Chỉ hiển thị, không click được)
        algos = self.level_algos[self.selected_level]
        for idx, algo in enumerate(algos):
            rect = self.algo_buttons_rects[idx]
            # Luôn vẽ mờ/disabled vì người chơi không chọn thủ công
            self.draw_slanted_button(rect, algo, is_active=False, is_hover=False, is_disabled=True)
            
        # 7. Vẽ thẻ Preview màn chơi
        self.draw_preview_card()
        
        # 8. Cập nhật & Vẽ hoạt ảnh đuổi bắt chạy trên sàn lưới 3D
        self.chase_jerry_x += 3.5
        if self.chase_jerry_x > self.width + 120:
            self.chase_jerry_x = -150
            
        chase_tom_x = self.chase_jerry_x - 100
        
        # Scale nhỏ dần theo chiều sâu ảo (3D effect)
        # Tại y = 350, ta scale kích thước nhân vật hơi nhỏ để khớp độ sâu
        if self.menu_jerry_run:
            frame = (pygame.time.get_ticks() // 100) % len(self.menu_jerry_run)
            self.screen.blit(self.menu_jerry_run[frame], (self.chase_jerry_x, self.chase_y))
            
        if self.menu_tom_run:
            frame = (pygame.time.get_ticks() // 80) % len(self.menu_tom_run)
            self.screen.blit(self.menu_tom_run[frame], (chase_tom_x, self.chase_y - 8))
            
        # 9. Nút START ở dưới cùng
        self.draw_slanted_start_button(mouse_pos)
        
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while True:
            if self.state == "MENU":
                mouse_pos = pygame.mouse.get_pos()
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1:
                            # Click Level
                            for lvl, rect in self.level_buttons.items():
                                if rect.collidepoint(event.pos):
                                    self.selected_level = lvl
                            # Click Start
                            if self.play_rect.collidepoint(event.pos):
                                self.start_game()
                                
                self.draw_menu(mouse_pos)
                clock.tick(60)
                
            elif self.state == "PLAYING_MANUAL":
                self.run_manual_game_loop(clock)
                
            elif self.state == "PLAYING_AI":
                self.run_ai_visualization_loop(clock)

    def start_game(self):
        map_path = os.path.join(MAPS_DIR, f"level_{self.selected_level}.json")
        if not os.path.exists(map_path):
            print(f"Không tìm thấy file map: {map_path}")
            return
            
        self.engine = GameEngine(map_path)
        self.renderer = Renderer(cell_size=40, grid_size=self.engine.state.grid_size)
        
        self.state = "PLAYING_MANUAL"

    def run_manual_game_loop(self, clock):
        running = True
        message = ""
        msg_color = COLORS['title']
        win_sound_played = False
        lose_sound_played = False

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_F3:
                        if not self.engine.state.is_win() and not self.engine.state.is_lose():
                            self.state = "PLAYING_AI"
                            running = False
                    
                    if not self.engine.state.is_win() and not self.engine.state.is_lose() and not message:
                        pos = self.engine.state.jerry_pos
                        new_pos = pos
                        if event.key == pygame.K_UP:
                            new_pos = (pos[0]-1, pos[1])
                        elif event.key == pygame.K_DOWN:
                            new_pos = (pos[0]+1, pos[1])
                        elif event.key == pygame.K_LEFT:
                            new_pos = (pos[0], pos[1]-1)
                        elif event.key == pygame.K_RIGHT:
                            new_pos = (pos[0], pos[1]+1)
                            
                        # Di chuyển
                        if new_pos != pos and 0 <= new_pos[0] < self.engine.state.grid_size and 0 <= new_pos[1] < self.engine.state.grid_size:
                            if new_pos not in self.engine.state.walls:
                                self.engine.state = self.engine.state.apply_jerry_move(new_pos)
                                
                                # Kiểm tra sang màn tiếp theo
                                if self.engine.check_level_transition():
                                    self.renderer = Renderer(cell_size=40, grid_size=self.engine.state.grid_size)
                                elif self.engine.state.jerry_pos == self.engine.door_pos:
                                    message = "CHUC MUNG! BAN DA HOAN THANH GAME!"
                                    msg_color = (0, 229, 255)
                                    if not win_sound_played:
                                        self.sound_manager.play_sfx("success", volume=0.5)
                                        win_sound_played = True

            # Vẽ game
            if self.engine:
                self.renderer.draw_state(self.engine.state, flip=False)
                
                # Vẽ cánh cửa dịch chuyển phát sáng
                if hasattr(self.engine, 'door_pos') and self.engine.door_pos is not None:
                    door_rect = pygame.Rect(self.engine.door_pos[1] * self.renderer.cell_size, 
                                            self.engine.door_pos[0] * self.renderer.cell_size, 
                                            self.renderer.cell_size, self.renderer.cell_size)
                    self.renderer.draw_door(door_rect)
                
                # Trạng thái thắng thua
                if self.engine.state.is_win():
                    if not win_sound_played:
                        self.sound_manager.play_sfx("success", volume=0.5)
                        win_sound_played = True
                    message = "JERRY THẮNG! Đã lấy được Phô Mai!"
                    msg_color = (100, 255, 100)
                elif self.engine.state.is_lose():
                    if not lose_sound_played:
                        self.sound_manager.play_sfx("fail", volume=0.5)
                        lose_sound_played = True
                    message = "JERRY THUA! Tom đã bắt được!"
                    msg_color = (255, 64, 129)

                # Vẽ Text Banners tuyệt đẹp
                if message:
                    txt_surf = self.font_subtitle.render(message, True, msg_color)
                    rect = txt_surf.get_rect(center=(self.renderer.grid_size * self.renderer.cell_size // 2, 30))
                    
                    # Panel mờ nền chữ
                    bg_rect = pygame.Rect(rect.left - 15, rect.top - 8, rect.width + 30, rect.height + 16)
                    pygame.draw.rect(self.renderer.screen, (20, 18, 32), bg_rect, border_radius=8)
                    pygame.draw.rect(self.renderer.screen, msg_color, bg_rect, width=2, border_radius=8)
                    self.renderer.screen.blit(txt_surf, rect)
                    
                    esc_surf = self.font_info.render("ESC: Quay lại Menu chính", True, COLORS['text'])
                    esc_rect = esc_surf.get_rect(center=(self.renderer.grid_size * self.renderer.cell_size // 2, 75))
                    self.renderer.screen.blit(esc_surf, esc_rect)
                else:
                    # In game hint cho AI
                    hint_surf = self.font_info.render("Nhấn F3 để Agent tìm đường tối ưu", True, (0, 229, 255))
                    hint_rect = hint_surf.get_rect(center=(self.renderer.grid_size * self.renderer.cell_size // 2, self.renderer.grid_size * self.renderer.cell_size - 20))
                    self.renderer.screen.blit(hint_surf, hint_rect)

                pygame.display.flip()

            clock.tick(30)
            
        if self.state == "PLAYING_MANUAL":
            self.state = "MENU"
            self.screen = pygame.display.set_mode((self.width, self.height))
            pygame.display.set_caption("Tom & Jerry: AI Escape - Launcher")

    def run_ai_visualization_loop(self, clock):
        algos = self.level_algos.get(self.selected_level, [])
        state = self.engine.state
        
        print(f"[AI Search] Agent dang suy nghi de chon thuat toan toi uu trong: {algos}...")
        
        best_algo_name = None
        best_path = []
        best_visited_log = []
        
        last_algo = None
        last_path = []
        last_visited = []
        
        for algo_name in algos:
            agent = None
            if algo_name == "BFS":
                agent = BFSAgent()
            elif algo_name == "DFS":
                agent = DFSAgent()
            elif algo_name == "UCS":
                agent = UCSAgent()
            elif algo_name == "Hill Climbing":
                agent = HillClimbingAgent()
            elif algo_name == "Simulated Annealing":
                agent = SimulatedAnnealingAgent()
            elif algo_name == "Local Beam Search":
                agent = LocalBeamSearchAgent(k=3)

            if not agent:
                continue

            # Run search
            if algo_name in ["BFS", "DFS", "UCS"]:
                method_map = {"BFS": "_bfs", "DFS": "_dfs", "UCS": "_ucs"}
                func = getattr(agent, method_map[algo_name])
                path = func(state)
                visited_log = agent.get_visited_log()
            else:
                _ = agent.get_action(state)
                path = getattr(agent, '_current_path', [])
                visited_log = agent.get_visited_log()
                
            last_algo = algo_name
            last_path = path
            last_visited = visited_log
            
            # Kiem tra ket qua thanh cong
            success = len(path) > 0
            if algo_name not in ["BFS", "DFS", "UCS"]:
                has_cheese = hasattr(state, 'cheese_pos') and path[-1] == state.cheese_pos
                has_door = hasattr(self.engine, 'door_pos') and path[-1] == self.engine.door_pos
                success = success and (has_cheese or has_door)
                
            # So sanh de tim duong di tot nhat
            if success:
                if not best_path or len(path) < len(best_path):
                    best_path = path
                    best_visited_log = visited_log
                    best_algo_name = algo_name
                    
        if not best_algo_name:
            # Khong tim duoc duong nao thi lay ket qua cuoi cung minh hoa cho that bai
            best_algo_name = last_algo
            best_path = last_path
            best_visited_log = last_visited
            
        algo_name = best_algo_name or "Unknown"
        path = best_path
        visited_log = best_visited_log
        success = len(path) > 0
        if algo_name not in ["BFS", "DFS", "UCS"] and success:
            has_cheese = hasattr(state, 'cheese_pos') and path[-1] == state.cheese_pos
            has_door = hasattr(self.engine, 'door_pos') and path[-1] == self.engine.door_pos
            success = has_cheese or has_door
            
        print(f"[AI Search] Agent chon thuat toan toi uu: {algo_name} voi do dai {len(path)}")

        speed = 0.05
        drawn_visited = []
        is_running = True
        idx = 0
        sound_throttle = max(1, int(0.08 / speed))
        
        status = "SCANNING"
        sound_triggered = False

        while is_running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        is_running = False
                    elif event.key == pygame.K_UP:
                        speed = max(0.005, speed - 0.01)
                    elif event.key == pygame.K_DOWN:
                        speed = speed + 0.01
                    elif event.key == pygame.K_SPACE:
                        speed = 0.0

            if status == "SCANNING":
                if idx < len(visited_log):
                    pos = visited_log[idx]
                    drawn_visited.append(pos)
                    
                    if speed > 0 and idx % sound_throttle == 0:
                        self.sound_manager.play_sfx("scan", volume=0.1)
                        
                    idx += 1
                else:
                    status = "FINISHED" if success else "STUCK"

            # Render
            self.renderer.draw_state(state, flip=False)
            self.renderer.draw_visited_cells(drawn_visited, flip=False)
            
            if status in ["FINISHED", "STUCK"]:
                if success and path:
                    self.renderer.draw_path(path, flip=False)
                    if not sound_triggered:
                        self.sound_manager.play_sfx("success", volume=0.5)
                        sound_triggered = True
                else:
                    if not sound_triggered:
                        self.sound_manager.play_sfx("fail", volume=0.5)
                        sound_triggered = True

            # Overlay stats panel
            panel_rect = pygame.Rect(10, 10, 360, 120)
            panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
            panel_surf.fill((20, 18, 32, 210))
            self.renderer.screen.blit(panel_surf, panel_rect.topleft)
            pygame.draw.rect(self.renderer.screen, COLORS['title'], panel_rect, 2, border_radius=5)

            algo_surf = self.font_info.render(f"Thuật Toán: {algo_name}", True, COLORS['title'])
            status_color = (100, 255, 100) if status == "FINISHED" else ((255, 64, 129) if status == "STUCK" else (0, 229, 255))
            status_surf = self.font_info.render(f"Trạng Thái: {status}", True, status_color)
            nodes_surf = self.font_info.render(f"Ô đã quét: {len(drawn_visited)} / {len(visited_log)}", True, COLORS['text'])
            path_len_str = str(len(path)) if success else "N/A"
            path_surf = self.font_info.render(f"Độ dài đường đi: {path_len_str}", True, COLORS['text'])
            
            self.renderer.screen.blit(algo_surf, (20, 15))
            self.renderer.screen.blit(status_surf, (20, 40))
            self.renderer.screen.blit(nodes_surf, (20, 65))
            self.renderer.screen.blit(path_surf, (20, 90))

            # Bottom guide bar
            instr_rect = pygame.Rect(10, self.renderer.grid_size * self.renderer.cell_size - 40, self.renderer.grid_size * self.renderer.cell_size - 20, 30)
            instr_surf = pygame.Surface((instr_rect.width, instr_rect.height), pygame.SRCALPHA)
            instr_surf.fill((20, 18, 32, 210))
            self.renderer.screen.blit(instr_surf, instr_rect.topleft)
            pygame.draw.rect(self.renderer.screen, COLORS['text_dim'], instr_rect, 1, border_radius=5)
            
            hint_str = "UP: Tăng tốc | DOWN: Giảm tốc | SPACE: Nhảy nhanh | ESC: Thoát"
            hint_surf = self.font_info.render(hint_str, True, COLORS['text'])
            self.renderer.screen.blit(hint_surf, hint_surf.get_rect(center=instr_rect.center))

            pygame.display.flip()
            
            if status == "SCANNING" and speed > 0:
                time.sleep(speed)
            else:
                clock.tick(30)

        self.state = "MENU"
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Launcher")

if __name__ == "__main__":
    app = MainApp()
    app.run()
