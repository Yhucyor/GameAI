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
from core.ai_evaluator import AIEvaluator
from core.action import Action
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAPS_DIR = os.path.join(os.path.dirname(BASE_DIR), "maps")
from ui.menu_renderer import MenuRenderer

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


class AppController:
    """
    AppController - Bộ điều khiển trung tâm (Controller) của toàn bộ ứng dụng Game.
    
    Lớp này đóng vai trò điều phối trong mô hình MVC, chịu trách nhiệm:
    - Khởi tạo và quản lý cửa sổ hiển thị chính (Pygame Window).
    - Quản lý các luồng trạng thái (State Machine): MAIN_MENU, MAP_SELECT, PLAYING_MANUAL, PLAYING_AI.
    - Lắng nghe các tương tác của người chơi (chuột, phím tắt) và điều hướng.
    - Gọi GameEngine để chạy logic và Renderer để cập nhật hình ảnh.
    """
    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.width, self.height = 800, 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Pixel Art")
        
        # Pixel-style fonts (Courier New)
        self.font_title = pygame.font.SysFont("Courier New", 70, bold=True)
        self.font_btn = pygame.font.SysFont("Courier New", 28, bold=True)
        self.font_info = pygame.font.SysFont("Courier New", 18, bold=True)
        
        self.state = "MAIN_MENU" 
        self.selected_level = 1
        
        self.level_algos = {
            1: ["BFS", "DFS", "UCS"],
            2: ["BFS", "DFS", "UCS"],
            3: ["Hill Climbing", "Simulated Annealing", "Local Beam Search"],
            4: ["AND-OR Search"],
            5: ["Backtracking", "AC-3"],
            6: ["Minimax", "Expectimax"]
        }
        
        # Âm thanh
        self.sound_manager = SoundManager.get_instance()
        self.sound_manager.load_sfx("scan", "scan.wav")
        self.sound_manager.load_sfx("success", "success.wav")
        self.sound_manager.load_sfx("fail", "fail.wav")
        
        self.engine = None
        self.renderer = None

        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assets_dir = os.path.join(self.project_root, "Assets")
        self.menu_renderer = MenuRenderer(self.screen, self.width, self.height, self.assets_dir)
        
        # Phát nhạc nền menu
        self.sound_manager.play_music("bgm_menu.mp3", loops=-1, volume=0.3)
        
        # Nút UI
        btn_w, btn_h = 240, 50
        start_x, start_y = 50, 250
        spacing = 70
        self.btn_play_rect = pygame.Rect(start_x, start_y, btn_w, btn_h)
        self.btn_map_rect = pygame.Rect(start_x, start_y + spacing, btn_w, btn_h)
        self.btn_exit_rect = pygame.Rect(start_x, start_y + spacing*2, btn_w, btn_h)
        
        self.map_grid_rects = {}
        grid_w, grid_h = 200, 140
        gap_x, gap_y = 30, 40
        grid_start_x = (self.width - (3*grid_w + 2*gap_x)) // 2
        grid_start_y = 180
        for i in range(6):
            row = i // 3
            col = i % 3
            x = grid_start_x + col * (grid_w + gap_x)
            y = grid_start_y + row * (grid_h + gap_y)
            self.map_grid_rects[i+1] = pygame.Rect(x, y, grid_w, grid_h)
            
        self.btn_back_rect = pygame.Rect(30, 30, 120, 40)

        self.font_subtitle = pygame.font.SysFont("Courier New", 24, bold=True)
        self.font_info = pygame.font.SysFont("Courier New", 16, bold=True)

    def run(self):
        clock = pygame.time.Clock()
        while True:
            if self.state == "MAIN_MENU":
                mouse_pos = pygame.mouse.get_pos()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1:
                            if self.btn_play_rect.collidepoint(event.pos):
                                self.start_game()
                            elif self.btn_map_rect.collidepoint(event.pos):
                                self.state = "MAP_SELECT"
                            elif self.btn_exit_rect.collidepoint(event.pos):
                                pygame.quit()
                                sys.exit()
                self.menu_renderer.draw_main_menu(mouse_pos, self.btn_play_rect, self.btn_map_rect, self.btn_exit_rect)
                clock.tick(60)
                
            elif self.state == "MAP_SELECT":
                mouse_pos = pygame.mouse.get_pos()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.state = "MAIN_MENU"
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1:
                            if self.btn_back_rect.collidepoint(event.pos):
                                self.state = "MAIN_MENU"
                            else:
                                for lvl, rect in self.map_grid_rects.items():
                                    if rect.collidepoint(event.pos):
                                        self.selected_level = lvl
                                        self.state = "MAIN_MENU"
                self.menu_renderer.draw_map_select(mouse_pos, self.btn_back_rect, self.map_grid_rects, self.selected_level)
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
        self.renderer.load_level_assets(self.selected_level)
        
        # Chuyển nhạc nền sang chase mode
        self.sound_manager.play_music("bgm_chase.mp3", loops=-1, volume=0.25)
        
        self.state = "PLAYING_MANUAL"

    def run_manual_game_loop(self, clock):
        running = True
        message = ""
        msg_color = COLORS['title']
        win_sound_played = False
        lose_sound_played = False
        transition_timer = 0  # Timer cho hiệu ứng chuyển màn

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
                    
                    if not self.engine.state.is_win() and not self.engine.state.is_lose() and transition_timer == 0:
                        action = Action.STAY
                        if event.key == pygame.K_UP:
                            action = Action.UP
                        elif event.key == pygame.K_DOWN:
                            action = Action.DOWN
                        elif event.key == pygame.K_LEFT:
                            action = Action.LEFT
                        elif event.key == pygame.K_RIGHT:
                            action = Action.RIGHT
                            
                        if action != Action.STAY:
                            keys = pygame.key.get_pressed()
                            is_jumping = keys[pygame.K_SPACE]
                            
                            # Chỉ cho phép nhảy ở các level phù hợp (VD: Level 4, 5)
                            if is_jumping and self.selected_level in [4, 5]:
                                state = self.engine.state
                                if state.jerry_stunned_turns == 0:
                                    r, c = state.jerry_pos
                                    dr, dc = 0, 0
                                    if action == Action.UP: dr = -1
                                    elif action == Action.DOWN: dr = 1
                                    elif action == Action.LEFT: dc = -1
                                    elif action == Action.RIGHT: dc = 1
                                    
                                    mid_r, mid_c = r + dr, c + dc
                                    land_r, land_c = r + 2*dr, c + 2*dc
                                    
                                    # Điều kiện nhảy: ô ở giữa là vật cản, ô đích hợp lệ và đi được
                                    if 0 <= mid_r < state.grid_size and 0 <= mid_c < state.grid_size and (mid_r, mid_c) in state.walls:
                                        if 0 <= land_r < state.grid_size and 0 <= land_c < state.grid_size and (land_r, land_c) not in state.walls:
                                            self.engine.state = state.apply_jerry_state((land_r, land_c))
                                            self.engine.step(Action.STAY)
                                            self.sound_manager.play_sfx("scan", volume=0.5)
                                            self.renderer.jerry_thought = "Wooohooo! Nhảy qua rồi!"
                                            continue
                                        
                            self.engine.step(action)

            # Kiểm tra thắng -> chuyển màn
            if self.engine.state.is_win() and transition_timer == 0:
                if not win_sound_played:
                    self.sound_manager.play_sfx("success", volume=0.5)
                    win_sound_played = True
                transition_timer = pygame.time.get_ticks()
                message = "JERRY LAY DUOC PHO MAI!"
                msg_color = (100, 255, 100)
                self.renderer.jerry_thought = "Ngon qua! Di tiep thoi!"

            # Sau 2 giây -> chuyển màn tiếp theo
            if transition_timer > 0 and pygame.time.get_ticks() - transition_timer > 2000:
                next_level = self.selected_level + 1
                if next_level <= 6:
                    next_map = os.path.join(MAPS_DIR, f"level_{next_level}.json")
                    if os.path.exists(next_map):
                        self.selected_level = next_level
                        self.engine = GameEngine(next_map)
                        self.renderer = Renderer(cell_size=40, grid_size=self.engine.state.grid_size)
                        self.renderer.load_level_assets(self.selected_level)
                        message = ""
                        win_sound_played = False
                        transition_timer = 0
                        continue
                # Hết game (qua hết 6 màn hoặc không có màn tiếp)
                message = "CHUC MUNG! HOAN THANH TAT CA!"
                msg_color = (0, 229, 255)
                transition_timer = 0  # Dừng auto-transition

            # Vẽ game
            if self.engine:
                self.renderer.draw_state(self.engine.state, flip=False)
                
                # Vẽ cánh cửa (offset bởi hud_height)
                if hasattr(self.engine, 'door_pos') and self.engine.door_pos is not None:
                    oy = self.renderer.hud_height
                    door_rect = pygame.Rect(self.engine.door_pos[1] * self.renderer.cell_size, 
                                            oy + self.engine.door_pos[0] * self.renderer.cell_size, 
                                            self.renderer.cell_size, self.renderer.cell_size)
                    self.renderer.draw_door(door_rect)
                
                # Banner thông báo giữa màn hình
                if message:
                    grid_w = self.renderer.grid_size * self.renderer.cell_size
                    grid_mid_y = self.renderer.hud_height + (self.renderer.grid_size * self.renderer.cell_size) // 2
                    txt_surf = self.font_subtitle.render(message, True, msg_color)
                    rect = txt_surf.get_rect(center=(grid_w // 2, grid_mid_y))
                    bg_rect = pygame.Rect(rect.left - 15, rect.top - 8, rect.width + 30, rect.height + 16)
                    pygame.draw.rect(self.renderer.screen, (20, 18, 32), bg_rect, border_radius=8)
                    pygame.draw.rect(self.renderer.screen, msg_color, bg_rect, width=2, border_radius=8)
                    self.renderer.screen.blit(txt_surf, rect)

                pygame.display.flip()

            clock.tick(30)
            
        if self.state == "PLAYING_MANUAL":
            self.state = "MAIN_MENU"
            self.screen = pygame.display.set_mode((self.width, self.height))
            pygame.display.set_caption("Tom & Jerry: AI Escape - Launcher")
            self.sound_manager.play_music("bgm_menu.mp3", loops=-1, volume=0.3)

    def run_ai_visualization_loop(self, clock):
        algos = self.level_algos.get(self.selected_level, [])
        state = self.engine.state
        
        # Gọi AIEvaluator để chấm điểm và tìm đường đi tốt nhất
        algo_name, path, visited_log, success = AIEvaluator.evaluate(algos, state, self.engine)

        from ui.visualizer import Visualizer
        visualizer = Visualizer(self.renderer)
        visualizer.animate_search(state, visited_log, path, algo_name, success, clock)

        self.state = "MAIN_MENU"
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Pixel Art")
        self.sound_manager.play_music("bgm_menu.mp3", loops=-1, volume=0.3)

