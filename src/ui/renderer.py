import pygame
import os
import glob
from core.game_state import GameState

# Định nghĩa các màu sắc cơ bản sử dụng bảng mã màu RGB (Red, Green, Blue)
COLORS = {
    'background': (30, 30, 30),      # Màu nền tối
    'grid': (50, 50, 50),            # Đường kẻ ô màu tối
    'wall': (60, 64, 67),            # Màu tường dự phòng
    'jerry': (139, 69, 19),          # Màu nâu dự phòng
    'cat': (100, 100, 255),          # Màu xanh dương dự phòng
    'cheese': (255, 193, 7),         # Miếng Pho mát dự phòng
    'visited': (178, 223, 219)       # Các ô thuật toán lướt qua
}

class Renderer:
    """Lớp quản lý việc vẽ hình và xử lý cửa sổ Pygame, sử dụng assets đồ họa và hiệu ứng cao cấp."""
    
    # Tên các level
    LEVEL_NAMES = {
        1: "Nha Bep", 2: "Phong Khach", 3: "Ong Khoi",
        4: "Noc Nha", 5: "San Vuon", 6: "Nha Kho"
    }

    def __init__(self, cell_size=40, grid_size=15):
        pygame.init()
        self.cell_size = cell_size
        self.grid_size = grid_size
        self.hud_height = 80
        self.bottom_height = 50
        self.jerry_thought = "Pho mai o dau nhi..."
        
        # Tính toán kích thước cửa sổ game tổng thể
        window_width = self.grid_size * self.cell_size
        window_height = self.grid_size * self.cell_size + self.hud_height + self.bottom_height
        
        # Mở cửa sổ hiển thị với kích thước tương ứng
        self.screen = pygame.display.set_mode((window_width, window_height))
        pygame.display.set_caption("Tom & Jerry: AI Escape")
        
        # Fonts cho HUD
        self.font_hud = pygame.font.SysFont("Courier New", 20, bold=True)
        self.font_hud_sm = pygame.font.SysFont("Courier New", 14, bold=True)
        self.font_thought = pygame.font.SysFont("Courier New", 16, bold=True)

        # Sương mù (Fog effect)
        self.fog_surf = pygame.Surface((window_width * 2, window_height), pygame.SRCALPHA)
        # Tạo noise mờ mờ cho sương mù
        for _ in range(500):
            x = pygame.time.get_ticks() % 1000 + pygame.time.get_ticks() % 500  # just random looking seed
            pygame.draw.circle(self.fog_surf, (200, 210, 220, 8), 
                             (os.urandom(1)[0]*window_width*2//255, os.urandom(1)[0]*window_height//255), 
                             os.urandom(1)[0] % 60 + 20)

        # Xác định đường dẫn Assets
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assets_dir = os.path.join(self.project_root, "Assets")

        # Tải background mặc định
        self.grass_img = None
        grass_path = os.path.join(self.assets_dir, "GrassField.png")
        if os.path.exists(grass_path):
            try:
                self.grass_img = pygame.image.load(grass_path).convert()
                self.grass_img = pygame.transform.scale(self.grass_img, (self.cell_size, self.cell_size))
            except Exception as e:
                print(f"[Renderer Warning] Khong the tai GrassField: {e}")

        # Assets theo từng level
        self.level_bg_img = None  # Background tile riêng cho level hiện tại
        self.level_tile_imgs = {}  # Dict tile sprites theo tên
        self.current_level_id = None

        # Tải sprites Jerry
        self.jerry_sprites = []
        jerry_standing_dir = os.path.join(self.assets_dir, "Jerry", "Standing")
        if os.path.exists(jerry_standing_dir):
            jerry_files = sorted(glob.glob(os.path.join(jerry_standing_dir, "*.png")))
            for f in jerry_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size - 4, self.cell_size - 4))
                    self.jerry_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Jerry {f}: {e}")

        # Tải sprites Tom
        self.tom_sprites = []
        tom_standing_dir = os.path.join(self.assets_dir, "Tom", "Standing")
        if os.path.exists(tom_standing_dir):
            tom_files = sorted(glob.glob(os.path.join(tom_standing_dir, "*.png")))
            for f in tom_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size - 4, self.cell_size - 4))
                    self.tom_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Tom {f}: {e}")

        # Tải sprites Spike
        self.spike_sprites = []
        spike_standing_dir = os.path.join(self.assets_dir, "Spike", "Standing")
        if os.path.exists(spike_standing_dir):
            spike_files = sorted(glob.glob(os.path.join(spike_standing_dir, "*.png")))
            for f in spike_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size - 4, self.cell_size - 4))
                    self.spike_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Spike {f}: {e}")

    def load_level_assets(self, level_id):
        """Tai background va tile sprites rieng cho tung level."""
        if self.current_level_id == level_id:
            return  # Da tai roi
        self.current_level_id = level_id
        self.level_tile_imgs = {}
        
        # Load extracted sprites
        tiles_dir = os.path.join(self.assets_dir, 'tiles')
        if os.path.exists(tiles_dir):
            for filename in os.listdir(tiles_dir):
                if filename.endswith('.png'):
                    name = filename.replace('_tile.png', '').replace('.png', '')
                    img = pygame.image.load(os.path.join(tiles_dir, filename)).convert_alpha()
                    self.level_tile_imgs[name] = pygame.transform.scale(img, (self.cell_size, self.cell_size))
        
        # Bang mau rieng cho tung level
        self.LEVEL_PALETTES = {
            1: {'floor_1': (210, 160, 120), 'floor_2': (190, 130, 95),
                'wall_base': (120, 75, 45), 'wall_dark': (80, 50, 30), 'wall_light': (150, 100, 65)},
            2: {'floor_1': (185, 140, 100), 'floor_2': (165, 120, 85),
                'wall_base': (140, 70, 55), 'wall_dark': (90, 45, 35), 'wall_light': (180, 100, 75)},
            3: {'floor_1': (50, 40, 35), 'floor_2': (40, 30, 28),
                'wall_base': (130, 55, 40), 'wall_dark': (80, 35, 25), 'wall_light': (170, 80, 60)},
            4: {'floor_1': (35, 40, 60), 'floor_2': (28, 32, 50),
                'wall_base': (90, 75, 65), 'wall_dark': (55, 45, 40), 'wall_light': (130, 110, 95)},
            5: {'floor_1': (75, 140, 60), 'floor_2': (60, 120, 48),
                'wall_base': (45, 100, 35), 'wall_dark': (30, 70, 25), 'wall_light': (80, 145, 65)},
            6: {'floor_1': (130, 125, 115), 'floor_2': (115, 110, 100),
                'wall_base': (100, 70, 45), 'wall_dark': (65, 45, 30), 'wall_light': (135, 95, 65)},
        }
        self.palette = self.LEVEL_PALETTES.get(level_id, self.LEVEL_PALETTES[1])
        
        # Pre-render floor tiles (ban co)
        self._floor_tile_1 = pygame.Surface((self.cell_size, self.cell_size))
        self._floor_tile_2 = pygame.Surface((self.cell_size, self.cell_size))
        self._render_floor_tile(self._floor_tile_1, self.palette['floor_1'])
        self._render_floor_tile(self._floor_tile_2, self.palette['floor_2'])
        
        # Pre-render wall tile
        self._wall_tile = pygame.Surface((self.cell_size, self.cell_size))
        self._render_wall_tile(self._wall_tile, self.palette)

    def _render_floor_tile(self, surface, base_color):
        """Pre-render mot o san sach se."""
        surface.fill(base_color)
        cs = self.cell_size
        # Them texture nhe (nhu van go hoac gach)
        r, g, b = base_color
        for y in range(0, cs, 8):
            line_color = (max(0, r-10), max(0, g-10), max(0, b-10))
            pygame.draw.line(surface, line_color, (0, y), (cs, y), 1)
        # Vien grid ro rang
        pygame.draw.rect(surface, (max(0, r-25), max(0, g-25), max(0, b-25)), (0, 0, cs, cs), 1)

    def _render_wall_tile(self, surface, palette):
        """Pre-render mot o tuong voi hieu ung 3D noi."""
        cs = self.cell_size
        base = palette['wall_base']
        dark = palette['wall_dark']
        light = palette['wall_light']
        
        surface.fill(base)
        
        # Ve hoa tiet gach (2 hang gach xen ke)
        half = cs // 2
        # Hang tren
        pygame.draw.line(surface, dark, (0, 0), (cs, 0), 1)
        pygame.draw.line(surface, dark, (0, half), (cs, half), 1)
        pygame.draw.line(surface, dark, (cs//2, 0), (cs//2, half), 1)
        # Hang duoi  
        pygame.draw.line(surface, dark, (0, cs-1), (cs, cs-1), 1)
        pygame.draw.line(surface, dark, (cs//4, half), (cs//4, cs), 1)
        pygame.draw.line(surface, dark, (3*cs//4, half), (3*cs//4, cs), 1)
        
        # Highlight 3D (canh tren va trai sang)
        pygame.draw.line(surface, light, (1, 1), (cs-2, 1), 2)
        pygame.draw.line(surface, light, (1, 1), (1, cs-2), 2)
        # Shadow 3D (canh duoi va phai toi)
        pygame.draw.line(surface, dark, (1, cs-1), (cs-1, cs-1), 2)
        pygame.draw.line(surface, dark, (cs-1, 1), (cs-1, cs-1), 2)

    def draw_brick_wall(self, rect, is_level_3=False):
        """Vẽ bức tường gạch phong cách retro."""
        base_color = (120, 60, 50) if is_level_3 else (80, 85, 90)
        line_color = (60, 30, 25) if is_level_3 else (40, 45, 50)
        highlight_color = (160, 90, 80) if is_level_3 else (110, 115, 120)
        
        pygame.draw.rect(self.screen, base_color, rect)
        
        h = rect.height
        w = rect.width
        # Các đường ngang
        pygame.draw.line(self.screen, line_color, (rect.left, rect.top), (rect.right, rect.top), 1)
        pygame.draw.line(self.screen, line_color, (rect.left, rect.top + h//2), (rect.right, rect.top + h//2), 1)
        pygame.draw.line(self.screen, line_color, (rect.left, rect.bottom - 1), (rect.right, rect.bottom - 1), 1)
        
        # Các đường dọc xen kẽ
        pygame.draw.line(self.screen, line_color, (rect.left + w//2, rect.top), (rect.left + w//2, rect.top + h//2), 1)
        pygame.draw.line(self.screen, line_color, (rect.left, rect.top + h//2), (rect.left, rect.bottom), 1)
        pygame.draw.line(self.screen, line_color, (rect.right - 1, rect.top + h//2), (rect.right - 1, rect.bottom), 1)
        
        # Highlight viền sáng phía trên
        pygame.draw.line(self.screen, highlight_color, (rect.left + 1, rect.top + 1), (rect.right - 2, rect.top + 1), 1)

    def draw_roof_tile(self, rect):
        """Vẽ ngói lợp mái nhà cho Level 3."""
        pygame.draw.rect(self.screen, (180, 80, 50), rect)
        # Vẽ các nếp gấp ngói xếp lớp
        pygame.draw.line(self.screen, (130, 50, 30), (rect.left, rect.bottom - 1), (rect.right, rect.bottom - 1), 1)
        pygame.draw.line(self.screen, (210, 110, 80), (rect.left, rect.top + 1), (rect.right, rect.top + 1), 1)
        w = rect.width
        pygame.draw.line(self.screen, (130, 50, 30), (rect.left + w//3, rect.top), (rect.left + w//3, rect.bottom), 1)
        pygame.draw.line(self.screen, (130, 50, 30), (rect.left + 2*w//3, rect.top), (rect.left + 2*w//3, rect.bottom), 1)

    def draw_walkable_tile(self, rect, cost, is_level_3, tile_name=None):
        """Ve o duong di, co tich hop sprite rieng."""
        # Chon mau ban co (2 mau xen ke)
        col = rect.left // max(rect.width, 1)
        row = (rect.top - self.hud_height) // max(rect.height, 1)
        if (col + row) % 2 == 0:
            self.screen.blit(self._floor_tile_1, rect.topleft)
        else:
            self.screen.blit(self._floor_tile_2, rect.topleft)
        
        # Kiem tra xem co sprite cat san khong
        if tile_name == 'cost_2' and 'red_carpet' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['red_carpet'], rect.topleft)
            return
        elif tile_name == 'cost_half' and 'water_puddle' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['water_puddle'], rect.topleft)
            return
        elif tile_name == 'trap' and 'fire' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['fire'], rect.topleft)
            return
        elif tile_name == 'trap' and 'level_6_wall' in self.level_tile_imgs and self.current_level_id == 6:
            # Trap chemical
            overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            overlay.fill((100, 255, 50, 100))
            self.screen.blit(overlay, rect.topleft)
            return
        elif tile_name == 'roof' and 'roof' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['roof'], rect.topleft)
            return
        
        # Overlay fallback neu khong co sprite
        if cost >= 3.0:
            overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            overlay.fill((255, 80, 50, 150))
            self.screen.blit(overlay, rect.topleft)
            self._draw_trap_marker(rect)
        elif cost == 2.0:
            overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            overlay.fill((180, 40, 30, 80) if self.current_level_id == 2 else (180, 150, 50, 50))
            self.screen.blit(overlay, rect.topleft)
        elif cost == 0.5:
            overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            overlay.fill((60, 120, 200, 80))
            self.screen.blit(overlay, rect.topleft)
            for i in range(3):
                y = rect.top + 12 + i * 10
                pygame.draw.arc(self.screen, (100, 170, 240),
                              (rect.left + 5, y, rect.width - 10, 6), 0, 3.14, 1)

    def _draw_bg_tile(self, rect):
        """Ve tile nen theo level hien tai."""
        col = rect.left // max(rect.width, 1)
        row = (rect.top - self.hud_height) // max(rect.height, 1)
        if (col + row) % 2 == 0:
            self.screen.blit(self._floor_tile_1, rect.topleft)
        else:
            self.screen.blit(self._floor_tile_2, rect.topleft)

    def _draw_trap_marker(self, rect):
        """Vẽ dấu hiệu bẫy (X đỏ) trên ô."""
        margin = 8
        pygame.draw.line(self.screen, (200, 50, 50), 
                         (rect.left + margin, rect.top + margin), 
                         (rect.right - margin, rect.bottom - margin), 2)
        pygame.draw.line(self.screen, (200, 50, 50), 
                         (rect.right - margin, rect.top + margin), 
                         (rect.left + margin, rect.bottom - margin), 2)

    def draw_cheese(self, rect):
        """Vẽ miếng pho mát hình tam giác."""
        cx = rect.centerx
        cy = rect.centery
        r = self.cell_size // 3
        points = [
            (cx - r, cy + r),
            (cx + r, cy + r),
            (cx + r, cy - r),
        ]
        pygame.draw.polygon(self.screen, (255, 193, 7), points)
        pygame.draw.circle(self.screen, (230, 160, 5), (cx + r//3, cy + r//3), 2)
        pygame.draw.circle(self.screen, (230, 160, 5), (cx + 2*r//3, cy), 3)
        pygame.draw.polygon(self.screen, (180, 120, 0), points, 2)

    def draw_door(self, rect):
        """Vẽ cánh cổng/cánh cửa dịch chuyển phát sáng màu tím."""
        cx = rect.centerx
        cy = rect.centery
        r = self.cell_size // 2 - 4
        pygame.draw.circle(self.screen, (138, 43, 226), (cx, cy), r, 3)
        pygame.draw.circle(self.screen, (186, 85, 211), (cx, cy), r - 4, 2)
        pygame.draw.circle(self.screen, (221, 160, 221), (cx, cy), r - 8, 2)
        pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), 3)

    def draw_state(self, state: GameState, flip=True):
        """Ve trang thai tinh hien tai cua luoi len man hinh."""
        is_level_3 = (self.current_level_id == 3)
        oy = self.hud_height  # offset Y cho grid

        self.screen.fill(COLORS['background'])
        
        # Ve luoi gach/nen (offset boi hud_height)
        for r in range(state.grid_size):
            for c in range(state.grid_size):
                rect = pygame.Rect(c * self.cell_size, oy + r * self.cell_size, self.cell_size, self.cell_size)
                if (r, c) in state.walls:
                    self._draw_wall_tile(rect, r, c, state)
                else:
                    cost = state.get_cost((r, c))
                    tile_name = self._get_tile_name(cost)
                    self.draw_walkable_tile(rect, cost, is_level_3=is_level_3, tile_name=tile_name)

        # Vẽ pho mát
        if state.cheese_pos:
            cheese_rect = pygame.Rect(state.cheese_pos[1] * self.cell_size, 
                                      oy + state.cheese_pos[0] * self.cell_size, 
                                      self.cell_size, self.cell_size)
            self.draw_cheese(cheese_rect)

        # Vẽ Jerry
        jerry_center = (
            state.jerry_pos[1] * self.cell_size + self.cell_size // 2,
            oy + state.jerry_pos[0] * self.cell_size + self.cell_size // 2
        )
        if hasattr(state, 'jerry_stunned_turns') and state.jerry_stunned_turns > 0:
            pygame.draw.circle(self.screen, (255, 255, 0), jerry_center, self.cell_size // 2 + 2, 2)
            self.jerry_thought = "Ouch! Dang bi choang..."
        elif state.is_win():
            self.jerry_thought = "Tuyet voi! Lay duoc pho mai roi!"
        else:
            thoughts = ["Pho mai o dau nhi...", "Phai can than!", "Di thoi nao!", "Gan toi roi..."]
            self.jerry_thought = thoughts[(state.turn // 3) % len(thoughts)]
            
        if self.jerry_sprites:
            frame_idx = (pygame.time.get_ticks() // 200) % len(self.jerry_sprites)
            sprite = self.jerry_sprites[frame_idx]
            sprite_rect = sprite.get_rect(center=jerry_center)
            self.screen.blit(sprite, sprite_rect)
        else:
            pygame.draw.circle(self.screen, COLORS['jerry'], jerry_center, self.cell_size // 2 - 4)

        # Vẽ Kẻ thù
        if hasattr(state, 'enemies') and state.enemies:
            for (eid, etype, epos, ehp) in state.enemies:
                if ehp <= 0: continue
                enemy_center = (
                    epos[1] * self.cell_size + self.cell_size // 2,
                    oy + epos[0] * self.cell_size + self.cell_size // 2
                )
                if etype == 'tom' and self.tom_sprites:
                    frame_idx = (pygame.time.get_ticks() // 150) % len(self.tom_sprites)
                    sprite = self.tom_sprites[frame_idx]
                    sprite_rect = sprite.get_rect(center=enemy_center)
                    self.screen.blit(sprite, sprite_rect)
                elif etype == 'spike' and self.spike_sprites:
                    frame_idx = (pygame.time.get_ticks() // 150) % len(self.spike_sprites)
                    sprite = self.spike_sprites[frame_idx]
                    sprite_rect = sprite.get_rect(center=enemy_center)
                    self.screen.blit(sprite, sprite_rect)
                else:
                    color = (200, 50, 50) if etype == 'spike' else COLORS['cat']
                    pygame.draw.circle(self.screen, color, enemy_center, self.cell_size // 2 - 4)

        # Level 4 chỉ che các fog cell nằm ngoài tầm nhìn hiện tại của Jerry.
        if self.current_level_id == 4 and state.fog_cells:
            visible = state.get_visible_positions()
            fog_tile = pygame.Surface(
                (self.cell_size, self.cell_size), pygame.SRCALPHA
            )
            fog_tile.fill((35, 40, 55, 190))
            for row, column in state.fog_cells - visible:
                self.screen.blit(
                    fog_tile,
                    (column * self.cell_size, oy + row * self.cell_size),
                )
        elif self.current_level_id == 5 and hasattr(self, 'fog_surf'):
            t = pygame.time.get_ticks()
            fog_x = -(t // 30) % self.screen.get_width()
            self.screen.blit(self.fog_surf, (fog_x, oy))
            self.screen.blit(self.fog_surf, (fog_x - self.screen.get_width(), oy))

        # Vẽ HUD trên cùng và panel dưới cùng
        self.draw_hud(state)
        self.draw_bottom_panel(state)

        if flip:
            pygame.display.flip()

    def draw_hud(self, state: GameState):
        """Vẽ thanh HUD ở trên cùng: HP, Turn, Score, Level."""
        w = self.grid_size * self.cell_size
        hud_rect = pygame.Rect(0, 0, w, self.hud_height)
        pygame.draw.rect(self.screen, (15, 15, 20), hud_rect)
        pygame.draw.line(self.screen, (80, 80, 100), (0, self.hud_height - 1), (w, self.hud_height - 1), 2)

        # Level name
        lvl_name = self.LEVEL_NAMES.get(self.current_level_id, f"Level {self.current_level_id}")
        lvl_text = self.font_hud.render(f"LEVEL {self.current_level_id}: {lvl_name}", True, (0, 229, 255))
        self.screen.blit(lvl_text, (15, 8))

        # HP hearts
        hp = state.jerry_hp
        max_hp = state.jerry_max_hp
        heart_x = 15
        heart_y = 38
        hp_label = self.font_hud_sm.render("HP:", True, (255, 80, 80))
        self.screen.blit(hp_label, (heart_x, heart_y + 2))
        heart_x += 35
        for i in range(max_hp):
            color = (255, 50, 50) if i < hp else (80, 80, 80)
            cx = heart_x + i * 22 + 8
            cy = heart_y + 8
            # Heart shape
            pygame.draw.circle(self.screen, color, (cx - 4, cy - 2), 5)
            pygame.draw.circle(self.screen, color, (cx + 4, cy - 2), 5)
            pygame.draw.polygon(self.screen, color, [(cx - 9, cy), (cx, cy + 9), (cx + 9, cy)])

        # Stun indicator
        if state.jerry_stunned_turns > 0:
            blink = (pygame.time.get_ticks() // 300) % 2
            if blink:
                stun_text = self.font_hud_sm.render("STUNNED!", True, (255, 255, 0))
                self.screen.blit(stun_text, (heart_x + max_hp * 22 + 10, heart_y + 2))

        # Turn & Score (right side)
        turn_text = self.font_hud.render(f"Turn: {state.turn}", True, (200, 200, 210))
        self.screen.blit(turn_text, (w - 200, 8))
        score_text = self.font_hud.render(f"Score: {state.score}", True, (255, 215, 0))
        self.screen.blit(score_text, (w - 200, 38))

        # Boss HP bar (Level 6)
        if hasattr(state, 'enemies') and state.enemies:
            for (eid, etype, epos, ehp) in state.enemies:
                if etype in ['vacuum_boss', 'tom', 'enemy_adversarial'] and ehp > 0:
                    bar_w = 150
                    bar_x = w // 2 - bar_w // 2
                    bar_y = 55
                    boss_label = self.font_hud_sm.render("BOSS", True, (255, 100, 100))
                    self.screen.blit(boss_label, (bar_x, bar_y - 14))
                    pygame.draw.rect(self.screen, (60, 20, 20), (bar_x, bar_y, bar_w, 12))
                    fill_w = int(bar_w * ehp / 10)
                    pygame.draw.rect(self.screen, (220, 40, 40), (bar_x, bar_y, fill_w, 12))
                    pygame.draw.rect(self.screen, (255, 80, 80), (bar_x, bar_y, bar_w, 12), 1)

    def draw_bottom_panel(self, state: GameState):
        """Vẽ panel dưới cùng hiển thị suy nghĩ của Jerry."""
        w = self.grid_size * self.cell_size
        panel_y = self.hud_height + self.grid_size * self.cell_size
        panel_rect = pygame.Rect(0, panel_y, w, self.bottom_height)
        pygame.draw.rect(self.screen, (15, 15, 20), panel_rect)
        pygame.draw.line(self.screen, (80, 80, 100), (0, panel_y), (w, panel_y), 2)

        # Jerry icon + thought bubble
        jerry_label = self.font_hud_sm.render("Jerry:", True, (139, 69, 19))
        self.screen.blit(jerry_label, (15, panel_y + 8))
        
        # Thought text with typing animation
        chars_shown = min(len(self.jerry_thought), (pygame.time.get_ticks() // 50) % (len(self.jerry_thought) + 20))
        display_text = self.jerry_thought[:chars_shown]
        thought_surf = self.font_thought.render(f'"{display_text}"', True, (180, 200, 180))
        self.screen.blit(thought_surf, (80, panel_y + 8))

        # Hint
        hint = self.font_hud_sm.render("F3: AI | ESC: Menu", True, (100, 100, 120))
        self.screen.blit(hint, (w - 170, panel_y + 30))

    def _draw_wall_tile(self, rect, r, c, state):
        """Ve o tuong/chuong ngai vat bang sprite hoac fallback."""
        lvl = self.current_level_id
        
        # Dung sprite neu co
        if lvl == 5 and 'bush' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['bush'], rect.topleft)
            return
        elif lvl == 6 and 'wooden_crate' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['wooden_crate'], rect.topleft)
            return
        elif lvl == 4 and 'level_4_wall' in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs['level_4_wall'], rect.topleft)
            return
            
        # Fallback: ve tile procedural
        self.screen.blit(self._wall_tile, rect.topleft)
        if lvl == 1:
            inner = pygame.Rect(rect.left + 4, rect.top + 4, rect.width - 8, rect.height - 8)
            pygame.draw.rect(self.screen, self.palette['wall_dark'], inner, 1)
            pygame.draw.circle(self.screen, (200, 180, 130), (rect.centerx + 6, rect.centery), 2)
        elif lvl == 5:
            cx, cy = rect.centerx, rect.centery
            for dx, dy in [(-6, -4), (4, -6), (-3, 5), (6, 3)]:
                pygame.draw.circle(self.screen, self.palette['wall_light'], (cx+dx, cy+dy), 5)
            pygame.draw.circle(self.screen, self.palette['wall_base'], (cx, cy), 4)
        elif lvl == 6:
            for i in range(4):
                y = rect.top + 4 + i * 10
                pygame.draw.line(self.screen, self.palette['wall_light'],
                               (rect.left + 3, y), (rect.right - 3, y), 1)

    def _get_tile_name(self, cost):
        """Trả về tên tile dựa trên cost để chọn sprite phù hợp."""
        if cost == 2.0: return 'cost_2'
        if cost == 0.5: return 'cost_half'
        if cost >= 3.0: return 'trap'
        if cost == 1.5: return 'roof'
        return None

    def draw_visited_cells(self, visited_cells: list, flip=True):
        """Chức năng vẽ đè các màu sắc loang mờ nhạt dần lên các ô đã duyệt qua."""
        total = len(visited_cells)
        for i, (r, c) in enumerate(visited_cells):
            if (r, c) == visited_cells[-1]: 
                color = (255, 235, 59, 180)  # Màu vàng sáng cho điểm quét hiện tại
            else:
                intensity = 0.3 + 0.7 * (i / max(1, total - 1))
                color = (0, 150, 136, int(120 * intensity))  # Lớp phủ Teal bán trong suốt
                         
            surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
            surf.fill(color)
            self.screen.blit(surf, (c * self.cell_size, self.hud_height + r * self.cell_size))
            
        if flip:
            pygame.display.flip()

    def draw_path(self, path: list, flip=True):
        """Vẽ một đường dẫn màu xanh lá cây với các nút nhấn tròn."""
        if not path or len(path) < 2:
            return
            
        points = []
        for r, c in path:
            center_x = c * self.cell_size + self.cell_size // 2
            center_y = self.hud_height + r * self.cell_size + self.cell_size // 2
            points.append((center_x, center_y))
            
        pygame.draw.lines(self.screen, (76, 175, 80), False, points, 5)
        for pt in points:
            pygame.draw.circle(self.screen, (139, 195, 74), pt, 4)
        
        if flip:
            pygame.display.flip()
        
    def handle_events(self):
        """Lắng nghe tương tác của người dùng. Trả về False nếu họ tắt cửa sổ."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True

    def quit(self):
        """Giải phóng tài nguyên."""
        pygame.quit()
