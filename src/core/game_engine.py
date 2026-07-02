import os
import random
from dataclasses import replace

from core.action import Action
from core.boss_logic import BossLogic
from core.environment import ACTION_DELTAS
from core.game_state import GameState
from maps.map_loader import GameMap


# Danh sách TẤT CẢ các loại quái vật có trong game
ENEMY_TYPES = {"tom", "spike", "vacuum_boss", "enemy_adversarial"}

# Nhóm quái vật "Khôn": Bọn này có khả năng tự động dò đường (đánh hơi) rượt theo Jerry
CHASER_TYPES = {"tom", "vacuum_boss", "enemy_adversarial"}

# Nhóm quái vật "Khổng lồ": Bọn này mập hơn bình thường, chiếm tới 4 ô vuông (2x2) trên bản đồ
TWO_BY_TWO_TYPES = {"tom", "spike"}


class GameEngine:
    def __init__(self, map_file: str, seed: int = 0, enable_wind: bool = True):
        """Khởi tạo Động cơ Game (Game Engine) lần đầu tiên"""
        self.map_dir = os.path.dirname(os.path.abspath(map_file)) # Lấy đường dẫn thư mục chứa bản đồ
        self._rng = random.Random(seed) # Khởi tạo máy tạo số ngẫu nhiên (dùng để tung xúc xắc)
        self.enable_wind = enable_wind  # Bật/tắt tính năng Gió thổi (trượt ngã)
        self.spike_patrol_path = []     # Khởi tạo mảng rỗng để chứa đường đi của chó Spike
        self.load_level(map_file)       # Bắt tay vào nạp bản đồ

    def load_level(self, map_file: str):
        """Đọc bản đồ từ file JSON và dọn dẹp hiện trường chuẩn bị cho ván game mới."""
        self.current_map_file = map_file
        self.game_map = GameMap(map_file) # Phân tích file JSON thành bản đồ
        
        # Tìm tọa độ xuất phát của diễn viên chính (Jerry) và phần thưởng (Phô mai)
        jerry = self._first_entity("jerry")
        cheese = self._first_entity("cheese")
        self.spike_patrol_path = self._load_spike_patrol_path() # Vẽ sẵn đường đi tuần của chó Spike

        # Quét bản đồ để tìm Tường (không đi được) và Điểm trừ thể lực (costs)
        state_grid_size = max(self.game_map.width, self.game_map.height)
        walls, costs = self._visible_tiles(state_grid_size)
        fog_cells = self._load_fog_cells() # Tính toán các đám sương mù
        
        # Gom tất cả quái vật (Tom, Boss) lại thành một danh sách
        enemies = tuple(
            (entity.id, entity.type, self._entity_pos(entity), entity.properties.get("hp", 3))
            for entity in self.game_map.entities
            if entity.type in ENEMY_TYPES
        )

        # Chụp "Bức Ảnh Hiện Trường" (GameState) đầu tiên của ván đấu
        self.state = GameState(
            jerry_pos=self._entity_pos(jerry),
            jerry_hp=3, # Jerry lúc nào cũng bắt đầu với 3 cục máu
            jerry_max_hp=3,
            jerry_stunned_turns=0,
            enemies=enemies,
            walls=frozenset(walls),
            cheese_pos=self._entity_pos(cheese),
            grid_size=state_grid_size,
            costs=costs,
            fog_cells=frozenset(fog_cells),
            vision_radius=int(self.game_map.env_params.get("vision_radius", 2)),
        )
        self.game_over = self.state.is_win() or self.state.is_lose()

    def _first_entity(self, entity_type: str):
        """Tìm thực thể (nhân vật/vật phẩm) đầu tiên có tên trùng khớp trên bản đồ"""
        entities = self.game_map.get_entity_by_type(entity_type)
        return entities[0] if entities else None # Nếu tìm thấy thì trả về cái đầu tiên, không thì báo None

    @staticmethod
    def _entity_pos(entity):
        """Hàm công cụ: Trích xuất tọa độ (Hàng, Cột) hay (Y, X) của một thực thể"""
        return (entity.y, entity.x) if entity else (0, 0)

    def _is_platformer_level(self) -> bool:
        """Hỏi xem màn chơi này có phải là thể loại nhảy nhót (có trọng lực) hay không?"""
        return bool(self.game_map.env_params.get("gravity"))

    def _visible_tiles(self, grid_size: int):
        """Quét toàn bộ ma trận bản đồ để Gom Tường và Tính Điểm Thể Lực (Cost)"""
        walls = set() # Cái rổ chứa tọa độ các bức tường
        costs = {}    # Cuốn sổ ghi chép điểm thể lực của từng ô
        
        # Duyệt qua từng Hàng (y) và từng Cột (x) của bản đồ
        for y, row in enumerate(self.game_map.grid):
            if not 0 <= y < grid_size:
                continue # Nếu hàng này nằm ngoài bản đồ thì bỏ qua
            for x, tile in enumerate(row):
                pos = (y, x) # Tọa độ của ô hiện tại
                
                # Nếu ô này được đánh dấu "không đi được" (walkable = False) -> Nhét vào rổ Tường
                if not tile.walkable:
                    walls.add(pos)
                
                # Ghi chép điểm cost của ô này (Ví dụ ô đất bằng là 1, vũng bùn là 3)
                costs[pos] = tile.cost
                
        return walls, costs

    def _load_fog_cells(self):
        """
        Đọc danh sách các ô bị che khuất bởi Sương Mù Chiến Tranh (Nếu chế độ mù được bật)
        (Ví dụ trong file JSON bản đồ có ghi: "type": "fog_of_war", "area": [[5, 5], [5, 6]])
        """
        cells = set() # Lấy ra một cái rổ trống để chứa tọa độ. Dùng set() để lỡ có tọa độ trùng nhau thì nó tự động lọc đi.
        
        # Kiểm tra xem trong file JSON người thiết kế có tạo danh sách 'zones' (khu vực) nào không
        if not isinstance(self.game_map.zones, list):
            return cells # Nếu bản đồ không có khu vực nào (hoặc không hợp lệ) thì xách rổ trống đi về
            
        # Bắt đầu lục lọi lôi từng khu vực (zone) trong file JSON ra kiểm tra
        for zone in self.game_map.zones:
            # Nếu khu vực đó là một dữ liệu dict VÀ nó được dán nhãn là "fog_of_war" (sương mù)
            if isinstance(zone, dict) and zone.get("type") == "fog_of_war":
                # Mở mục "area" của khu vực đó ra, lôi hết tọa độ bên trong đổ ào vào cái rổ `cells`
                # Dùng hàm tuple() để biến ngoặc vuông [5, 5] thành ngoặc tròn (5, 5) cho chuẩn Python
                cells.update(tuple(point) for point in zone.get("area", []))
                
        return cells # Bê cái rổ chứa đầy tọa độ sương mù mang về nộp

    def _load_spike_patrol_path(self):
        """Vạch ra lộ trình đi tuần tra (vòng tròn) của chó Spike từ file thiết kế JSON"""
        zones = self.game_map.zones
        raw_path = []
        
        # Đọc dữ liệu đường đi (path) của Spike tùy theo định dạng file JSON
        if isinstance(zones, dict):
            raw_path = zones.get("spike_patrol_path", [])
        elif isinstance(zones, list):
            raw_path = next(
                (
                    zone.get("path", [])
                    for zone in zones
                    if isinstance(zone, dict)
                    and zone.get("type", zone.get("name")) == "spike_patrol_path"
                ),
                [],
            )
            
        # Lật ngược tọa độ từ (x,y) thành (y,x) cho chuẩn form (Hàng, Cột)
        return [(point[1], point[0]) for point in raw_path]

    def step(self, action: Action) -> GameState:
        """Trái tim của Game: Chạy 1 nhịp (1 Turn) mỗi khi người chơi bấm nút."""
        state = self.state
        
        # 1. Nếu game đã ngã ngũ (thắng/thua từ trước), thì không làm gì nữa
        if state.is_win() or state.is_lose():
            self.game_over = True
            return state

        # 2. Xử lý "choáng" và "gió thổi" (Nếu đang choáng thì ép đứng yên)
        effective_action, stun_change = self._effective_action(state, action)
        
        # 3. Dịch chuyển Jerry dựa theo định luật vật lý của màn chơi (Grid ngang dọc hoặc Mario nhảy nhót)
        if self._is_platformer_level():
            state = self._step_platformer(state, effective_action, stun_change)
        else:
            state = self._step_grid(state, effective_action, stun_change)

        # 4. Kiểm tra xem Jerry có bước nhầm vào bẫy gai không (nếu có trừ 1 máu)
        state = self._apply_trap_damage(state)
        
        # 5. Kiểm tra xem Jerry có chạm mặt con quái vật nào không (nếu có trừ 1 máu, choáng 2 lượt)
        state = self._handle_jerry_enemy_collision(state)
        
        # 6. Tới lượt quái vật (Tom/Boss) truy đuổi và di chuyển
        state = self._move_enemies(state)
        
        # 7. Tua thời gian lên 1 lượt (Turn + 1) và đóng gói bức ảnh GameState mới
        state = replace(state.advance_turn(), last_action=action)
        self.state = state
        self.game_over = state.is_win() or state.is_lose()
        
        return state

    def _effective_action(self, state: GameState, action: Action):
        """Xử lý hiệu ứng cản trở thao tác của người chơi."""
        # Nếu đang bị choáng (stun), ép phải đứng im (STAY) và giảm đi 1 lượt bị choáng (-1)
        if state.jerry_stunned_turns > 0:
            return Action.STAY, -1
            
        # Tính năng mô phỏng Gió Thổi (Tỉ lệ xui rủi rớt xuống núi)
        if self._is_platformer_level() and self.enable_wind and action in (Action.LEFT, Action.RIGHT):
            wind_chance = float(self.game_map.env_params.get("wind_chance", 0.0))
            # Nếu tung xúc xắc (random) mà trúng phải tỷ lệ rủi ro có gió
            if self._rng.random() < wind_chance:
                return Action.STAY, 0 # Bị trượt chân, hành động di chuyển bị hủy bỏ
                
        # Nếu không bị gì cản trở, giữ nguyên hành động như ý người chơi
        return action, 0

    def _step_grid(self, state: GameState, action: Action, stun_change: int) -> GameState:
        """Hàm di chuyển dành cho màn chơi góc nhìn từ trên xuống (Pacman)"""
        # Lấy độ chênh lệch khi đi các hướng (ví dụ: đi lên thì Hàng - 1)
        dr, dc = ACTION_DELTAS.get(action, (0, 0))
        row, column = state.jerry_pos
        candidate = (row + dr, column + dc) # Tính toán vị trí mà Jerry tính nhấc chân tới
        
        # Nếu vị trí nhấc chân tới NẰM TRONG BẢN ĐỒ và KHÔNG BỊ VƯỚNG TƯỜNG
        if (
            0 <= candidate[0] < state.grid_size
            and 0 <= candidate[1] < state.grid_size
            and candidate not in state.walls
        ):
            row, column = candidate # Chấp nhận cho phép di chuyển
            
        # Cập nhật bức ảnh hiện trạng thái mới
        return state.apply_jerry_state((row, column), stun_change=stun_change)

    def _step_platformer(self, state: GameState, action: Action, stun_change: int) -> GameState:
        """Hàm di chuyển phức tạp dành cho game có trọng lực (như Mario)"""
        row, column = state.jerry_pos
        velocity_y = state.jerry_velocity_y # Lấy vận tốc rơi tự do hiện tại
        horizontal = Action.STAY # Mặc định trục ngang (trái/phải) là đứng im

        # Phân tích nút bấm của người chơi thành 2 chiều: Ngang (Trái/Phải) và Dọc (Nhảy/Rơi)
        if action == Action.UP:
            action = Action.JUMP # Bấm Lên đồng nghĩa với Nhảy
        elif action == Action.DOWN:
            velocity_y = max(velocity_y, 1) # Bấm Xuống ép rơi nhanh hơn
            action = Action.STAY
        elif action == Action.JUMP_LEFT:
            horizontal, action = Action.LEFT, Action.JUMP # Vừa nhảy vừa lùi trái
        elif action == Action.JUMP_RIGHT:
            horizontal, action = Action.RIGHT, Action.JUMP # Vừa nhảy vừa tiến phải
        elif action in (Action.LEFT, Action.RIGHT):
            horizontal, action = action, Action.STAY # Chỉ đi ngang, không nhảy

        # Nếu đang đứng trên mặt đất (hoặc đụng tường) mà bấm Nhảy, cấp cho 1 lực đẩy văng lên (-3)
        if action == Action.JUMP and (row + 1, column) in state.walls:
            velocity_y = -3

        # Gia tốc trọng trường: Bất chấp đang bay hay rơi, mỗi giây đều bị Trái Đất kéo xuống 1 nấc (+1)
        velocity_y += 1
        
        # Áp dụng Định luật vật lý: Tính toán vị trí Dọc và Ngang ĐỘC LẬP VỚI NHAU
        row, velocity_y = self._apply_vertical_motion(state, row, column, velocity_y)
        column = self._apply_horizontal_motion(state, row, column, horizontal)
        
        # Cập nhật tọa độ mới và vận tốc mới vào bức ảnh trạng thái
        return replace(
            state.apply_jerry_state((row, column), stun_change=stun_change),
            jerry_velocity_y=velocity_y,
        )

    @staticmethod
    def _apply_vertical_motion(state: GameState, row: int, column: int, velocity_y: int):
        """Xử lý rớt xuống hoặc bay lên từng pixel một để không bị lún xuyên qua tường"""
        step = 1 if velocity_y > 0 else -1 # Đang rơi xuống (+1) hay bay lên (-1)?
        for _ in range(abs(velocity_y)):
            next_row = row + step # Dò dẫm từng bước một
            # Nếu chạm trần nhà hoặc chạm sàn đất, lập tức khựng lại (Vận tốc = 0)
            if (next_row, column) in state.walls or not 0 <= next_row < state.grid_size:
                return row, 0
            row = next_row # Nếu đường trống thì cho phép đi tiếp
        return row, velocity_y

    @staticmethod
    def _apply_horizontal_motion(state: GameState, row: int, column: int, action: Action):
        """Xử lý đi ngang Trái/Phải (rất đơn giản)"""
        if action == Action.LEFT:
            candidate = column - 1
        elif action == Action.RIGHT:
            candidate = column + 1
        else:
            return column
            
        # Kiểm tra xem ô tính đi tới có bị vướng tường không, nếu trống thì đi
        if 0 <= candidate < state.grid_size and (row, candidate) not in state.walls:
            return candidate
        return column # Vướng tường thì đứng im chỗ cũ

    def _apply_trap_damage(self, state: GameState) -> GameState:
        """Kiểm tra xem Jerry có đạp trúng bẫy gai hay không"""
        entered_new_cell = state.jerry_pos != self.state.jerry_pos # Xác nhận là Jerry vừa bước sang ô mới
        
        # Những ô nào có độ nguy hiểm (cost) >= 3.0 thì được coi là Bẫy Gai / Dung Nham
        if entered_new_cell and state.get_cost(state.jerry_pos) >= 3.0:
            return state.apply_jerry_state(state.jerry_pos, hp_change=-1) # Phạt trừ đi 1 cục máu
            
        return state

    def _handle_jerry_enemy_collision(self, state: GameState) -> GameState:
        """Kiểm tra xem Jerry có đâm sầm vào quái vật không"""
        # Nếu Tọa độ hiện tại của Jerry lọt vào trong Không gian chiếm dụng của bất kỳ quái vật nào
        if any(state.jerry_pos in self._enemy_footprint(etype, epos) for _, etype, epos, _ in state.enemies):
            # Jerry bị tát xước mặt: Trừ 1 cục Máu (-1) và Phạt nằm xỉu tại chỗ 2 lượt (stun_change=2)
            return state.apply_jerry_state(self.state.jerry_pos, hp_change=-1, stun_change=2)
        return state

    @staticmethod
    def _enemy_footprint(enemy_type: str, position):
        """Tính toán Kích Thước (Diện Tích Chiếm Dụng) của quái vật"""
        row, column = position
        # Mèo Tom và chó Spike là những con quái khổng lồ chiếm tới 4 ô trên bản đồ (2x2)
        if enemy_type in TWO_BY_TWO_TYPES:
            return (
                (row, column),          # Góc trên trái
                (row + 1, column),      # Góc dưới trái
                (row, column + 1),      # Góc trên phải
                (row + 1, column + 1),  # Góc dưới phải
            )
        # Các quái vật cùi bắp khác chỉ béo 1 ô (1x1)
        return (position,)

    def _move_enemies(self, state: GameState) -> GameState:
        """Đánh thức toàn bộ quái vật trên bản đồ dậy và bắt chúng di chuyển"""
        enemies = []
        for enemy_id, enemy_type, position, hp in state.enemies:
            # 1. Bỏ qua những con quái đã chết (Máu <= 0)
            if hp <= 0:
                enemies.append((enemy_id, enemy_type, position, 1))
                continue

            # 2. Suy nghĩ tìm bước đi tiếp theo của quái vật
            next_pos = self._next_enemy_position(state, enemy_type, position)
            
            # 3. Kẻ địch vừa nhúc nhích xong, xem thử nó có đang đạp lên mặt Jerry không (Nếu có phạt Jerry xỉu 2 lượt)
            if state.jerry_pos in self._enemy_footprint(enemy_type, next_pos):
                state = state.apply_jerry_state(state.jerry_pos, hp_change=-1, stun_change=2)
                
            # 4. Ghi nhận vị trí mới của con quái này
            enemies.append((enemy_id, enemy_type, next_pos, hp))
            
        # Trả về GameState với vị trí bầy quái đã được cập nhật
        return state.apply_enemies_state(tuple(enemies))

    def _next_enemy_position(self, state: GameState, enemy_type: str, position):
        """Luật tính toán đường đi của từng loại quái"""
        # 1. Chó Spike: Nó bị mù, chỉ biết nhắm mắt đi tuần tra theo cái lịch trình hình vòng tròn (patrol_path) vẽ sẵn
        if enemy_type == "spike" and self.spike_patrol_path:
            return self.spike_patrol_path[(state.turn + 1) % len(self.spike_patrol_path)]
            
        # 2. Boss và Tom: Khôn hơn, biết đánh hơi để gọi thuật toán AI (BossLogic) tìm đường ngắn nhất rượt Jerry
        if enemy_type in CHASER_TYPES:
            return BossLogic.move(state, enemy_type, position)
            
        return position # Các loại quái vô tri khác (nếu có) thì đứng im
