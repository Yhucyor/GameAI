import pygame
import os
import glob
from core.game_state import GameState
from paths import ASSETS_DIR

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

    def __init__(self, cell_size=None, grid_size=15):
        # Center the window on screen before pygame init (if not already centered)
        if 'SDL_VIDEO_CENTERED' not in os.environ:
            os.environ['SDL_VIDEO_CENTERED'] = '1'
        
        pygame.init()
        
        # Kích thước cố định như launcher (800x600)
        self.window_width = 800
        self.window_height = 600
        
        self.grid_size = grid_size
        self.hud_height = 80
        self.bottom_height = 50
        self.left_panel_width = 250  # Bảng thông tin bên trái
        self.jerry_thought = "Pho mai o dau nhi..."
        
        # Tính toán cell_size tự động để vừa với cửa sổ 800x600
        available_width = self.window_width - self.left_panel_width
        available_height = self.window_height - self.bottom_height
        
        # Chọn cell_size nhỏ nhất để vừa với grid
        cell_size_w = available_width // self.grid_size
        cell_size_h = available_height // self.grid_size
        self.cell_size = min(cell_size_w, cell_size_h)
        
        # Mở cửa sổ hiển thị với kích thước cố định 800x600
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Tom & Jerry: AI Escape")
        
        # Fonts cho HUD
        self.font_hud = pygame.font.SysFont("Courier New", 20, bold=True)
        self.font_hud_sm = pygame.font.SysFont("Courier New", 14, bold=True)
        self.font_thought = pygame.font.SysFont("Courier New", 16, bold=True)
        
        # Fonts cho Left Panel
        self.font_panel_title = pygame.font.SysFont("Courier New", 20, bold=True)
        self.font_panel_text = pygame.font.SysFont("Courier New", 15, bold=False)
        self.font_panel_small = pygame.font.SysFont("Courier New", 12, bold=False)
        
        # Level descriptions
        self.level_descriptions = {
            1: "Tom dang nau an\ntrong bep.\nCan than voi bep lua!",
            2: "Phong khach rong rai\nvoi nhieu vat can.\nTham do lam cham!",
            3: "Tren mai nha cheo leo.\nMan hinh tu dong cuon!",
            4: "Tren noc nha co trong luc.\nNhay va di chuyen kheo!",
            5: "San vuon day suong mu.\nTam nhin bi che kin!",
            6: "Nha kho day nguy hiem.\nDoi dau voi Boss!"
        }
        
        # Current level info for panel
        self.current_level_id = 1
        self.selected_algorithm = "BFS"  # Default algorithm
        self.auto_mode_status = ""  # Trạng thái chế độ tự động
        self.ai_stats = {
            'nodes_visited': 0,
            'path_length': 0,
            'time_taken': 0.0,
            'success': False
        }
        
        # Algorithm selection UI
        self.available_algos = []  # Danh sách thuật toán khả dụng cho level hiện tại
        self.algo_button_rects = {}  # Map: algo_name -> pygame.Rect
        self.hovered_algo = None  # Thuật toán đang hover

        # Sương mù (Fog effect)
        self.fog_surf = pygame.Surface((self.window_width * 2, self.window_height), pygame.SRCALPHA)
        # Tạo noise mờ mờ cho sương mù
        for _ in range(500):
            x = pygame.time.get_ticks() % 1000 + pygame.time.get_ticks() % 500  # just random looking seed
            pygame.draw.circle(self.fog_surf, (200, 210, 220, 8), 
                             (os.urandom(1)[0]*self.window_width*2//255, os.urandom(1)[0]*self.window_height//255), 
                             os.urandom(1)[0] % 60 + 20)

        # Xác định đường dẫn Assets
        self.assets_dir = str(ASSETS_DIR)

        # Tải background mặc định
        self.grass_img = None
        grass_path = os.path.join(self.assets_dir, "tiles", "GrassField.png")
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

        # Tải sprites Jerry - Standing
        self.jerry_standing_sprites = []
        jerry_standing_dir = os.path.join(self.assets_dir, "characters", "jerry", "Standing")
        if os.path.exists(jerry_standing_dir):
            jerry_files = sorted(glob.glob(os.path.join(jerry_standing_dir, "*.png")))
            for f in jerry_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size - 4, self.cell_size - 4))
                    self.jerry_standing_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Jerry Standing {f}: {e}")
        
        # Tải sprites Jerry - Running
        self.jerry_running_sprites = []
        jerry_running_dir = os.path.join(self.assets_dir, "characters", "jerry", "Running")
        if os.path.exists(jerry_running_dir):
            jerry_files = sorted(glob.glob(os.path.join(jerry_running_dir, "*.png")))
            for f in jerry_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size - 4, self.cell_size - 4))
                    self.jerry_running_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Jerry Running {f}: {e}")
        
        # Track Jerry's last action and facing direction
        self.jerry_last_action = None
        self.jerry_facing_right = True  # Default facing right

        # Tải sprites Tom - Standing
        self.tom_standing_sprites = []
        tom_standing_dir = os.path.join(self.assets_dir, "characters", "tom", "Standing")
        if os.path.exists(tom_standing_dir):
            tom_files = sorted(
                [f for f in glob.glob(os.path.join(tom_standing_dir, "*.png"))
                 if "East" not in f and "Up" not in f and "Down" not in f]
            )
            if not tom_files:
                tom_files = sorted(glob.glob(os.path.join(tom_standing_dir, "*.png")))
            for f in tom_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size * 2 - 4, self.cell_size * 2 - 4))
                    self.tom_standing_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Tom Standing {f}: {e}")

        # Tải sprites Tom - Running
        self.tom_running_sprites = []
        tom_running_dir = os.path.join(self.assets_dir, "characters", "tom", "Running")
        if os.path.exists(tom_running_dir):
            tom_files = sorted(
                [f for f in glob.glob(os.path.join(tom_running_dir, "*.png"))
                 if "East" not in f and "Up" not in f and "Down" not in f]
            )
            if not tom_files:
                tom_files = sorted(glob.glob(os.path.join(tom_running_dir, "*.png")))
            for f in tom_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size * 2 - 4, self.cell_size * 2 - 4))
                    self.tom_running_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Tom Running {f}: {e}")

        # Dự phòng cho code cũ
        self.tom_sprites = self.tom_standing_sprites if self.tom_standing_sprites else self.tom_running_sprites

        # Tải sprites Tom có hướng (Đông/Lên/Xuống)
        self.tom_standing_east = None
        self.tom_standing_up = None
        self.tom_standing_down = None
        self.tom_running_east = []
        self.tom_running_up = []
        self.tom_running_down = []
        
        tom_dir = os.path.join(self.assets_dir, "characters", "tom")
        tom_standing_dir = os.path.join(tom_dir, "Standing")
        tom_running_dir = os.path.join(tom_dir, "Running")
        
        if os.path.exists(tom_standing_dir):
            try:
                p_east = os.path.join(tom_standing_dir, "Tom_Standing_East.png")
                if os.path.exists(p_east):
                    self.tom_standing_east = pygame.transform.scale(pygame.image.load(p_east).convert_alpha(), (self.cell_size * 2 - 4, self.cell_size * 2 - 4))
                p_up = os.path.join(tom_standing_dir, "Tom_Standing_Up.png")
                if os.path.exists(p_up):
                    self.tom_standing_up = pygame.transform.scale(pygame.image.load(p_up).convert_alpha(), (self.cell_size * 2 - 4, self.cell_size * 2 - 4))
                p_down = os.path.join(tom_standing_dir, "Tom_Standing_Down.png")
                if os.path.exists(p_down):
                    self.tom_standing_down = pygame.transform.scale(pygame.image.load(p_down).convert_alpha(), (self.cell_size * 2 - 4, self.cell_size * 2 - 4))
            except Exception as e:
                print(f"[Renderer Warning] Loi load Tom standing huong: {e}")

        if os.path.exists(tom_running_dir):
            try:
                for i in range(1, 5):
                    pe = os.path.join(tom_running_dir, f"Tom_Running_East_{i}.png")
                    if os.path.exists(pe):
                        self.tom_running_east.append(pygame.transform.scale(pygame.image.load(pe).convert_alpha(), (self.cell_size * 2 - 4, self.cell_size * 2 - 4)))
                    pu = os.path.join(tom_running_dir, f"Tom_Running_Up_{i}.png")
                    if os.path.exists(pu):
                        self.tom_running_up.append(pygame.transform.scale(pygame.image.load(pu).convert_alpha(), (self.cell_size * 2 - 4, self.cell_size * 2 - 4)))
                    pd = os.path.join(tom_running_dir, f"Tom_Running_Down_{i}.png")
                    if os.path.exists(pd):
                        self.tom_running_down.append(pygame.transform.scale(pygame.image.load(pd).convert_alpha(), (self.cell_size * 2 - 4, self.cell_size * 2 - 4)))
            except Exception as e:
                print(f"[Renderer Warning] Loi load Tom running huong: {e}")

        # Tải sprites Spike
        self.spike_sprites = []
        spike_standing_dir = os.path.join(self.assets_dir, "characters", "spike", "Standing")
        if os.path.exists(spike_standing_dir):
            spike_files = sorted(glob.glob(os.path.join(spike_standing_dir, "*.png")))
            for f in spike_files:
                try:
                    img = pygame.image.load(f).convert_alpha()
                    img = pygame.transform.scale(img, (self.cell_size * 2 - 4, self.cell_size * 2 - 4))
                    self.spike_sprites.append(img)
                except Exception as e:
                    print(f"[Renderer Warning] Loi tai sprite Spike {f}: {e}")

    def load_level_assets(self, level_id):
        """Tai background va tile sprites rieng cho tung level."""
        # Sao chép các file ảnh sang tiles nếu chưa có
        for asset_name in ["chair_below", "chair_left", "chair_right", "clock_sand"]:
            src_path = os.path.join(self.assets_dir, "maps", "living_room", "living_room", f"{asset_name}.png")
            dst_path = os.path.join(self.assets_dir, "tiles", f"{asset_name}_tile.png")
            if os.path.exists(src_path) and not os.path.exists(dst_path):
                import shutil
                try:
                    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                    shutil.copy(src_path, dst_path)
                    print(f"[Renderer] Da sao chep {asset_name}.png sang tiles.")
                except Exception as e:
                    print(f"[Renderer Warning] Khong the sao chep {asset_name}: {e}")

        # Sao chép FullStove nếu chưa có
        src_stove = os.path.join(self.assets_dir, "maps", "Chicken_Room", "FullStove.png")
        dst_stove = os.path.join(self.assets_dir, "tiles", "FullStove.png")
        if os.path.exists(src_stove) and not os.path.exists(dst_stove):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_stove), exist_ok=True)
                shutil.copy(src_stove, dst_stove)
                print("[Renderer] Da sao chep FullStove.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep FullStove: {e}")

        # Sao chép DoubleDoor nếu chưa có
        src_door = os.path.join(self.assets_dir, "maps", "Chicken_Room", "DoubleDoor.png")
        dst_door = os.path.join(self.assets_dir, "tiles", "DoubleDoor.png")
        if os.path.exists(src_door) and not os.path.exists(dst_door):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_door), exist_ok=True)
                shutil.copy(src_door, dst_door)
                print("[Renderer] Da sao chep DoubleDoor.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep DoubleDoor: {e}")

        # Sao chép kitchen_table nếu chưa có
        src_table = os.path.join(self.assets_dir, "maps", "Chicken_Room", "table.png")
        dst_table = os.path.join(self.assets_dir, "tiles", "kitchen_table.png")
        if os.path.exists(src_table) and not os.path.exists(dst_table):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_table), exist_ok=True)
                shutil.copy(src_table, dst_table)
                print("[Renderer] Da sao chep table.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep kitchen_table: {e}")

        # Sao chép kitchen_furniture nếu chưa có
        src_fu = os.path.join(self.assets_dir, "maps", "Chicken_Room", "fu.png")
        dst_fu = os.path.join(self.assets_dir, "tiles", "kitchen_furniture.png")
        if os.path.exists(src_fu) and not os.path.exists(dst_fu):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_fu), exist_ok=True)
                shutil.copy(src_fu, dst_fu)
                print("[Renderer] Da sao chep fu.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep kitchen_furniture: {e}")

        # Sao chép kitchen_cupboard nếu chưa có
        src_cab = os.path.join(self.assets_dir, "maps", "Chicken_Room", "cab.png")
        dst_cab = os.path.join(self.assets_dir, "tiles", "kitchen_cupboard.png")
        if os.path.exists(src_cab) and not os.path.exists(dst_cab):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_cab), exist_ok=True)
                shutil.copy(src_cab, dst_cab)
                print("[Renderer] Da sao chep cab.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep kitchen_cupboard: {e}")

        # Sao chép sofa_white nếu chưa có
        src_sofa = os.path.join(self.assets_dir, "maps", "Chicken_Room", "sofa-white.png")
        dst_sofa = os.path.join(self.assets_dir, "tiles", "sofa_white.png")
        if os.path.exists(src_sofa) and not os.path.exists(dst_sofa):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_sofa), exist_ok=True)
                shutil.copy(src_sofa, dst_sofa)
                print("[Renderer] Da sao chep sofa-white.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep sofa_white: {e}")

        # Sao chép fridge nếu chưa có
        src_fri = os.path.join(self.assets_dir, "maps", "Chicken_Room", "fri.png")
        dst_fri = os.path.join(self.assets_dir, "tiles", "fridge.png")
        if os.path.exists(src_fri) and not os.path.exists(dst_fri):
            import shutil
            try:
                os.makedirs(os.path.dirname(dst_fri), exist_ok=True)
                shutil.copy(src_fri, dst_fri)
                print("[Renderer] Da sao chep fri.png sang tiles.")
            except Exception as e:
                print(f"[Renderer Warning] Khong the sao chep fridge: {e}")

        if self.current_level_id == level_id:
            return  # Da tai roi
        self.current_level_id = level_id
        self.level_tile_imgs = {}
        self.tile_grid = {}  # Map từ (row, col) -> tile_name
        
        # Load extracted sprites
        tiles_dir = os.path.join(self.assets_dir, 'tiles')
        if os.path.exists(tiles_dir):
            if not hasattr(self, 'orig_tile_imgs'):
                self.orig_tile_imgs = {}
            for filename in os.listdir(tiles_dir):
                if filename.endswith('.png'):
                    name = filename.replace('_tile.png', '').replace('.png', '')
                    img = pygame.image.load(os.path.join(tiles_dir, filename)).convert_alpha()
                    
                    # Tự động cắt bỏ lề trong suốt (transparent padding) để các sprite vừa khít với ô lưới
                    bbox = img.get_bounding_rect()
                    if bbox.width > 0 and bbox.height > 0:
                        img = img.subsurface(bbox).copy()
                        
                    self.orig_tile_imgs[name] = img.copy()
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
    
    def load_tile_grid_from_map(self, map_file_path):
        """Load tile grid mapping từ map JSON file."""
        import json
        from pathlib import Path
        
        try:
            with open(map_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            tilesets = data.get('tilesets', {})
            terrain = data['layers'][0]['data']
            
            self.tile_grid = {}
            for r, row in enumerate(terrain):
                for c, tile_id in enumerate(row):
                    tile_name = tilesets[str(tile_id)]['name']
                    self.tile_grid[(r, c)] = tile_name
        except Exception as e:
            print(f"[Renderer Warning] Could not load tile grid: {e}")
            self.tile_grid = {}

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
        # Tính toán tọa độ ô lưới thực tế
        c = (rect.left - self.left_panel_width) // max(self.cell_size, 1)
        r = rect.top // max(self.cell_size, 1)
        
        # Chon mau ban co (2 mau xen ke)
        if (c + r) % 2 == 0:
            self.screen.blit(self._floor_tile_1, rect.topleft)
        else:
            self.screen.blit(self._floor_tile_2, rect.topleft)
            
        # Sử dụng 1 hình ảnh stairs duy nhất cho cụm cầu thang 2x1 của Level 2
        if self.current_level_id == 2 and tile_name == 'stairs' and r == 1 and 10 <= c <= 11:
            if 'stairs' in self.level_tile_imgs:
                if c == 10:
                    # Vẽ nền sàn cho cả cụm 2x1 trước
                    for dc in range(2):
                        bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top, self.cell_size, self.cell_size)
                        if ((c + dc) + r) % 2 == 0:
                            self.screen.blit(self._floor_tile_1, bg_rect.topleft)
                        else:
                            self.screen.blit(self._floor_tile_2, bg_rect.topleft)
                    
                    # Vẽ cầu thang lớn đè lên (kích thước 2x1)
                    orig_img = getattr(self, 'orig_tile_imgs', {}).get('stairs', self.level_tile_imgs['stairs'])
                    large_stairs = pygame.transform.scale(
                        orig_img, 
                        (2 * self.cell_size, self.cell_size)
                    )
                    self.screen.blit(large_stairs, rect.topleft)
                return
            
        # Draw the specific tile sprite if it matches a JSON mapped name directly
        if tile_name and tile_name in self.level_tile_imgs:
            self.screen.blit(self.level_tile_imgs[tile_name], rect.topleft)
            return
        
        # Kitchen Stove for Level 1 (cost 3.0 = dangerous)
        if tile_name == 'trap' and 'stove' in self.level_tile_imgs and self.current_level_id == 1:
            self.screen.blit(self.level_tile_imgs['stove'], rect.topleft)
            return
        
        # Living Room Rug for Level 2 (cost 2.0)
        if tile_name == 'cost_2' and 'living_rug' in self.level_tile_imgs and self.current_level_id == 2:
            self.screen.blit(self.level_tile_imgs['living_rug'], rect.topleft)
            return
        # Stairs for Level 2 (cost 1.5)
        elif tile_name == 'roof' and 'stairs' in self.level_tile_imgs and self.current_level_id == 2:
            self.screen.blit(self.level_tile_imgs['stairs'], rect.topleft)
            return
        
        # Kiem tra xem co sprite cat san khong - Living Room Rug (old)
        if tile_name == 'cost_2' and 'rug' in self.level_tile_imgs and self.current_level_id == 2:
            self.screen.blit(self.level_tile_imgs['rug'], rect.topleft)
            return
        elif tile_name == 'cost_2' and 'red_carpet' in self.level_tile_imgs:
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
        row = rect.top // max(rect.height, 1)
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



    def draw_state(self, state: GameState, flip=True):
        """Ve trang thai tinh hien tai cua luoi len man hinh."""
        is_level_3 = (self.current_level_id == 3)
        ox = self.left_panel_width  # offset X cho grid (bảng trái)
        oy = 0  # offset Y cho grid (bắt đầu từ trên cùng)

        self.screen.fill(COLORS['background'])
        
        # Vẽ bảng thông tin bên trái
        self.draw_left_panel(state)
        
        # Ve luoi gach/nen (offset boi left_panel_width va hud_height)
        for r in range(state.grid_size):
            for c in range(state.grid_size):
                rect = pygame.Rect(ox + c * self.cell_size, oy + r * self.cell_size, self.cell_size, self.cell_size)
                if (r, c) in state.walls:
                    self._draw_wall_tile(rect, r, c, state)
                else:
                    cost = state.get_cost((r, c))
                    tile_name = None
                    if hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
                        tile_name = self.tile_grid[(r, c)]
                    
                    if not tile_name or tile_name not in self.level_tile_imgs:
                        tile_name = self._get_tile_name(cost)
                        
                    self.draw_walkable_tile(rect, cost, is_level_3=is_level_3, tile_name=tile_name)

        # Vẽ pho mát
        if state.cheese_pos:
            cheese_rect = pygame.Rect(ox + state.cheese_pos[1] * self.cell_size, 
                                      oy + state.cheese_pos[0] * self.cell_size, 
                                      self.cell_size, self.cell_size)
            self.draw_cheese(cheese_rect)

        # Vẽ Jerry với animation phù hợp
        jerry_center = (
            ox + state.jerry_pos[1] * self.cell_size + self.cell_size // 2,
            oy + state.jerry_pos[0] * self.cell_size + self.cell_size // 2
        )
        
        # Update thought bubble
        if hasattr(state, 'jerry_stunned_turns') and state.jerry_stunned_turns > 0:
            pygame.draw.circle(self.screen, (255, 255, 0), jerry_center, self.cell_size // 2 + 2, 2)
            self.jerry_thought = "Ouch! Dang bi choang..."
        elif state.is_win():
            self.jerry_thought = "Tuyet voi! Lay duoc pho mai roi!"
        else:
            thoughts = ["Pho mai o dau nhi...", "Phai can than!", "Di thoi nao!", "Gan toi roi..."]
            self.jerry_thought = thoughts[(state.turn // 3) % len(thoughts)]
        
        # Determine which sprites to use and facing direction
        is_moving = False
        
        if hasattr(state, 'last_action') and state.last_action is not None:
            from core.action import Action
            action = state.last_action
            
            # Update facing direction based on LEFT/RIGHT movement
            if action in [Action.LEFT, Action.JUMP_LEFT]:
                self.jerry_facing_right = False
                is_moving = True
            elif action in [Action.RIGHT, Action.JUMP_RIGHT]:
                self.jerry_facing_right = True
                is_moving = True
            elif action in [Action.UP, Action.DOWN, Action.JUMP]:
                is_moving = True
            elif action == Action.STAY:
                is_moving = False
            # If no action or None, not moving (default to standing)
        else:
            # No action recorded yet - default to standing
            is_moving = False
        
        # Select sprite set based on movement
        if is_moving and self.jerry_running_sprites:
            sprites = self.jerry_running_sprites
            frame_speed = 150  # Faster animation for running
        else:
            # Use standing sprites (default when not moving or at start)
            sprites = self.jerry_standing_sprites if self.jerry_standing_sprites else None
            frame_speed = 300  # Slower animation for standing
        
        # Draw Jerry sprite
        if sprites:
            frame_idx = (pygame.time.get_ticks() // frame_speed) % len(sprites)
            sprite = sprites[frame_idx]
            
            # Flip sprite horizontally if facing left
            if not self.jerry_facing_right:
                sprite = pygame.transform.flip(sprite, True, False)
            
            sprite_rect = sprite.get_rect(center=jerry_center)
            self.screen.blit(sprite, sprite_rect)
        else:
            # Fallback to simple circle if no sprites
            pygame.draw.circle(self.screen, COLORS['jerry'], jerry_center, self.cell_size // 2 - 4)

        # Vẽ Kẻ thù
        if hasattr(state, 'enemies') and state.enemies:
            for (eid, etype, epos, ehp) in state.enemies:
                if ehp <= 0: continue
                
                # Center offset for 2x2 size enemies
                if etype in ['tom', 'spike']:
                    enemy_center = (
                        ox + epos[1] * self.cell_size + self.cell_size,
                        oy + epos[0] * self.cell_size + self.cell_size
                    )
                else:
                    enemy_center = (
                        ox + epos[1] * self.cell_size + self.cell_size // 2,
                        oy + epos[0] * self.cell_size + self.cell_size // 2
                    )

                if etype == 'tom':
                    # Khởi tạo trạng thái di chuyển của enemy nếu chưa có
                    if not hasattr(self, 'enemy_last_pos'):
                        self.enemy_last_pos = {}
                    if not hasattr(self, 'enemy_dir'):
                        self.enemy_dir = {}
                    if not hasattr(self, 'enemy_running_ticks'):
                        self.enemy_running_ticks = {}

                    # Phát hiện dịch chuyển của enemy qua từng lượt để cập nhật hướng
                    prev_pos = self.enemy_last_pos.get(eid)
                    if prev_pos is not None and prev_pos != epos:
                        dr = epos[0] - prev_pos[0]
                        dc = epos[1] - prev_pos[1]
                        if dr > 0:
                            self.enemy_dir[eid] = 'S'  # Đi xuống
                        elif dr < 0:
                            self.enemy_dir[eid] = 'N'  # Đi lên
                        elif dc > 0:
                            self.enemy_dir[eid] = 'E'  # Đi sang phải
                        elif dc < 0:
                            self.enemy_dir[eid] = 'W'  # Đi sang trái
                        self.enemy_running_ticks[eid] = pygame.time.get_ticks()

                    self.enemy_last_pos[eid] = epos

                    # Xác định xem hiện tại có đang chạy không (trong vòng 800ms kể từ lần đi cuối)
                    now = pygame.time.get_ticks()
                    is_running = (now - self.enemy_running_ticks.get(eid, 0)) < 800
                    
                    # Cài đặt hướng quay mặt mặc định về phía Jerry khi bắt đầu game (chưa di chuyển)
                    if eid not in self.enemy_dir:
                        if state.jerry_pos[1] < epos[1]:
                            self.enemy_dir[eid] = 'W'
                        else:
                            self.enemy_dir[eid] = 'E'
                            
                    edir = self.enemy_dir.get(eid, 'E')

                    # Chọn danh sách sprite hoặc ảnh đơn dựa trên hướng và trạng thái chạy/đứng
                    sprites = []
                    flip_x = False

                    if is_running:
                        if edir == 'E':
                            sprites = self.tom_running_east
                        elif edir == 'W':
                            sprites = self.tom_running_east
                            flip_x = True
                        elif edir == 'N':
                            sprites = self.tom_running_up
                        elif edir == 'S':
                            sprites = self.tom_running_down

                        # Dự phòng nếu không có sprite hướng cụ thể
                        if not sprites:
                            sprites = self.tom_running_sprites if self.tom_running_sprites else self.tom_sprites
                            if edir == 'W':
                                flip_x = True
                    else:
                        # Trạng thái đứng yên (chạy hoạt ảnh thở/chớp mắt gồm nhiều frame cho Đông/Tây, và ảnh tĩnh cho Nam/Bắc)
                        if edir == 'E':
                            sprites = self.tom_standing_sprites
                        elif edir == 'W':
                            sprites = self.tom_standing_sprites
                            flip_x = True
                        elif edir == 'N':
                            sprites = [self.tom_standing_up] if self.tom_standing_up else self.tom_standing_sprites
                        elif edir == 'S':
                            sprites = [self.tom_standing_down] if self.tom_standing_down else self.tom_standing_sprites

                        # Dự phòng
                        if not sprites:
                            sprites = self.tom_sprites
                            if edir == 'W':
                                flip_x = True

                    # Vẽ sprite
                    if sprites:
                        frame_idx = (pygame.time.get_ticks() // 150) % len(sprites)
                        sprite = sprites[frame_idx]
                        if flip_x:
                            sprite = pygame.transform.flip(sprite, True, False)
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
                    (ox + column * self.cell_size, oy + row * self.cell_size),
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
        ox = self.left_panel_width  # Bắt đầu sau bảng trái
        w = self.grid_size * self.cell_size
        # Draw semi-transparent HUD overlay
        overlay = pygame.Surface((w, self.hud_height), pygame.SRCALPHA)
        overlay.fill((15, 15, 20, 160)) # Semi-transparent dark background
        self.screen.blit(overlay, (ox, 0))
        
        pygame.draw.line(self.screen, (80, 80, 100, 150), (ox, self.hud_height - 1), (ox + w, self.hud_height - 1), 2)

        # Level name
        lvl_name = self.LEVEL_NAMES.get(self.current_level_id, f"Level {self.current_level_id}")
        lvl_text = self.font_hud.render(f"LEVEL {self.current_level_id}: {lvl_name}", True, (0, 229, 255))
        self.screen.blit(lvl_text, (ox + 15, 8))

        # HP hearts
        hp = state.jerry_hp
        max_hp = state.jerry_max_hp
        heart_x = ox + 15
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
        self.screen.blit(turn_text, (ox + w - turn_text.get_width() - 15, 8))
        score_text = self.font_hud.render(f"Score: {state.score}", True, (255, 215, 0))
        self.screen.blit(score_text, (ox + w - score_text.get_width() - 15, 38))

        # Boss HP bar (Level 6)
        if hasattr(state, 'enemies') and state.enemies:
            for (eid, etype, epos, ehp) in state.enemies:
                if etype in ['vacuum_boss', 'tom', 'enemy_adversarial'] and ehp > 0:
                    bar_w = 150
                    bar_x = ox + w // 2 - bar_w // 2
                    bar_y = 55
                    boss_label = self.font_hud_sm.render("BOSS", True, (255, 100, 100))
                    self.screen.blit(boss_label, (bar_x, bar_y - 14))
                    pygame.draw.rect(self.screen, (60, 20, 20), (bar_x, bar_y, bar_w, 12))
                    fill_w = int(bar_w * ehp / 10)
                    pygame.draw.rect(self.screen, (220, 40, 40), (bar_x, bar_y, fill_w, 12))
                    pygame.draw.rect(self.screen, (255, 80, 80), (bar_x, bar_y, bar_w, 12), 1)

    def draw_left_panel(self, state, is_benchmark=False):
        """Vẽ bảng thông tin bên trái với thông tin game, điều khiển AI và hướng dẫn."""
        panel_width = self.left_panel_width
        panel_height = self.window_height
        
        # Background cho panel
        panel_rect = pygame.Rect(0, 0, panel_width, panel_height)
        pygame.draw.rect(self.screen, (20, 20, 25), panel_rect)
        pygame.draw.line(self.screen, (60, 60, 70), (panel_width - 1, 0), (panel_width - 1, panel_height), 2)
        
        y_offset = 10
        padding_x = 10
        mouse_pos = pygame.mouse.get_pos()
        
        # ===== PHẦN 1: THÔNG TIN GAME =====
        section_title = self.font_panel_title.render("THONG TIN GAME", True, (0, 229, 255))
        self.screen.blit(section_title, (padding_x, y_offset))
        y_offset += 30
        
        # Tên màn
        level_name = self.LEVEL_NAMES.get(self.current_level_id, f"Level {self.current_level_id}")
        level_text = self.font_panel_text.render(f"Man: {level_name}", True, (200, 200, 210))
        self.screen.blit(level_text, (padding_x + 5, y_offset))
        y_offset += 24
        
        # Mô tả màn
        desc = self.level_descriptions.get(self.current_level_id, "")
        desc_lines = desc.split('\n')
        for line in desc_lines:
            desc_surf = self.font_panel_small.render(line, True, (150, 150, 160))
            self.screen.blit(desc_surf, (padding_x + 5, y_offset))
            y_offset += 16
        
        y_offset += 15
        pygame.draw.line(self.screen, (60, 60, 70), (padding_x, y_offset), (panel_width - padding_x, y_offset), 1)
        y_offset += 18
        
        # ===== PHẦN 2: BẢNG ĐIỀU KHIỂN AI =====
        ai_title = self.font_panel_title.render("DIEU KHIEN AI", True, (255, 193, 7))
        self.screen.blit(ai_title, (padding_x, y_offset))
        y_offset += 28
        
        # Label thuật toán + hướng dẫn
        algo_label = self.font_panel_small.render("Chọn thuật toán (F1):", True, (180, 180, 190))
        self.screen.blit(algo_label, (padding_x + 5, y_offset))
        y_offset += 12

        
        # Vẽ nút bấm thuật toán interactive
        self.algo_button_rects = {}
        btn_width = panel_width - padding_x * 2 - 10
        btn_height = 28
        btn_spacing = 6
        
        for algo_name in self.available_algos:
            btn_rect = pygame.Rect(padding_x + 5, y_offset, btn_width, btn_height)
            self.algo_button_rects[algo_name] = btn_rect
            
            is_selected = (algo_name == self.selected_algorithm)
            is_hovered = btn_rect.collidepoint(mouse_pos)
            
            # Màu nền nút
            if is_selected:
                bg_color = (0, 60, 80)  # Cyan tối cho nút active
                border_color = (0, 229, 255)  # Cyan neon viền
                text_color = (0, 229, 255)  # Cyan neon text
                # Glow effect cho nút active
                glow_surf = pygame.Surface((btn_width + 4, btn_height + 4), pygame.SRCALPHA)
                glow_surf.fill((0, 229, 255, 25))
                self.screen.blit(glow_surf, (btn_rect.x - 2, btn_rect.y - 2))
            elif is_hovered:
                bg_color = (50, 30, 60)  # Tím nhạt khi hover
                border_color = (255, 64, 129)  # Hồng neon viền
                text_color = (255, 64, 129)  # Hồng neon text
            else:
                bg_color = (30, 28, 42)  # Tối mờ
                border_color = (60, 58, 75)  # Viền mờ
                text_color = (170, 170, 180)  # Text mờ
            
            # Vẽ nền nút
            pygame.draw.rect(self.screen, bg_color, btn_rect, border_radius=4)
            # Vẽ viền nút
            pygame.draw.rect(self.screen, border_color, btn_rect, 1, border_radius=4)
            
            # Icon chỉ báo thuật toán đang chọn
            if is_selected:
                indicator = self.font_panel_text.render(">", True, text_color)
                self.screen.blit(indicator, (btn_rect.x + 6, btn_rect.y + 4))
                algo_text_surf = self.font_panel_text.render(algo_name, True, text_color)
                self.screen.blit(algo_text_surf, (btn_rect.x + 20, btn_rect.y + 4))
            else:
                algo_text_surf = self.font_panel_text.render(algo_name, True, text_color)
                self.screen.blit(algo_text_surf, (btn_rect.x + 10, btn_rect.y + 4))
            
            y_offset += btn_height + btn_spacing

        
        y_offset += 8
        
        # Hiển thị trạng thái AUTO nếu đang bật
        if self.auto_mode_status:
            auto_surf = pygame.Surface((btn_width, 20), pygame.SRCALPHA)
            auto_surf.fill((255, 215, 0, 30))
            self.screen.blit(auto_surf, (padding_x + 5, y_offset))
            auto_text = self.font_panel_small.render(self.auto_mode_status, True, (255, 215, 0))
            self.screen.blit(auto_text, (padding_x + 10, y_offset + 3))
            y_offset += 22
        
        # Thống kê AI (nếu có)
        if is_benchmark and hasattr(self, 'ai_stats') and ('status' in self.ai_stats or self.ai_stats['nodes_visited'] > 0 or self.ai_stats['success'] or self.ai_stats.get('status') == 'STUCK'):
            y_offset += 3
            stats_title = self.font_panel_small.render("Thong ke AI:", True, (0, 229, 255))
            self.screen.blit(stats_title, (padding_x + 5, y_offset))
            y_offset += 16
            
            # Thuật toán đang chạy
            algo_val = getattr(self, 'selected_algorithm', 'Unknown')
            algo_text = self.font_panel_small.render(f"Thuat toan: {algo_val}", True, (255, 193, 7))
            self.screen.blit(algo_text, (padding_x + 10, y_offset))
            y_offset += 14
            
            # Nhóm thuật toán
            if self.ai_stats.get('group'):
                group_val = self.ai_stats['group']
                group_text = self.font_panel_small.render(f"Nhom: {group_val}", True, (255, 193, 7))
                self.screen.blit(group_text, (padding_x + 10, y_offset))
                y_offset += 14
            
            # Trạng thái
            status_val = self.ai_stats.get('status', 'FINISHED' if self.ai_stats.get('success') else 'UNKNOWN')
            status_color = (100, 255, 100) if status_val == "FINISHED" else ((255, 64, 129) if status_val == "STUCK" else (255, 193, 7))
            status_text = self.font_panel_small.render(f"Trang thai: {status_val}", True, status_color)
            self.screen.blit(status_text, (padding_x + 10, y_offset))
            y_offset += 14

            # Số nút đã duyệt
            nodes_val = self.ai_stats.get('nodes_visited_str', self.ai_stats.get('nodes_visited', 0))
            nodes_text = self.font_panel_small.render(f"Nut duyet: {nodes_val}", True, (150, 150, 160))
            self.screen.blit(nodes_text, (padding_x + 10, y_offset))
            y_offset += 14
            
            # Độ dài đường
            path_val = self.ai_stats.get('path_length_str', self.ai_stats.get('path_length', 'N/A') if self.ai_stats.get('success') else 'N/A')
            path_text = self.font_panel_small.render(f"Do dai path: {path_val}", True, (150, 150, 160))
            self.screen.blit(path_text, (padding_x + 10, y_offset))
            y_offset += 14
            
            # Thời gian
            time_text = self.font_panel_small.render(f"Thoi gian: {self.ai_stats['time_taken']:.2f}s", True, (150, 150, 160))
            self.screen.blit(time_text, (padding_x + 10, y_offset))
            y_offset += 14
            
            # Kết quả chung
            if self.ai_stats['success']:
                result_text = self.font_panel_small.render("Ket qua: THANH CONG", True, (100, 255, 100))
            else:
                result_text = self.font_panel_small.render("Ket qua: THAT BAI", True, (255, 64, 129))
            self.screen.blit(result_text, (padding_x + 10, y_offset))
            y_offset += 18
        
        y_offset += 12
        pygame.draw.line(self.screen, (60, 60, 70), (padding_x, y_offset), (panel_width - padding_x, y_offset), 1)
        y_offset += 16
        
        # ===== PHẦN 3: HƯỚNG DẪN PHÍM =====
        # Title với icon "+"
        plus_icon = self.font_panel_text.render("+", True, (255, 100, 150))
        self.screen.blit(plus_icon, (padding_x, y_offset))
        guide_title = self.font_panel_title.render("HUONG DAN", True, (255, 100, 150))
        self.screen.blit(guide_title, (padding_x + 16, y_offset))
        y_offset += 24
        
        # --- Helper: vẽ key cap badge ---
        def draw_keycap(x, y, text, w=34, h=28):
            """Vẽ một phím bấm dạng keycap với viền và nền tối."""
            key_rect = pygame.Rect(x, y, w, h)
            # Nền tối
            pygame.draw.rect(self.screen, (40, 38, 50), key_rect, border_radius=5)
            # Viền sáng nhẹ
            pygame.draw.rect(self.screen, (80, 78, 95), key_rect, 1, border_radius=5)
            # Highlight trên cùng (giả 3D)
            pygame.draw.line(self.screen, (95, 93, 110), 
                           (x + 4, y + 1), (x + w - 4, y + 1), 1)
            # Text (dùng font lớn hơn)
            key_text = self.font_panel_title.render(text, True, (210, 205, 190))
            text_rect = key_text.get_rect(center=(x + w // 2, y + h // 2))
            self.screen.blit(key_text, text_rect)
            return key_rect
        
        # --- Arrow keys layout (cross pattern) ---
        arrow_x = padding_x + 5
        ks = 34  # key size
        kh = 28  # key height
        gap = 3  # gap giữa các phím
        
        # Hàng 1: ↑ (giữa)
        draw_keycap(arrow_x + ks + gap, y_offset, "↑", ks, kh)
        y_offset += kh + gap
        
        # Hàng 2: ← ↓ →
        draw_keycap(arrow_x, y_offset, "←", ks, kh)
        draw_keycap(arrow_x + ks + gap, y_offset, "↓", ks, kh)
        draw_keycap(arrow_x + (ks + gap) * 2, y_offset, "→", ks, kh)
        
        # Label "Di chuyển" bên phải arrow keys (căn thẳng hàng với các label bên dưới ở cột x = arrow_x + 115)
        move_label = self.font_panel_text.render("Di chuyen", True, (150, 150, 160))
        self.screen.blit(move_label, (arrow_x + 115, y_offset + 6))
        y_offset += kh + gap + 10
        
        # --- Function keys ---
        fn_controls = [
            ("F1", "Doi thuat toan"),
            ("F3", "Tan cong AI"),
            ("F4", "Tu dong di"),
            ("ESC", "Thoat/Menu"),
            ("R", "Reset màn"),
        ]
        
        for key_label, desc_text in fn_controls:
            # Đồng bộ chiều rộng nút chức năng (ESC có chiều rộng lớn nhất là 3 chữ cái, chọn 54)
            key_w = 54
            draw_keycap(arrow_x + 18, y_offset, key_label, key_w, kh)  # Thụt lề nhẹ để cân đối với cụm arrow keys
            
            # Label mô tả thẳng hàng với cột bên phải ở x = arrow_x + 115
            desc_surf = self.font_panel_text.render(desc_text, True, (150, 150, 160))
            self.screen.blit(desc_surf, (arrow_x + 115, y_offset + 7))
            y_offset += ks - 4 + gap + 4

    def draw_bottom_panel(self, state: GameState):
        """Vẽ panel dưới cùng hiển thị suy nghĩ của Jerry."""
        ox = self.left_panel_width  # Bắt đầu sau bảng trái
        w = self.grid_size * self.cell_size
        panel_y = self.grid_size * self.cell_size
        panel_rect = pygame.Rect(ox, panel_y, w, self.bottom_height)
        pygame.draw.rect(self.screen, (15, 15, 20), panel_rect)
        pygame.draw.line(self.screen, (80, 80, 100), (ox, panel_y), (ox + w, panel_y), 2)

        # Jerry icon + thought bubble
        jerry_label = self.font_hud_sm.render("Jerry:", True, (139, 69, 19))
        self.screen.blit(jerry_label, (ox + 15, panel_y + 8))
        
        # Thought text with typing animation
        chars_shown = min(len(self.jerry_thought), (pygame.time.get_ticks() // 50) % (len(self.jerry_thought) + 20))
        display_text = self.jerry_thought[:chars_shown]
        thought_surf = self.font_thought.render(f'"{display_text}"', True, (180, 200, 180))
        self.screen.blit(thought_surf, (ox + 80, panel_y + 8))
        panel_y = panel_y  # used above

        # (Removed hint as per request)

    def _draw_wall_tile(self, rect, r, c, state):
        """Ve o tuong/chuong ngai vat bang sprite hoac fallback."""
        lvl = self.current_level_id
        
        # Kiểm tra nếu ô này là FullStove 3x2 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'FullStove' and r in [0, 1] and 8 <= c <= 10:
                if 'FullStove' in self.level_tile_imgs:
                    if r == 0 and c == 8:
                        # Vẽ nền sàn cho cả cụm 3x2 trước
                        for dr in range(2):
                            for dc in range(3):
                                bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                                self._draw_bg_tile(bg_rect)
                        
                        # Vẽ FullStove lớn đè lên (kích thước 3x2)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('FullStove', self.level_tile_imgs['FullStove'])
                        large_stove = pygame.transform.scale(
                            orig_img, 
                            (3 * self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_stove, rect.topleft)
                    return
        # Kiểm tra nếu ô này là fern_plant 1x2 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'fern_plant' and r in [0, 1] and c in [7, 11]:
                if 'fern_plant' in self.level_tile_imgs:
                    if r == 0:
                        # Vẽ nền sàn cho cả cụm 1x2 trước
                        for dr in range(2):
                            bg_rect = pygame.Rect(rect.left, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                            self._draw_bg_tile(bg_rect)
                        
                        # Vẽ cây lớn đè lên (kích thước 1x2)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('fern_plant', self.level_tile_imgs['fern_plant'])
                        large_plant = pygame.transform.scale(
                            orig_img, 
                            (self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_plant, rect.topleft)
                    return

        # Kiểm tra nếu ô này là sofa_white 3x2 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'sofa_white' and r in [12, 13] and 6 <= c <= 8:
                if 'sofa_white' in self.level_tile_imgs:
                    if r == 12 and c == 6:
                        # Vẽ nền sàn cho cả cụm 3x2 trước
                        for dr in range(2):
                            for dc in range(3):
                                bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                                self._draw_bg_tile(bg_rect)
                        
                        # Vẽ sofa_white lớn đè lên (kích thước 3x2)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('sofa_white', self.level_tile_imgs['sofa_white'])
                        large_sofa = pygame.transform.scale(
                            orig_img, 
                            (3 * self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_sofa, rect.topleft)
                    return

        # Kiểm tra nếu ô này là fridge 1x2 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'fridge' and r in [3, 4] and c == 13:
                if 'fridge' in self.level_tile_imgs:
                    if r == 3 and c == 13:
                        # Vẽ nền sàn cho cả cụm 1x2 trước
                        for dr in range(2):
                            bg_rect = pygame.Rect(rect.left, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                            self._draw_bg_tile(bg_rect)
                        
                        # Vẽ fridge lớn đè lên (kích thước 1x2)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('fridge', self.level_tile_imgs['fridge'])
                        large_fridge = pygame.transform.scale(
                            orig_img, 
                            (self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_fridge, rect.topleft)
                    return

        # Kiểm tra nếu ô này là DoubleDoor 2x3 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'DoubleDoor' and r in [12, 13, 14] and 12 <= c <= 13:
                if 'DoubleDoor' in self.level_tile_imgs:
                    if r == 12 and c == 12:
                        # Vẽ nền sàn cho cả cụm 2x3 trước
                        for dr in range(3):
                            for dc in range(2):
                                bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                                self._draw_bg_tile(bg_rect)
                        
                        # Vẽ DoubleDoor lớn đè lên (kích thước 2x3)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('DoubleDoor', self.level_tile_imgs['DoubleDoor'])
                        large_door = pygame.transform.scale(
                            orig_img, 
                            (2 * self.cell_size, 3 * self.cell_size)
                        )
                        self.screen.blit(large_door, rect.topleft)
                    return

        # Kiểm tra nếu ô này là kitchen_table 5x4 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'kitchen_table' and r in [5, 6, 7, 8] and 5 <= c <= 9:
                if 'kitchen_table' in self.level_tile_imgs:
                    if r == 5 and c == 6:  # Sử dụng ô (5, 6) làm trigger vẽ (lùi lại 1 ô sang trái)
                        # Vẽ nền sàn cho cả cụm 5x4 trước (trừ 4 ô góc là tường)
                        for dr in range(4):
                            for dc in range(5):
                                if (dr == 0 and dc == 0) or (dr == 0 and dc == 4) or (dr == 3 and dc == 0) or (dr == 3 and dc == 4):
                                    continue
                                bg_rect = pygame.Rect(rect.left - self.cell_size + dc * self.cell_size, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                                self._draw_bg_tile(bg_rect)
                        
                        # Vẽ kitchen_table lớn đè lên (kích thước 5x4, bắt đầu vẽ từ cột 5)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('kitchen_table', self.level_tile_imgs['kitchen_table'])
                        large_table = pygame.transform.scale(
                            orig_img, 
                            (5 * self.cell_size, 4 * self.cell_size)
                        )
                        self.screen.blit(large_table, (rect.left - self.cell_size, rect.top))
                    return

        # Kiểm tra nếu ô này là kitchen_furniture 4x1 của Level 1
        if lvl == 1 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'kitchen_furniture' and r == 0 and 4 <= c <= 7:
                if 'kitchen_furniture' in self.level_tile_imgs:
                    if r == 0 and c == 4:
                        # Vẽ nền sàn cho cả cụm 4x1 trước
                        for dc in range(4):
                            bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top, self.cell_size, self.cell_size)
                            self._draw_bg_tile(bg_rect)
                        
                        # Vẽ kitchen_furniture lớn đè lên (kích thước 4x1)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('kitchen_furniture', self.level_tile_imgs['kitchen_furniture'])
                        large_fu = pygame.transform.scale(
                            orig_img, 
                            (4 * self.cell_size, self.cell_size)
                        )
                        self.screen.blit(large_fu, rect.topleft)
                    return

        # Kiểm tra nếu ô này nằm trong cụm ghế 4x2 hoặc lò sưởi 5x2 của Level 2
        if lvl == 2 and hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            if tile_name == 'chair' and r in [8, 9] and 5 <= c <= 9:
                if 'chair_below' in self.level_tile_imgs:
                    if r == 8 and c == 5:
                        # Vẽ nền sàn cho cả cụm 5x2 trước
                        for dr in range(2):
                            for dc in range(5):
                                bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                                self._draw_bg_tile(bg_rect)
                        
                        # Vẽ ghế lớn đè lên
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('chair_below', self.level_tile_imgs['chair_below'])
                        large_chair = pygame.transform.scale(
                            orig_img, 
                            (5 * self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_chair, rect.topleft)
                    return
            elif tile_name == 'stove_pipe' and r in [1, 2] and 5 <= c <= 9:
                if 'stove_pipe' in self.level_tile_imgs:
                    if r == 1 and c == 5:
                        # Vẽ nền sàn cho cả cụm 5x2 trước
                        for dr in range(2):
                            for dc in range(5):
                                bg_rect = pygame.Rect(rect.left + dc * self.cell_size, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                                self._draw_bg_tile(bg_rect)
                        
                        # Vẽ lò sưởi lớn đè lên
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('stove_pipe', self.level_tile_imgs['stove_pipe'])
                        large_stove = pygame.transform.scale(
                            orig_img, 
                            (5 * self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_stove, rect.topleft)
                    return
            elif tile_name == 'piano' and r in [4, 5, 6, 7] and c == 13:
                if 'piano' in self.level_tile_imgs:
                    if r == 4:
                        # Vẽ nền sàn cho cả cụm 1x4 trước
                        for dr in range(4):
                            bg_rect = pygame.Rect(rect.left, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                            self._draw_bg_tile(bg_rect)
                        
                        # Vẽ piano lớn đè lên (kích thước 1x4)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('piano', self.level_tile_imgs['piano'])
                        large_piano = pygame.transform.scale(
                            orig_img, 
                            (self.cell_size, 4 * self.cell_size)
                        )
                        self.screen.blit(large_piano, rect.topleft)
                    return
            elif tile_name == 'wall_clock' and r in [1, 2] and c in [3, 13]:
                if 'clock_sand' in self.level_tile_imgs:
                    if r == 1:
                        # Vẽ nền sàn cho cả cụm 1x2 trước
                        for dr in range(2):
                            bg_rect = pygame.Rect(rect.left, rect.top + dr * self.cell_size, self.cell_size, self.cell_size)
                            self._draw_bg_tile(bg_rect)
                        
                        # Vẽ đồng hồ cát lớn đè lên (kích thước 1x2)
                        orig_img = getattr(self, 'orig_tile_imgs', {}).get('clock_sand', self.level_tile_imgs['clock_sand'])
                        large_clock = pygame.transform.scale(
                            orig_img, 
                            (self.cell_size, 2 * self.cell_size)
                        )
                        self.screen.blit(large_clock, rect.topleft)
                    return

        # Luôn vẽ nền sàn (floor) trước để các sprite có nền trong suốt không bị đen
        self._draw_bg_tile(rect)
        
        # Check tile_grid for the tile name at this position
        if hasattr(self, 'tile_grid') and (r, c) in self.tile_grid:
            tile_name = self.tile_grid[(r, c)]
            
            # Sử dụng ghế hướng trái (chair_left) hoặc hướng phải (chair_right) cho cụm ghế hai bên thảm
            if lvl == 2 and tile_name == 'chair' and r in [4, 5, 6]:
                if c == 3 and 'chair_left' in self.level_tile_imgs:
                    self.screen.blit(self.level_tile_imgs['chair_left'], rect.topleft)
                    return
                elif c == 11 and 'chair_right' in self.level_tile_imgs:
                    self.screen.blit(self.level_tile_imgs['chair_right'], rect.topleft)
                    return
            
            if tile_name in self.level_tile_imgs:
                self.screen.blit(self.level_tile_imgs[tile_name], rect.topleft)
                return
        
        # Level-specific fallback sprites (for special positioning)
        if lvl == 2:
            # Living room assets
            if 'cabinet' in self.level_tile_imgs and (r, c) in [(1, 3), (1, 13)]:
                self.screen.blit(self.level_tile_imgs['cabinet'], rect.topleft)
                return
        elif lvl == 5 and 'bush' in self.level_tile_imgs:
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
    
    def set_algorithm(self, algorithm_name: str):
        """Cập nhật thuật toán AI đang chọn."""
        self.selected_algorithm = algorithm_name
    
    def set_available_algorithms(self, algos: list):
        """Cập nhật danh sách thuật toán khả dụng cho level hiện tại."""
        self.available_algos = list(algos)
        # Nếu thuật toán hiện tại không có trong danh sách mới, chọn thuật toán đầu
        if self.selected_algorithm not in self.available_algos and self.available_algos:
            self.selected_algorithm = self.available_algos[0]
    
    def get_clicked_algorithm(self, mouse_pos) -> str:
        """Kiểm tra xem click có trúng nút thuật toán nào không.
        
        Returns:
            str: Tên thuật toán nếu click trúng, None nếu không.
        """
        for algo_name, rect in self.algo_button_rects.items():
            if rect.collidepoint(mouse_pos):
                return algo_name
        return None
    
    def set_auto_mode_status(self, status: str):
        """Cập nhật trạng thái chế độ tự động."""
        self.auto_mode_status = status
    
    def update_ai_stats(self, nodes_visited: int, path_length: int, time_taken: float, success: bool):
        """Cập nhật thống kê sau khi chạy AI."""
        self.ai_stats['nodes_visited'] = nodes_visited
        self.ai_stats['path_length'] = path_length
        self.ai_stats['time_taken'] = time_taken
        self.ai_stats['success'] = success
    
    def reset_ai_stats(self):
        """Reset thống kê AI."""
        self.ai_stats = {
            'nodes_visited': 0,
            'path_length': 0,
            'time_taken': 0.0,
            'success': False
        }

    def draw_visited_cells(self, visited_cells: list, flip=True):
        """Chức năng vẽ đè các màu sắc loang mờ nhạt dần lên các ô đã duyệt qua."""
        ox = self.left_panel_width  # offset X cho grid
        oy = 0                      # offset Y cho grid (bắt đầu từ trên cùng)
        total = len(visited_cells)
        for i, (r, c) in enumerate(visited_cells):
            if (r, c) == visited_cells[-1]: 
                color = (255, 235, 59, 180)  # Màu vàng sáng cho điểm quét hiện tại
            else:
                intensity = 0.3 + 0.7 * (i / max(1, total - 1))
                color = (0, 150, 136, int(120 * intensity))  # Lớp phủ Teal bán trong suốt
                         
            surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
            surf.fill(color)
            self.screen.blit(surf, (ox + c * self.cell_size, oy + r * self.cell_size))
            
        if flip:
            pygame.display.flip()

    def draw_path(self, path: list, flip=True):
        """Vẽ một đường dẫn màu xanh lá cây với các nút nhấn tròn."""
        if not path or len(path) < 2:
            return
        
        ox = self.left_panel_width  # offset X cho grid
        oy = 0                      # offset Y cho grid (bắt đầu từ trên cùng)
        points = []
        for r, c in path:
            center_x = ox + c * self.cell_size + self.cell_size // 2
            center_y = oy + r * self.cell_size + self.cell_size // 2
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
