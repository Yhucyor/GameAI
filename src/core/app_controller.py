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
from paths import ASSETS_DIR, MAP_LEVELS_DIR, PROJECT_ROOT
MAPS_DIR = str(MAP_LEVELS_DIR)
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
    
    @staticmethod
    def _center_window():
        """Đặt cửa sổ ở giữa màn hình"""
        os.environ['SDL_VIDEO_CENTERED'] = '1'
    
    def __init__(self):
        # Center the window on screen before pygame init
        self._center_window()
        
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
        self.selected_level = 4
        
        # Lưu đường đi tìm được từ AI (để dùng cho F4)
        self.ai_path = None
        self.ai_actions = []
        self.auto_follow_enabled = False
        self.auto_follow_index = 0
        self.auto_action_index = 0
        self.ai_anim = None
        
        self.level_algos = {
            1: ["BFS", "DFS", "UCS"],
            2: ["Greedy Best-First", "A*", "IDA*"],
            3: ["Hill Climbing", "Simulated Annealing", "Local Beam Search"],
            4: ["Partial Observation", "No Observation", "AND-OR Search"],
            5: ["Backtracking", "Forward Checking", "AC-3"],
            6: ["Minimax", "Alpha-Beta", "Expectimax"]
        }
        
        # Âm thanh
        self.sound_manager = SoundManager.get_instance()
        self.sound_manager.load_sfx("scan", "scan.wav")
        self.sound_manager.load_sfx("success", "success.wav")
        self.sound_manager.load_sfx("fail", "fail.wav")
        
        self.engine = None
        self.renderer = None
        
        # Algorithm selection state (Task 1)
        self.selected_algo_index = 0
        self.selected_algo_name = None

        self.project_root = str(PROJECT_ROOT)
        self.assets_dir = str(ASSETS_DIR)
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
        
        # Show initial loading screen
        start_time = pygame.time.get_ticks()
        min_loading_time = 1500  # Minimum 1.5 seconds to see animation
        
        # Show loading screen and start loading
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # Load game engine
        self.engine = GameEngine(map_path)
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # Load renderer (với kích thước cố định 800x600)
        self.renderer = Renderer(grid_size=self.engine.state.grid_size)
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # Load level assets (this takes time)
        self.renderer.load_level_assets(self.selected_level)
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # Load tile grid
        self.renderer.load_tile_grid_from_map(map_path)
        self._show_loading_screen()
        pygame.time.wait(100)
        
        # Ensure minimum loading time to see animation
        elapsed = pygame.time.get_ticks() - start_time
        if elapsed < min_loading_time:
            remaining = min_loading_time - elapsed
            # Show animated loading for remaining time
            end_time = pygame.time.get_ticks() + remaining
            while pygame.time.get_ticks() < end_time:
                self._show_loading_screen()
                pygame.time.wait(50)
        
        # Chuyển nhạc nền sang chase mode
        self.sound_manager.play_music("bgm_chase.mp3", loops=-1, volume=0.25)
        
        self.ai_path = None
        self.ai_actions = []
        self.ai_anim = None
        self.auto_follow_enabled = False
        self.auto_action_index = 0
        if self.renderer:
            self.renderer.set_auto_mode_status("")
        self._update_algorithm_for_level(self.selected_level)
        self.state = "PLAYING_MANUAL"
    
    def _update_algorithm_for_level(self, level):
        """Cập nhật danh sách thuật toán và chọn thuật toán mặc định cho level."""
        algos = self.level_algos.get(level, [])
        self.selected_algo_index = 0
        self.selected_algo_name = algos[0] if algos else None
        if self.renderer:
            self.renderer.set_available_algorithms(algos)
            if self.selected_algo_name:
                self.renderer.set_algorithm(self.selected_algo_name)
    
    def _show_loading_screen(self, text="Loading", show_level=True):
        """Hiển thị màn hình loading đơn giản với animation dấu chấm"""
        # Fill screen with black
        self.screen.fill((0, 0, 0))
        
        # Get actual screen dimensions
        screen_width = self.screen.get_width()
        screen_height = self.screen.get_height()
        
        # Font for loading text
        font = pygame.font.SysFont("Arial", 40, bold=False)
        
        # Animated dots: 1 dot -> 2 dots -> 3 dots -> back to 1 (cycle every 400ms)
        # Formula: time // 400ms gives increasing number, % 3 gives 0,1,2, +1 gives 1,2,3
        dots_count = ((pygame.time.get_ticks() // 400) % 3) + 1
        dots = "." * dots_count
        
        # Build display text
        if show_level and hasattr(self, 'selected_level'):
            display_text = f"Loading Level {self.selected_level}{dots}"
        else:
            display_text = f"{text}{dots}"
        
        # Render text in WHITE
        text_surface = font.render(display_text, True, (255, 255, 255))
        
        # Calculate center position using actual screen dimensions
        text_rect = text_surface.get_rect()
        text_rect.centerx = screen_width // 2
        text_rect.centery = screen_height // 2
        
        # Draw text at center
        self.screen.blit(text_surface, text_rect)
        
        pygame.display.flip()

    def _show_victory_screen(self):
        """Hiển thị màn hình chúc mừng chiến thắng khi phá đảo game."""
        victory_img_path = os.path.join(ASSETS_DIR, 'ui', 'victory_bg.png')
        if os.path.exists(victory_img_path):
            try:
                img = pygame.image.load(victory_img_path).convert()
                img = pygame.transform.scale(img, (self.screen.get_width(), self.screen.get_height()))
                self.screen.blit(img, (0, 0))
            except Exception as e:
                print(f"Lỗi tải ảnh victory: {e}")
                self.screen.fill((150, 0, 0))
        else:
            # Fallback text-based victory screen
            self.screen.fill((150, 0, 0))  # Nền đỏ
            
            # Vẽ các đường tròn đồng tâm tạo hiệu ứng "Looney Tunes"
            cx, cy = self.screen.get_width() // 2, self.screen.get_height() // 2
            for i in range(5, 0, -1):
                color = (200, 20, 20) if i % 2 == 0 else (150, 0, 0)
                pygame.draw.circle(self.screen, color, (cx, cy), i * 100)
                
            font_large = pygame.font.SysFont("Courier New", 60, bold=True)
            font_small = pygame.font.SysFont("Courier New", 30, bold=True)
            
            # "CONGRATULATION!"
            text1_bg = font_large.render("CONGRATULATION!", True, (0, 0, 0))
            text1 = font_large.render("CONGRATULATION!", True, (255, 215, 0))
            self.screen.blit(text1_bg, text1_bg.get_rect(center=(cx+3, cy - 100+3)))
            self.screen.blit(text1, text1.get_rect(center=(cx, cy - 100)))
            
            # "TOM and JERRY"
            text2_bg = font_large.render("TOM and JERRY", True, (0, 0, 0))
            text2 = font_large.render("TOM and JERRY", True, (255, 255, 255))
            self.screen.blit(text2_bg, text2_bg.get_rect(center=(cx+3, cy + 50+3)))
            self.screen.blit(text2, text2.get_rect(center=(cx, cy + 50)))
            
            # "for you win game"
            text3_bg = font_small.render("for you win game", True, (0, 0, 0))
            text3 = font_small.render("for you win game", True, (255, 255, 255))
            self.screen.blit(text3_bg, text3_bg.get_rect(center=(cx+2, cy + 120+2)))
            self.screen.blit(text3, text3.get_rect(center=(cx, cy + 120)))
            
        pygame.display.flip()
        
        # Play success sound
        self.sound_manager.play_sfx("success", volume=1.0)
        
        # Đợi user bấm phím để thoát
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    waiting = False
        pygame.event.pump()  # Keep window responsive

    def _draw_ai_stats_panel(self, anim):
        """Vẽ bảng Stats Panel cho AI Animation trực tiếp trên màn hình game."""
        panel_rect = pygame.Rect(10, 10, 360, 120)
        panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        panel_surf.fill((20, 18, 32, 210))
        self.renderer.screen.blit(panel_surf, panel_rect.topleft)
        pygame.draw.rect(self.renderer.screen, COLORS['title'], panel_rect, 2, border_radius=5)

        algo_surf = self.font_info.render(f"Thuật Toán: {anim['algo_name']}", True, COLORS['title'])
        status = anim['status']
        status_color = (100, 255, 100) if status == "FINISHED" else ((255, 64, 129) if status == "STUCK" else (0, 229, 255))
        status_surf = self.font_info.render(f"Trạng Thái: {status}", True, status_color)
        nodes_surf = self.font_info.render(f"Ô đã quét: {len(anim['drawn_visited'])} / {len(anim['visited_log'])}", True, COLORS['text'])
        path_len_str = str(len(anim['path'])) if anim['success'] and anim['path'] else "N/A"
        path_surf = self.font_info.render(f"Độ dài đường đi: {path_len_str}", True, COLORS['text'])
        
        self.renderer.screen.blit(algo_surf, (20, 15))
        self.renderer.screen.blit(status_surf, (20, 40))
        self.renderer.screen.blit(nodes_surf, (20, 65))
        self.renderer.screen.blit(path_surf, (20, 90))

    def _is_followable_ai_result(self, result):
        path = list(result.path)
        if result.success and path:
            return True
        if self.selected_level != 3 or result.group != "Local Search" or len(path) < 2:
            return False
        if self.engine is None or path[0] != self.engine.state.jerry_pos:
            return False
        return path[1] in self.engine.state.get_neighbors(self.engine.state.jerry_pos)

    def _store_ai_result(self, result):
        followable = self._is_followable_ai_result(result)
        self.ai_path = list(result.path) if followable else None
        self.ai_actions = list(getattr(result, "actions", ()) or ()) if followable else []
        if followable:
            self.auto_follow_index = 0
            self.auto_action_index = 0
        return followable

    @staticmethod
    def _action_toward(current_pos, target_pos):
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
        algo_name_to_use = self.selected_algo_name
        if not algo_name_to_use:
            algos = self.level_algos.get(self.selected_level, [])
            algo_name_to_use = algos[0] if algos else None

        if not algo_name_to_use:
            return

        result = AIEvaluator.run(algo_name_to_use, self.engine.state, self.engine)
        algo_name, path, visited_log, success = result
        followable = self._store_ai_result(result)
        if followable:
            if getattr(self, 'ai_anim', None) and self.ai_anim['active']:
                self.ai_anim['path'] = path
                self.ai_anim['algo_name'] = algo_name
                self.ai_anim['success'] = followable
        else:
            if getattr(self, 'auto_follow_enabled', False):
                self.auto_follow_enabled = False
                if getattr(self, 'renderer', None):
                    self.renderer.set_auto_mode_status("")
            if getattr(self, 'ai_anim', None) and self.ai_anim['active']:
                self.ai_anim['path'] = None
                self.ai_anim['success'] = False

    def _trigger_ai_search_with_anim(self, instant=False):
        if self.engine and (self.engine.state.is_win() or self.engine.state.is_lose()):
            return

        algo_name_to_use = self.selected_algo_name
        if not algo_name_to_use:
            algos = self.level_algos.get(self.selected_level, [])
            algo_name_to_use = algos[0] if algos else None

        if not algo_name_to_use:
            return

        result = AIEvaluator.run(algo_name_to_use, self.engine.state, self.engine)
        algo_name, path, visited_log, success = result
        followable = self._store_ai_result(result)
        display_success = success or followable

        if self.renderer:
            self.renderer.update_ai_stats(
                nodes_visited=len(visited_log),
                path_length=len(path) if path else 0,
                time_taken=result.elapsed_ms / 1000.0,
                success=display_success
            )

        self.ai_anim = {
            'active': True,
            'visited_log': visited_log,
            'path': path,
            'success': display_success,
            'algo_name': algo_name,
            'idx': len(visited_log) if instant else 0,
            'drawn_visited': visited_log.copy() if instant else [],
            'status': "FINISHED" if instant else "SCANNING",
            'sound_triggered': False
        }
        if not followable and getattr(self, 'auto_follow_enabled', False):
            self.auto_follow_enabled = False
            if getattr(self, 'renderer', None):
                self.renderer.set_auto_mode_status("")

    def _should_advance_turn(self, action: Action) -> bool:
        if self.selected_level != 6:
            return True
        if action == Action.STAY or self.engine is None:
            return False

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
        return (
            0 <= next_pos[0] < self.engine.state.grid_size
            and 0 <= next_pos[1] < self.engine.state.grid_size
            and next_pos not in self.engine.state.walls
        )

    def run_manual_game_loop(self, clock):
        running = True
        message = ""
        msg_color = COLORS['title']
        win_sound_played = False
        lose_sound_played = False
        transition_timer = 0  # Timer cho hiệu ứng chuyển màn
        
        last_auto_scroll_time = pygame.time.get_ticks()
        last_movement_time = 0  # Track when last movement happened
        movement_cooldown = 200  # Cooldown between movements (ms)

        while running:
            current_time = pygame.time.get_ticks()
            
            if self.selected_level == 4:
                movement_cooldown = 150
            else:
                movement_cooldown = 200

            # Check for keyboard state continuously to detect when keys are released
            if not self.engine.state.is_win() and not self.engine.state.is_lose() and transition_timer == 0:
                action = Action.STAY
                
                # Chế độ tự động đi theo đường AI (F4)
                if getattr(self, 'auto_follow_enabled', False):
                    # KHÔNG di chuyển nếu đang có hiệu ứng AI chạy (đang quét)
                    if getattr(self, 'ai_anim', None) and self.ai_anim.get('status') == "SCANNING":
                        action = Action.STAY
                    elif getattr(self, 'ai_path', None) and len(self.ai_path) > 0:
                        if self.selected_level == 4 and getattr(self, "ai_actions", None):
                            if self.auto_action_index >= len(self.ai_actions):
                                if not self.engine.state.is_win():
                                    self._trigger_ai_search_with_anim(instant=True)
                                else:
                                    self.auto_follow_enabled = False
                                    if self.renderer:
                                        self.renderer.set_auto_mode_status("")
                            else:
                                action = self.ai_actions[self.auto_action_index]
                                print(f"[Auto] Action plan: index={self.auto_action_index}, current={self.engine.state.jerry_pos}, action={action}")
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
                            
                            if self.auto_follow_index >= len(self.ai_path):
                                print("[Auto] Đã hoàn thành bước cục bộ hiện tại!")
                                if self.selected_level == 3 and not self.engine.state.is_win():
                                    self._trigger_ai_search_with_anim()
                                else:
                                    self.auto_follow_enabled = False
                                    if self.renderer:
                                        self.renderer.set_auto_mode_status("")
                            else:
                                target_pos = self.ai_path[self.auto_follow_index]
                                row_diff = target_pos[0] - current_pos[0]
                                col_diff = target_pos[1] - current_pos[1]
                                
                                if self.selected_level == 4:
                                    if row_diff < 0 and col_diff < 0:
                                        action = Action.JUMP_LEFT
                                    elif row_diff < 0 and col_diff > 0:
                                        action = Action.JUMP_RIGHT
                                    elif row_diff < 0:
                                        action = Action.JUMP
                                    elif col_diff < 0:
                                        action = Action.LEFT
                                    elif col_diff > 0:
                                        action = Action.RIGHT
                                    elif row_diff > 0:
                                        action = Action.STAY
                                else:
                                    action = self._action_toward(current_pos, target_pos)
                                
                                print(f"[Auto] Di chuyển: current={current_pos}, target={target_pos}, action={action}")
                    else:
                        # Đã hết path
                        self.auto_follow_enabled = False
                        if self.renderer:
                            self.renderer.set_auto_mode_status("")
                        print("[Auto] Đã hoàn thành đường đi!")
                
                # Chế độ thủ công (keyboard)
                elif not self.auto_follow_enabled:
                    keys = pygame.key.get_pressed()
                    
                    # Level 4: Support combined jump + horizontal movement
                    if self.selected_level == 4:
                        # Check for jump combinations first (for Level 4 platformer)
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
                        # Other levels: Normal movement (no jump combinations)
                        if keys[pygame.K_UP]:
                            action = Action.UP
                        elif keys[pygame.K_DOWN]:
                            action = Action.DOWN
                        elif keys[pygame.K_LEFT]:
                            action = Action.LEFT
                        elif keys[pygame.K_RIGHT]:
                            action = Action.RIGHT
                
                # Apply movement with cooldown to prevent too-fast movement
                if current_time - last_movement_time >= movement_cooldown:
                    if self._should_advance_turn(action):
                        old_pos = self.engine.state.jerry_pos
                        do_scroll = (self.selected_level == 3 and action != Action.STAY)
                        self.engine.step(action, apply_scroll=do_scroll)
                        last_movement_time = current_time

                        if action != Action.STAY:
                            if getattr(self, 'auto_follow_enabled', False):
                                if self.selected_level == 4:
                                    self.auto_action_index += 1
                                    if not self.engine.state.is_win():
                                        self._trigger_ai_search_with_anim(instant=True)
                                elif self.selected_level == 3:
                                    self._trigger_ai_search_with_anim()
                            elif getattr(self, 'ai_path', None):
                                if self.selected_level == 3:
                                    self._trigger_ai_search_with_anim()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        self.start_game()
                    elif event.key == pygame.K_F1:
                        # Cycle qua danh sách thuật toán của level hiện tại
                        algos = self.level_algos.get(self.selected_level, [])
                        if algos:
                            self.selected_algo_index = (self.selected_algo_index + 1) % len(algos)
                            self.selected_algo_name = algos[self.selected_algo_index]
                            if self.renderer:
                                self.renderer.set_algorithm(self.selected_algo_name)
                            print(f"[F1] Đổi thuật toán: {self.selected_algo_name}")
                    elif event.key == pygame.K_F3:
                        if not self.engine.state.is_win() and not self.engine.state.is_lose():
                            self._trigger_ai_search_with_anim()
                            if self.ai_path:
                                print(f"[AI] Đã tìm thấy đường đi với {len(self.ai_path)} bước.")
                            else:
                                print("[AI] Không tìm thấy đường đi.")
                    elif event.key == pygame.K_F4:
                        # Bật/tắt chế độ tự động đi theo đường AI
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
                        # Kiểm tra click vào nút thuật toán
                        clicked_algo = self.renderer.get_clicked_algorithm(event.pos)
                        if clicked_algo:
                            algos = self.level_algos.get(self.selected_level, [])
                            if clicked_algo in algos:
                                self.selected_algo_index = algos.index(clicked_algo)
                                self.selected_algo_name = clicked_algo
                                self.renderer.set_algorithm(clicked_algo)
                                print(f"[Click] Chọn thuật toán: {clicked_algo}")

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
                        # Update selected_level first
                        self.selected_level = next_level
                        
                        # Show loading with animation
                        start_time = pygame.time.get_ticks()
                        min_loading_time = 1500
                        
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        self.engine = GameEngine(next_map)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        self.renderer = Renderer(grid_size=self.engine.state.grid_size)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        self.renderer.load_level_assets(self.selected_level)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        self.renderer.load_tile_grid_from_map(next_map)
                        self._show_loading_screen()
                        pygame.time.wait(100)
                        
                        # Ensure minimum loading time
                        elapsed = pygame.time.get_ticks() - start_time
                        if elapsed < min_loading_time:
                            remaining = min_loading_time - elapsed
                            end_time = pygame.time.get_ticks() + remaining
                            while pygame.time.get_ticks() < end_time:
                                self._show_loading_screen()
                                pygame.time.wait(50)
                        
                        self.ai_path = None
                        self.ai_actions = []
                        self.ai_anim = None
                        self.auto_follow_enabled = False
                        self.auto_action_index = 0
                        if self.renderer:
                            self.renderer.set_auto_mode_status("")
                            self.renderer.reset_ai_stats()
                        self._update_algorithm_for_level(next_level)
                        message = ""
                        win_sound_played = False
                        transition_timer = 0
                        continue
                # Hết game (qua hết 6 màn hoặc không có màn tiếp)
                self._show_victory_screen()
                self.state = "MAIN_MENU"
                running = False

            # Vẽ game
            if self.engine:
                self.renderer.draw_state(self.engine.state, flip=False)
                
                # Cập nhật và vẽ animation AI
                if getattr(self, 'ai_anim', None) and self.ai_anim['active']:
                    anim = self.ai_anim
                    if anim['status'] == "SCANNING":
                        is_local_search = anim.get('algo_name') in ['Hill Climbing', 'Simulated Annealing', 'Local Beam Search']
                        anim_speed = 0.1 if is_local_search else max(1, len(anim['visited_log']) // 60)
                        
                        anim['idx'] += anim_speed
                        
                        # Cập nhật số node được vẽ
                        current_idx = int(anim['idx'])
                        while len(anim['drawn_visited']) < current_idx and len(anim['drawn_visited']) < len(anim['visited_log']):
                            anim['drawn_visited'].append(anim['visited_log'][len(anim['drawn_visited'])])
                            if len(anim['drawn_visited']) % 3 == 0:
                                self.sound_manager.play_sfx("scan", volume=0.05)
                        
                        if current_idx >= len(anim['visited_log']):
                            anim['status'] = "FINISHED" if anim['success'] else "STUCK"
                    
                    # Vẽ visited cells
                    self.renderer.draw_visited_cells(anim['drawn_visited'], flip=False)
                    
                    if anim['status'] in ["FINISHED", "STUCK"]:
                        if anim['success'] and anim['path']:
                            self.renderer.draw_path(anim['path'], flip=False)
                            if not anim['sound_triggered']:
                                self.sound_manager.play_sfx("success", volume=0.3)
                                anim['sound_triggered'] = True
                        else:
                            if not anim['sound_triggered']:
                                self.sound_manager.play_sfx("fail", volume=0.3)
                                anim['sound_triggered'] = True
                    
                    self._draw_ai_stats_panel(anim)

                
                # Vẽ cánh cửa (offset bởi left_panel và hud_height)
                if hasattr(self.engine, 'door_pos') and self.engine.door_pos is not None:
                    ox = self.renderer.left_panel_width
                    oy = self.renderer.hud_height
                    door_rect = pygame.Rect(ox + self.engine.door_pos[1] * self.renderer.cell_size, 
                                            oy + self.engine.door_pos[0] * self.renderer.cell_size, 
                                            self.renderer.cell_size, self.renderer.cell_size)
                    self.renderer.draw_door(door_rect)
                
                # Banner thông báo giữa màn hình
                if message:
                    ox = self.renderer.left_panel_width
                    grid_w = self.renderer.grid_size * self.renderer.cell_size
                    grid_mid_x = ox + grid_w // 2
                    grid_mid_y = self.renderer.hud_height + (self.renderer.grid_size * self.renderer.cell_size) // 2
                    txt_surf = self.font_subtitle.render(message, True, msg_color)
                    rect = txt_surf.get_rect(center=(grid_mid_x, grid_mid_y))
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

    @staticmethod
    def action_for_key(key):
        return {
            pygame.K_UP: Action.UP,
            pygame.K_DOWN: Action.DOWN,
            pygame.K_LEFT: Action.LEFT,
            pygame.K_RIGHT: Action.RIGHT,
        }.get(key, Action.STAY)

    def run_ai_visualization_loop(self, clock):
        algos = self.level_algos.get(self.selected_level, [])
        state = self.engine.state

        result = AIEvaluator.evaluate(algos, state, self.engine)
        algo_name, path, visited_log, success = result
        followable = self._store_ai_result(result)
        display_success = success or followable

        if followable:
            print(f"[AI] Đã tìm thấy bước đi với {len(path)} ô. Nhấn F4 để Jerry tự động đi tiếp.")
        else:
            print("[AI] Không tìm thấy bước đi.")

        if self.renderer:
            self.renderer.update_ai_stats(
                nodes_visited=len(visited_log),
                path_length=len(path) if path else 0,
                time_taken=0.0,
                success=display_success
            )

        from ui.visualizer import Visualizer
        visualizer = Visualizer(self.renderer)
        visualizer.animate_search(state, visited_log, path, algo_name, display_success, clock)

        self.state = "PLAYING_MANUAL"
