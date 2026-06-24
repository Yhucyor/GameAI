import pygame
import os

class MenuRenderer:
    def __init__(self, screen, width, height, assets_dir):
        self.screen = screen
        self.width = width
        self.height = height
        
        # Fonts
        self.font_title = pygame.font.SysFont("Courier New", 70, bold=True)
        self.font_subtitle = pygame.font.SysFont("Courier New", 32, bold=True)
        self.font_btn = pygame.font.SysFont("Courier New", 28, bold=True)
        self.font_info = pygame.font.SysFont("Courier New", 18, bold=True)
        self.font_small = pygame.font.SysFont("Courier New", 14, bold=True)
        
        # Load Assets
        self.assets_dir = assets_dir
        self.bg_main_menu = None
        self.bg_map_select = None
        self.map_previews = {}
        
        self._load_assets()

    def _load_assets(self):
        # Tạo fallback background (Lợp cỏ GrassField)
        self.fallback_bg = pygame.Surface((self.width, self.height))
        grass_path = os.path.join(self.assets_dir, "tiles", "GrassField.png")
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
        main_bg_path = os.path.join(self.assets_dir, "ui", "main_menu_bg.png")
        if os.path.exists(main_bg_path):
            self.bg_main_menu = pygame.transform.scale(pygame.image.load(main_bg_path).convert(), (self.width, self.height))
        else:
            self.bg_main_menu = self.fallback_bg

        # 2. Map Select BG
        map_bg_path = os.path.join(self.assets_dir, "ui", "map_select_bg.png")
        if os.path.exists(map_bg_path):
            self.bg_map_select = pygame.transform.scale(pygame.image.load(map_bg_path).convert(), (self.width, self.height))
        else:
            self.bg_map_select = self.fallback_bg

        # 3. Map Previews
        for i in range(1, 7):
            preview_path = os.path.join(self.assets_dir, "previews", f"map_preview_{i}.png")
            if os.path.exists(preview_path):
                self.map_previews[i] = pygame.image.load(preview_path).convert()
            else:
                self.map_previews[i] = self.fallback_bg
                
        # 4. Tai sprite Tom & Jerry cho animation menu
        import glob
        self.tom_run_sprites = []
        tom_east_dir = os.path.join(self.assets_dir, "characters", "tom", "Running")
        if os.path.exists(tom_east_dir):
            east_files = sorted(glob.glob(os.path.join(tom_east_dir, "Tom_Running_East_*.png")))
            if not east_files:
                east_files = sorted(glob.glob(os.path.join(tom_east_dir, "Tom_Running_[0-9]*.png")))[:4]
            for f in east_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (80, 80))
                    self.tom_run_sprites.append(img)
                except Exception: continue
        
        self.jerry_run_sprites = []
        jerry_run_dir = os.path.join(self.assets_dir, "characters", "jerry", "Running")
        if os.path.exists(jerry_run_dir):
            jerry_files = sorted(glob.glob(os.path.join(jerry_run_dir, "*.png")))
            for f in jerry_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (60, 60))
                    self.jerry_run_sprites.append(img)
                except Exception: continue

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

    def draw_main_menu(self, mouse_pos, btn_play_rect, btn_map_rect, btn_exit_rect):
        # Ve background moi (da co Tom va Jerry trong anh)
        self.screen.blit(self.bg_main_menu, (0, 0))
        
        # Animation Tom duoi Jerry bang sprite that
        import math
        t = pygame.time.get_ticks()
        anim_progress = (t % 5000) / 5000.0  # 5 giay 1 vong
        
        # Jerry chay truoc (tu trai sang phai)
        jerry_x = int(300 + (self.width - 200) * anim_progress)
        jerry_y = int(500 + 8 * math.sin(t / 80.0))
        
        if self.jerry_run_sprites:
            frame = (t // 120) % len(self.jerry_run_sprites)
            self.screen.blit(self.jerry_run_sprites[frame], (jerry_x, jerry_y))
        
        # Tom chay sau Jerry 100px
        tom_x = jerry_x - 100
        tom_y = int(490 + 10 * math.sin((t - 200) / 80.0))
        
        if self.tom_run_sprites:
            frame = (t // 100) % len(self.tom_run_sprites)
            self.screen.blit(self.tom_run_sprites[frame], (tom_x, tom_y))
        
        # Bong bong thoai
        if anim_progress > 0.3 and anim_progress < 0.7:
            bubble_text = self.font_info.render("Dung lai do!", True, (255, 100, 100))
            self.screen.blit(bubble_text, (tom_x + 20, tom_y - 25))
        elif anim_progress >= 0.7:
            bubble_text = self.font_info.render("He he!", True, (255, 220, 100))
            self.screen.blit(bubble_text, (jerry_x + 10, jerry_y - 25))

        # Dark overlay cho vung ben trai (noi co text/buttons)
        overlay = pygame.Surface((350, self.height), pygame.SRCALPHA)
        overlay.fill((10, 10, 15, 200))
        self.screen.blit(overlay, (0, 0))
        
        # Title
        title_text = "TOM & JERRY"
        shadow_surf = self.font_title.render(title_text, False, (10, 20, 15))
        self.screen.blit(shadow_surf, (54, 84))
        title_surf = self.font_title.render(title_text, False, (255, 220, 100))
        self.screen.blit(title_surf, (50, 80))
        
        subtitle = "AI ESCAPE"
        sub_surf = self.font_subtitle.render(subtitle, False, (0, 229, 255))
        self.screen.blit(sub_surf, (55, 150))
        
        # Decorative line
        pygame.draw.line(self.screen, (0, 229, 255), (50, 190), (300, 190), 2)
        
        # Description
        desc = self.font_small.render("An AI Pathfinding Adventure", False, (180, 180, 200))
        self.screen.blit(desc, (55, 200))
        
        self.draw_pixel_button(btn_play_rect, "NEW GAME", btn_play_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(btn_map_rect, "CHOOSE MAP", btn_map_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(btn_exit_rect, "EXIT", btn_exit_rect.collidepoint(mouse_pos))
        
        # Footer
        ver = self.font_small.render("v1.0 - AI Project 2026", False, (100, 100, 120))
        self.screen.blit(ver, (50, self.height - 30))
        
        pygame.display.flip()

    def draw_map_select(self, mouse_pos, btn_back_rect, map_grid_rects, selected_level):
        self.screen.blit(self.bg_map_select, (0, 0))
        
        # Dark overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((10, 10, 15, 160))
        self.screen.blit(overlay, (0, 0))
        
        # Title
        shadow = self.font_title.render("CHOOSE MAP", False, (10, 10, 15))
        self.screen.blit(shadow, shadow.get_rect(center=(self.width//2 + 2, 82)))
        title_surf = self.font_title.render("CHOOSE MAP", False, (255, 220, 100))
        self.screen.blit(title_surf, title_surf.get_rect(center=(self.width//2, 80)))
        
        # Subtitle
        sub = self.font_small.render("Select a level to play", False, (0, 229, 255))
        self.screen.blit(sub, sub.get_rect(center=(self.width//2, 120)))
        
        self.draw_pixel_button(btn_back_rect, "BACK", btn_back_rect.collidepoint(mouse_pos))
        
        lvl_names = {1: "Nha Bep", 2: "P. Khach", 3: "Ong Khoi", 4: "Noc Nha", 5: "San Vuon", 6: "Nha Kho"}
        
        for lvl, rect in map_grid_rects.items():
            is_hover = rect.collidepoint(mouse_pos)
            is_active = (selected_level == lvl)
            
            # Card background
            card_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            card_alpha = 200 if is_hover else 160
            card_surf.fill((25, 30, 50, card_alpha))
            self.screen.blit(card_surf, rect.topleft)
            
            border_color = (255, 215, 0) if is_active else ((0, 229, 255) if is_hover else (80, 90, 120))
            border_w = 3 if is_active else 2
            pygame.draw.rect(self.screen, border_color, rect, border_w)
            
            # Preview image
            preview_rect = pygame.Rect(rect.x + 8, rect.y + 8, rect.width - 16, rect.height - 50)
            preview_img = pygame.transform.scale(self.map_previews[lvl], (preview_rect.width, preview_rect.height))
            self.screen.blit(preview_img, preview_rect.topleft)
            pygame.draw.rect(self.screen, (60, 70, 90), preview_rect, 1)
            
            # Level name
            lvl_name = lvl_names.get(lvl, f"Level {lvl}")
            name_surf = self.font_info.render(f"{lvl}. {lvl_name}", False, (255, 255, 255))
            self.screen.blit(name_surf, name_surf.get_rect(center=(rect.centerx, rect.bottom - 25)))
            
            # Active star
            if is_active:
                star_surf = self.font_info.render("[*]", False, (255, 215, 0))
                self.screen.blit(star_surf, (rect.right - 35, rect.y + 5))
                
        pygame.display.flip()
