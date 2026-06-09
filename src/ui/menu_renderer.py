import pygame
import os

class MenuRenderer:
    def __init__(self, screen, width, height, assets_dir):
        self.screen = screen
        self.width = width
        self.height = height
        
        # Fonts
        self.font_title = pygame.font.SysFont("Courier New", 70, bold=True)
        self.font_btn = pygame.font.SysFont("Courier New", 28, bold=True)
        self.font_info = pygame.font.SysFont("Courier New", 18, bold=True)
        
        # Load Assets
        self.assets_dir = assets_dir
        self.bg_main_menu = None
        self.bg_map_select = None
        self.map_previews = {}
        
        self._load_assets()

    def _load_assets(self):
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
        for i in range(1, 7):
            preview_path = os.path.join(self.assets_dir, f"map_preview_{i}.png")
            if os.path.exists(preview_path):
                self.map_previews[i] = pygame.image.load(preview_path).convert()
            else:
                self.map_previews[i] = self.fallback_bg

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
        self.screen.blit(self.bg_main_menu, (0, 0))
        
        title_text = "TOM & JERRY"
        shadow_surf = self.font_title.render(title_text, False, (10, 20, 15))
        self.screen.blit(shadow_surf, (54, 84))
        title_surf = self.font_title.render(title_text, False, (245, 245, 245))
        self.screen.blit(title_surf, (50, 80))
        
        subtitle = "AI ESCAPE"
        sub_surf = self.font_btn.render(subtitle, False, (180, 220, 180))
        self.screen.blit(sub_surf, (55, 140))
        
        self.draw_pixel_button(btn_play_rect, "NEW GAME", btn_play_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(btn_map_rect, "CHOOSE MAP", btn_map_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(btn_exit_rect, "EXIT", btn_exit_rect.collidepoint(mouse_pos))
        
        pygame.display.flip()

    def draw_map_select(self, mouse_pos, btn_back_rect, map_grid_rects, selected_level):
        self.screen.blit(self.bg_map_select, (0, 0)) 
        
        title_surf = self.font_title.render("CHOOSE MAP", False, (255, 255, 255))
        self.screen.blit(title_surf, title_surf.get_rect(center=(self.width//2, 80)))
        
        self.draw_pixel_button(btn_back_rect, "BACK", btn_back_rect.collidepoint(mouse_pos))
        
        for lvl, rect in map_grid_rects.items():
            is_hover = rect.collidepoint(mouse_pos)
            is_active = (selected_level == lvl)
            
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
