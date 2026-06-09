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
from agents.algorithms.bfs_agent import BFSAgent
from agents.algorithms.dfs_agent import DFSAgent
from agents.algorithms.ucs_agent import UCSAgent
from agents.algorithms.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.local_beam_search_agent import LocalBeamSearchAgent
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

        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assets_dir = os.path.join(self.project_root, "Assets")
        self.menu_renderer = MenuRenderer(self.screen, self.width, self.height, self.assets_dir)
        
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
                                    if rect.collidepoint(event.pos) and lvl <= 3:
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

        from ui.visualizer import Visualizer
        visualizer = Visualizer(self.renderer)
        visualizer.animate_search(state, visited_log, path, algo_name, success, clock)

        self.state = "MAIN_MENU"
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Pixel Art")

