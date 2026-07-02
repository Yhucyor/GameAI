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
        # Tạo ảnh nền dự phòng (fallback_bg): Dùng trong trường hợp game bị mất file ảnh nền chính của Menu
        self.fallback_bg = pygame.Surface((self.width, self.height))
        
        # Thử tìm file ảnh viên gạch cỏ (GrassField.png)
        grass_path = os.path.join(self.assets_dir, "tiles", "GrassField.png")
        if os.path.exists(grass_path):
            # Tải ảnh và chỉnh lại kích thước chuẩn là hình vuông 80x80 pixel
            grass_tile = pygame.image.load(grass_path).convert()
            grass_tile = pygame.transform.scale(grass_tile, (80, 80))
            
            # Dùng 2 vòng lặp lồng nhau (x và y) để "lát gạch" kín toàn bộ màn hình 
            # Giống như bác thợ xây lợp gạch hoa cho sàn nhà, nhích từng 80px một
            for x in range(0, self.width, 80):
                for y in range(0, self.height, 80):
                    self.fallback_bg.blit(grass_tile, (x, y))
                    
            # Phủ lên một lớp kính đen mờ (opacity 150/255) 
            # Giúp bãi cỏ tối đi một chút, để các nút bấm trắng và chữ ở Menu nổi bật lên (không bị chìm vào cỏ)
            dark_overlay = pygame.Surface((self.width, self.height))
            dark_overlay.fill((10, 20, 15))
            dark_overlay.set_alpha(150)
            self.fallback_bg.blit(dark_overlay, (0, 0))
        else:
            # Nếu mất luôn cả file cỏ GrassField, thì chỉ còn cách tô một màu xanh rêu đơn sắc cho màn hình
            self.fallback_bg.fill((20, 30, 25))

        # 1. Main Menu BG
        main_bg_path = os.path.join(self.assets_dir, "ui", "map_select_bg.png")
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
        # Vẽ background
        self.screen.blit(self.bg_main_menu, (0, 0))
        
        # --- THÊM HIỆU ỨNG TOM ĐUỔI JERRY ---
        # Chỉ vẽ khi đã tải thành công mảng hình ảnh Tom và Jerry ở hàm _load_assets
        if self.tom_run_sprites and self.jerry_run_sprites:
            current_time = pygame.time.get_ticks()
            
            # Tính toán vị trí x chạy từ trái sang phải. 
            # Lấy phần dư (modulo) cho 5000 để cứ mỗi 5 giây (5000ms) là reset vòng lặp chạy lại từ đầu
            cycle = current_time % 5000 
            
            # Jerry chạy trước. Chạy từ tọa độ -100 (ngoài rìa bên trái) sang mút bên phải
            x_jerry = -100 + (cycle / 5000) * (self.width + 200)
            # Tom chạy phía sau Jerry 120 pixel
            x_tom = x_jerry - 120 
            
            # Tính toán khung hình (frame) để tạo dáng đang chạy
            # Cứ mỗi 100ms sẽ đổi sang khung hình tiếp theo trong mảng sprites
            frame_index_tom = (current_time // 100) % len(self.tom_run_sprites)
            frame_index_jerry = (current_time // 100) % len(self.jerry_run_sprites)
            
            tom_img = self.tom_run_sprites[frame_index_tom]
            jerry_img = self.jerry_run_sprites[frame_index_jerry]
            
            # Tọa độ y đặt ở phía dưới cùng màn hình (cách đáy 150 pixel)
            y_pos = self.height - 150
            
            # Bắt đầu dán (blit) Tom và Jerry lên màn hình
            self.screen.blit(tom_img, (x_tom, y_pos))
            # Cộng thêm 20px cho Jerry vì dáng Jerry lùn hơn Tom, cho nó chạm đất
            self.screen.blit(jerry_img, (x_jerry, y_pos + 20)) 
        # --- KẾT THÚC HIỆU ỨNG ---
        
        # Vẽ các nút bấm đè lên trên cùng
        self.draw_pixel_button(btn_play_rect, "NEW GAME", btn_play_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(btn_map_rect, "CHOOSE MAP", btn_map_rect.collidepoint(mouse_pos))
        self.draw_pixel_button(btn_exit_rect, "EXIT", btn_exit_rect.collidepoint(mouse_pos))
        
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
