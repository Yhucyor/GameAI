import sys
import os

with open(r'c:\Users\anhledh\Documents\TTNT\GameAI\src\main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if line.strip() == 'def __init__(self):':
        skip = True
        # Insert our new code here
        new_code = '''    def __init__(self):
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

        self.bg_tom = None
        self.bg_jerry = None
        self.bg_grass = None
        
        grass_path = os.path.join(self.assets_dir, "GrassField.png")
        if os.path.exists(grass_path):
            self.bg_grass = pygame.image.load(grass_path).convert()
            self.bg_grass = pygame.transform.scale(self.bg_grass, (80, 80))
            
        tom_path = os.path.join(self.assets_dir, "Tom", "Running", "Tom_Running_East_1.png")
        if not os.path.exists(tom_path):
            tom_path = os.path.join(self.assets_dir, "Tom", "Running", "Tom_Running_1.png")
        if os.path.exists(tom_path):
            self.bg_tom = pygame.image.load(tom_path).convert_alpha()
            self.bg_tom = pygame.transform.scale(self.bg_tom, (120, 120))
            
        jerry_path = os.path.join(self.assets_dir, "Jerry", "Running", "Jeery_Running_1.png")
        if os.path.exists(jerry_path):
            self.bg_jerry = pygame.image.load(jerry_path).convert_alpha()
            self.bg_jerry = pygame.transform.scale(self.bg_jerry, (80, 80))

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

    def draw_pixel_bg(self):
        if self.bg_grass:
            for x in range(0, self.width, 80):
                for y in range(0, self.height, 80):
                    self.screen.blit(self.bg_grass, (x, y))
            dark_overlay = pygame.Surface((self.width, self.height))
            dark_overlay.fill((10, 20, 15))
            dark_overlay.set_alpha(180)
            self.screen.blit(dark_overlay, (0, 0))
        else:
            self.screen.fill((20, 30, 25))
            
        if self.bg_tom:
            self.screen.blit(self.bg_tom, (350, 350))
        if self.bg_jerry:
            self.screen.blit(self.bg_jerry, (550, 370))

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
        self.draw_pixel_bg()
        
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
        self.screen.fill((30, 45, 60)) 
        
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
            pygame.draw.rect(self.screen, (20, 30, 45), preview_rect)
            pygame.draw.line(self.screen, (40, 60, 80), (preview_rect.left, preview_rect.centery), (preview_rect.right, preview_rect.centery), 2)
            pygame.draw.line(self.screen, (40, 60, 80), (preview_rect.centerx, preview_rect.top), (preview_rect.centerx, preview_rect.bottom), 2)
            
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

'''
        new_lines.append(new_code)
    
    if line.strip() == 'def start_game(self):':
        skip = False
        
    if not skip:
        # replace any remaining 'MENU' with 'MAIN_MENU'
        new_line = line.replace('self.state = "MENU"', 'self.state = "MAIN_MENU"')
        new_lines.append(new_line)

with open(r'c:\Users\anhledh\Documents\TTNT\GameAI\src\main.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
