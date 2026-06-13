import os
from maps.map_loader import GameMap
from core.game_state import GameState
from core.action import Action

class GameEngine:
    """
    Game Engine - Trái tim xử lý luồng (Core Loop) của toàn bộ trò chơi.
    
    Lớp này chịu trách nhiệm:
    - Nạp dữ liệu màn chơi (Parse map JSON).
    - Tạo và quản lý đối tượng `GameState` khởi tạo ban đầu.
    - Xử lý hệ thống chiến đấu theo lượt (Turn-based Combat) bao gồm: Di chuyển, va chạm, tính máu (HP).
    - Điều hướng chuyển cảnh khi đi qua cửa (Door/Gate).
    """
    def __init__(self, map_file: str):
        """
        Khởi tạo Engine với đường dẫn map đầu tiên.
        
        Tham số:
            map_file (str): Đường dẫn tuyệt đối hoặc tương đối tới file JSON của map.
        """
        self.map_dir = os.path.dirname(os.path.abspath(map_file))
        self.door_pos = None
        self.door_target = None
        self.load_level(map_file)

    def load_level(self, map_file: str):
        self.current_map_file = map_file
        self.game_map = GameMap(map_file)
        
        jerry_entities = self.game_map.get_entity_by_type('jerry')
        cheese_entities = self.game_map.get_entity_by_type('cheese')
        door_entities = self.game_map.get_entity_by_type('door')
        
        jerry_pos = (jerry_entities[0].y, jerry_entities[0].x) if jerry_entities else (0, 0)
        cheese_pos = (cheese_entities[0].y, cheese_entities[0].x) if cheese_entities else (0, 0)
        
        self.door_pos = (door_entities[0].y, door_entities[0].x) if door_entities else None
        self.door_target = door_entities[0].properties.get("target_map") if door_entities else None
        
        # Parse Kẻ thù
        enemies_list = []
        for e in self.game_map.entities:
            if e.type in ['tom', 'spike', 'vacuum_boss', 'enemy_adversarial']:
                hp = e.properties.get('hp', 3) # Mặc định 3 máu
                enemies_list.append((e.id, e.type, (e.y, e.x), hp))
        enemies_tuple = tuple(enemies_list)

        # Parse Spike patrol path from zones
        self.spike_patrol_path = []
        if hasattr(self.game_map, 'zones'):
            zones = self.game_map.zones
            spike_patrol_path_raw = []
            if isinstance(zones, dict):
                spike_patrol_path_raw = zones.get("spike_patrol_path", [])
            elif isinstance(zones, list):
                for zone in zones:
                    if isinstance(zone, dict) and zone.get("name") == "spike_patrol_path":
                        spike_patrol_path_raw = zone.get("path", [])
                        break
            # Convert [x, y] to (y, x) row-col tuples
            self.spike_patrol_path = [(p[1], p[0]) for p in spike_patrol_path_raw]

        
        walls = set()
        costs = {}
        for y, row in enumerate(self.game_map.grid):
            for x, tile in enumerate(row):
                if not tile.walkable:
                    walls.add((y, x))
                costs[(y, x)] = tile.cost
                
        self.state = GameState(
            jerry_pos=jerry_pos,
            jerry_hp=3,           # Khởi tạo 3 máu
            jerry_max_hp=3,
            jerry_stunned_turns=0,
            enemies=enemies_tuple,
            walls=frozenset(walls),
            cheese_pos=cheese_pos,
            grid_size=max(self.game_map.width, self.game_map.height),
            costs=costs
        )
        self.game_over = False

    def step(self, action: Action) -> None:
        """
        Thực thi một Lượt chơi (Turn) dựa trên hành động do Người chơi / AI truyền vào.
        
        Đây là luồng xử lý chính bao gồm 3 Giai đoạn:
        1. Giai đoạn của Jerry: Tính toán hướng di chuyển, cập nhật thời gian Stun.
        2. Giai đoạn Va chạm: Kiểm tra xem Jerry có đâm sầm vào Kẻ thù không (Trừ HP, gây Stun).
        3. Giai đoạn của Kẻ thù: Tính toán AI di chuyển cho Kẻ thù (Tuần tra / Rượt đuổi).
        
        Tham số:
            action (Action): Hướng di chuyển mong muốn (UP, DOWN, LEFT, RIGHT, STAY).
        """
        state = self.state
        if state.is_win() or state.is_lose():
            return

        # ================================
        # 1. JERRY'S TURN
        # ================================
        jerry_pos = state.jerry_pos
        hp_change = 0
        stun_change = 0
        
        if state.jerry_stunned_turns > 0:
            # Jerry đang bị choáng (bất động), lướt qua turn
            stun_change = -1
            # Cơ chế hồi sinh: Nếu hết choáng và máu đang bằng 0 thì hồi 1 máu
            if state.jerry_stunned_turns == 1 and state.jerry_hp == 0:
                hp_change = 1
        else:
            dr, dc = 0, 0
            if action == Action.UP: dr = -1
            elif action == Action.DOWN: dr = 1
            elif action == Action.LEFT: dc = -1
            elif action == Action.RIGHT: dc = 1
            
            nr, nc = jerry_pos[0] + dr, jerry_pos[1] + dc
            if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
                jerry_pos = (nr, nc)

        # Cập nhật tạm thời vị trí Jerry
        state = state.apply_jerry_state(jerry_pos, hp_change=hp_change, stun_change=stun_change)
        
        # ================================
        # 1.5. XỬ LÝ VA CHẠM BẪY (TRAPS)
        # ================================
        cost = state.get_cost(state.jerry_pos)
        if cost >= 3.0:
            # Dẫm bẫy: Mất 1 máu, choáng tùy theo độ nguy hiểm (cost - 2)
            stun_turns = int(cost) - 2
            state = state.apply_jerry_state(state.jerry_pos, hp_change=-1, stun_change=stun_turns)
            if state.jerry_hp <= 0:
                state = state.apply_jerry_state(state.jerry_pos, hp_change=0, stun_change=3)
        
        # ================================
        # 2. XỬ LÝ VA CHẠM (JERRY TÔNG KẺ THÙ)
        # ================================
        enemy_positions = {e[2]: e for e in state.enemies}
        if state.jerry_pos in enemy_positions:
            # Va chạm: Bật ngược lại chỗ cũ, mất 1 máu, choáng 2 turn
            state = state.apply_jerry_state(self.state.jerry_pos, hp_change=-1, stun_change=2)
            
            # Nếu HP tụt xuống 0, bắt buộc thêm turn choáng chờ hồi sinh
            if state.jerry_hp == 0:
                state = state.apply_jerry_state(state.jerry_pos, hp_change=0, stun_change=3)

        # ================================
        # 3. KẺ THÙ'S TURN (Di chuyển)
        # ================================
        new_enemies = []
        for (eid, etype, epos, ehp) in state.enemies:
            if ehp <= 0:
                # Kẻ thù tự động hồi sinh máu sau vài turn (cơ chế cơ bản)
                new_enemies.append((eid, etype, epos, 1))
                continue
                
            next_epos = epos # Mặc định đứng im. Logic truy đuổi sẽ tích hợp sau cho AI Agent
            
            if etype == 'spike' and hasattr(self, 'spike_patrol_path') and self.spike_patrol_path:
                next_epos = self.spike_patrol_path[(state.turn + 1) % len(self.spike_patrol_path)]

            
            # Kiểm tra va chạm (Kẻ thù tông Jerry khi di chuyển)
            if next_epos == state.jerry_pos:
                state = state.apply_jerry_state(state.jerry_pos, hp_change=-1, stun_change=2)
            
            new_enemies.append((eid, etype, next_epos, ehp))
            
        state = state.apply_enemies_state(tuple(new_enemies))
        state = state.advance_turn()
        self.state = state

    def check_level_transition(self) -> bool:
        if self.door_pos and self.state.jerry_pos == self.door_pos:
            if self.door_target:
                next_map_path = os.path.join(self.map_dir, self.door_target)
                if os.path.exists(next_map_path):
                    self.load_level(next_map_path)
                    return True
        return False
