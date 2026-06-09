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
            3: ["Hill Climbing", "Simulated Annealing", "Local Beam Search"]
        }
        
        # Âm thanh
        self.sound_manager = SoundManager.get_instance()
        self.sound_manager.load_sfx("scan", "scan.wav")
        self.sound_manager.load_sfx("success", "success.wav")
        self.sound_manager.load_sfx("fail", "fail.wav")
        
        self.engine = None
        self.renderer = None

        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.assets_dir = os.path.join(self.project_root, "Assets")

        # Tạo fallback background (Lợp cỏ GrassField)
        self.fallback_bg = pygame.Surface((self.width, self.height))
        grass_path = os.path.join(self.assets_dir, "GrassField.png")
        if os.path.exists(grass_path):
            grass_tile = pygame.image.load(grass_path).convert()
            grass_tile = pygame.transform.scale(grass_tile, (80, 80))
            for x in range(0, self.width, 80):
                for y in range(0, self.height, 80):
                    self.fallback_bg.blit(grass_tile, (x, y))
            # Làm mờ một chút
            dark_overlay = pygame.Surface((self.width, self.height))
            dark_overlay.fill((10, 20, 15))
            dark_overlay.set_alpha(150)
            self.fallback_bg.blit(dark_overlay, (0, 0))
        else:
            self.fallback_bg.fill((20, 30, 25))

        # 1. Main Menu BG
        main_bg_path = os.path.join(self.assets_dir, "main_menu_bg.png")
        if os.path.exists(main_bg_path):
            self.bg_main_menu = pygame.transform.scale(pygame.image.load(main_bg_path).convert(), (self.width, self.height))
        else:
            self.bg_main_menu = self.fallback_bg

        # 2. Map Select BG
        map_bg_path = os.path.join(self.assets_dir, "map_select_bg.png")
        if os.path.exists(map_bg_path):
            self.bg_map_select = pygame.transform.scale(pygame.image.load(map_bg_path).convert(), (self.width, self.height))
        else:
            self.bg_map_select = self.fallback_bg

        # 3. Map Previews
        self.map_previews = {}
        for i in range(1, 7):
            preview_path = os.path.join(self.assets_dir, f"map_preview_{i}.png")
            if os.path.exists(preview_path):
                self.map_previews[i] = pygame.image.load(preview_path).convert()
            else:
                self.map_previews[i] = self.fallback_bg

        # MAIN MENU BUTTONS
        btn_w, btn_h = 240, 50
        start_x, start_y = 50, 250
        spacing = 70
        self.btn_play_rect = pygame.Rect(start_x, start_y, btn_w, btn_h)
        self.btn_map_rect = pygame.Rect(start_x, start_y + spacing, btn_w, btn_h)
        self.btn_exit_rect = pygame.Rect(start_x, start_y + spacing*2, btn_w, btn_h)
        
        # MAP SELECT GRID (2x3)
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



    def draw_pixel_button(self, rect, text, is_hover, is_active=False):
        bg_color = (60, 100, 70) if is_hover else (40, 70, 50)
        border_color = (200, 220, 200) if is_hover else (150, 170, 150)
        if is_active:
            bg_color = (80, 130, 90)
            border_color = (255, 255, 255)
            
        pygame.draw.rect(self.screen, bg_color, rect)
        pygame.draw.rect(self.screen, border_color, rect, 4)
        
        shadow_rect = pygame.Rect(rect.x + 4, rect.y + rect.height, rect.width, 4)
        pygame.draw.rect(self.screen, (20, 40, 25), shadow_rect)
        shadow_rect_r = pygame.Rect(rect.x + rect.width, rect.y + 4, 4, rect.height)
        pygame.draw.rect(self.screen, (20, 40, 25), shadow_rect_r)

        text_color = (255, 255, 255) if is_hover else (220, 220, 220)
        text_surf = self.font_btn.render(text, False, text_color)
        self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def draw_main_menu(self, mouse_pos):
        self.screen.blit(self.bg_main_menu, (0, 0))
        
        title_text = "TOM & JERRY"
        shadow_surf = self.font_title.render(title_text, False, (10, 20, 15))
        self.screen.blit(shadow_surf, (54, 84))
        title_surf = self.font_title.render(title_text, False, (245, 245, 245))
        self.screen.blit(title_surf, (50, 80))
        
        subtitle = "AI ESCAPE"
        sub_surf = self.font_btn.render(subtitle, False, (180, 220, 180))
        self.screen.blit(sub_surf, (55, 140))
        
        self.draw_pixel_button(self.btn_play_rect, "NEW GAME", self.btn_play_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(self.btn_map_rect, "CHOOSE MAP", self.btn_map_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(self.btn_exit_rect, "EXIT", self.btn_exit_rect.collidepoint(mouse_pos))
        
        pygame.display.flip()

    def draw_map_select(self, mouse_pos):
        self.screen.blit(self.bg_map_select, (0, 0)) 
        
        title_surf = self.font_title.render("CHOOSE MAP", False, (255, 255, 255))
        self.screen.blit(title_surf, title_surf.get_rect(center=(self.width//2, 80)))
        
        self.draw_pixel_button(self.btn_back_rect, "BACK", self.btn_back_rect.collidepoint(mouse_pos))
        
        for lvl, rect in self.map_grid_rects.items():
            is_hover = rect.collidepoint(mouse_pos)
            is_active = (self.selected_level == lvl)
            
            bg_color = (60, 90, 120) if is_hover else (45, 65, 90)
            border_color = (255, 215, 0) if is_active else ((150, 180, 210) if is_hover else (100, 130, 160))
            
            pygame.draw.rect(self.screen, bg_color, rect)
            pygame.draw.rect(self.screen, border_color, rect, 4)
            
            preview_rect = pygame.Rect(rect.x + 10, rect.y + 10, rect.width - 20, rect.height - 50)
            preview_img = pygame.transform.scale(self.map_previews[lvl], (preview_rect.width, preview_rect.height))
            self.screen.blit(preview_img, preview_rect.topleft)
            pygame.draw.rect(self.screen, (40, 60, 80), preview_rect, 2)
            
            lvl_name = f"Level {lvl}"
            if lvl == 1: lvl_name = "Nhà Bếp"
            elif lvl == 2: lvl_name = "P. Khách"
            elif lvl == 3: lvl_name = "Ống Khói"
            elif lvl > 3: lvl_name = "Locked"
                
            text_color = (255, 255, 255) if lvl <= 3 else (120, 120, 120)
            name_surf = self.font_info.render(lvl_name, False, text_color)
            self.screen.blit(name_surf, name_surf.get_rect(center=(rect.centerx, rect.bottom - 20)))
            
            if is_active:
                star_surf = self.font_info.render("[X]", False, (255, 215, 0))
                self.screen.blit(star_surf, (rect.x + 15, rect.y + 15))
                
        pygame.display.flip()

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
                self.draw_main_menu(mouse_pos)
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
                                    if rect.collidepoint(event.pos) and lvl <= 3:
                                        self.selected_level = lvl
                                        self.state = "MAIN_MENU"
                self.draw_map_select(mouse_pos)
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
            self.state = "MAIN_MENU"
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

        self.state = "MAIN_MENU"
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Launcher")

if __name__ == "__main__":
    app = MainApp()
    app.run()
