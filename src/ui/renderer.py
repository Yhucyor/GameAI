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
    
    def __init__(self, cell_size=40, grid_size=15):
        pygame.init()
        self.cell_size = cell_size
        self.grid_size = grid_size
        
        # Tính toán kích thước cửa sổ game tổng thể
        window_width = self.grid_size * self.cell_size
        window_height = self.grid_size * self.cell_size
        
        # Mở cửa sổ hiển thị với kích thước tương ứng
        self.screen = pygame.display.set_mode((window_width, window_height))
        pygame.display.set_caption("Tom & Jerry: AI Escape")

        # Xác định đường dẫn Assets
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assets_dir = os.path.join(self.project_root, "Assets")

        # Tải background
        self.grass_img = None
        grass_path = os.path.join(self.assets_dir, "GrassField.png")
        if os.path.exists(grass_path):
            try:
                self.grass_img = pygame.image.load(grass_path).convert()
                self.grass_img = pygame.transform.scale(self.grass_img, (self.cell_size, self.cell_size))
            except Exception as e:
                print(f"[Renderer Warning] Khong the tai GrassField: {e}")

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

    def draw_walkable_tile(self, rect, cost, is_level_3):
        """Vẽ ô đường đi dựa trên loại màn chơi."""
        if is_level_3:
            if cost == 2.0:
                # Ô Ống khói (cost = 2)
                self.draw_roof_tile(rect)
                # Vẽ ống khói ở giữa ô
                chimney_rect = pygame.Rect(rect.left + 8, rect.top + 4, rect.width - 16, rect.height - 8)
                pygame.draw.rect(self.screen, (150, 75, 0), chimney_rect)
                pygame.draw.rect(self.screen, (100, 50, 0), chimney_rect, 2)
                # Miệng ống khói
                pygame.draw.rect(self.screen, (120, 60, 0), (rect.left + 6, rect.top + 2, rect.width - 12, 4))
                # Lỗ đen
                pygame.draw.rect(self.screen, (20, 20, 20), (rect.left + 10, rect.top + 4, rect.width - 20, 3))
            else:
                self.draw_roof_tile(rect)
        else:
            # Level 1: Dùng Grass hoặc nền caro nhà bếp
            if self.grass_img:
                self.screen.blit(self.grass_img, rect.topleft)
            else:
                col = rect.left // rect.width
                row = rect.top // rect.height
                color = (235, 235, 240) if (col + row) % 2 == 0 else (210, 210, 215)
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, (195, 195, 200), rect, 1)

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
        """Vẽ trạng thái tĩnh hiện tại của lưới lên màn hình (Tường, Jerry, Tom, Pho mát)."""
        is_level_3 = False
        if state.costs:
            is_level_3 = any(c == 2.0 for c in state.costs.values())

        # Reset screen
        self.screen.fill(COLORS['background'])
        
        # Vẽ lưới gạch/nền
        for r in range(state.grid_size):
            for c in range(state.grid_size):
                rect = pygame.Rect(c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size)
                if (r, c) in state.walls:
                    self.draw_brick_wall(rect, is_level_3=is_level_3)
                else:
                    cost = state.get_cost((r, c))
                    self.draw_walkable_tile(rect, cost, is_level_3=is_level_3)

        # Vẽ pho mát
        if state.cheese_pos:
            cheese_rect = pygame.Rect(state.cheese_pos[1] * self.cell_size, 
                                      state.cheese_pos[0] * self.cell_size, 
                                      self.cell_size, self.cell_size)
            self.draw_cheese(cheese_rect)

        # Vẽ Jerry (Chuột)
        jerry_center = (
            state.jerry_pos[1] * self.cell_size + self.cell_size // 2,
            state.jerry_pos[0] * self.cell_size + self.cell_size // 2
        )
        
        # Hiệu ứng bị choáng (Stun)
        if hasattr(state, 'jerry_stunned_turns') and state.jerry_stunned_turns > 0:
            pygame.draw.circle(self.screen, (255, 255, 0), jerry_center, self.cell_size // 2 + 2, 2)
            
        if self.jerry_sprites:
            frame_idx = (pygame.time.get_ticks() // 200) % len(self.jerry_sprites)
            sprite = self.jerry_sprites[frame_idx]
            sprite_rect = sprite.get_rect(center=jerry_center)
            self.screen.blit(sprite, sprite_rect)
        else:
            pygame.draw.circle(self.screen, COLORS['jerry'], jerry_center, self.cell_size // 2 - 4)

        # Vẽ Kẻ thù (Enemies)
        if hasattr(state, 'enemies') and state.enemies:
            for (eid, etype, epos, ehp) in state.enemies:
                if ehp <= 0: continue # Đang hồi sinh
                
                enemy_center = (
                    epos[1] * self.cell_size + self.cell_size // 2,
                    epos[0] * self.cell_size + self.cell_size // 2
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

        if flip:
            pygame.display.flip()
            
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
            self.screen.blit(surf, (c * self.cell_size, r * self.cell_size))
            
        if flip:
            pygame.display.flip()

    def draw_path(self, path: list, flip=True):
        """Vẽ một đường dẫn màu xanh lá cây với các nút nhấn tròn."""
        if not path or len(path) < 2:
            return
            
        points = []
        for r, c in path:
            center_x = c * self.cell_size + self.cell_size // 2
            center_y = r * self.cell_size + self.cell_size // 2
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
