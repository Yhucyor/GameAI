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
        
        is_lvl3 = "level_3" in map_file
        offset_y = max(0, self.game_map.height - 15) if is_lvl3 else 0
        
        jerry_entities = self.game_map.get_entity_by_type('jerry')
        cheese_entities = self.game_map.get_entity_by_type('cheese')
        door_entities = self.game_map.get_entity_by_type('door')
        
        jerry_pos = (jerry_entities[0].y - offset_y, jerry_entities[0].x) if jerry_entities else (0, 0)
        cheese_pos = (cheese_entities[0].y - offset_y, cheese_entities[0].x) if cheese_entities else (0, 0)
        
        self.door_pos = (door_entities[0].y - offset_y, door_entities[0].x) if door_entities else None
        self.door_target = door_entities[0].properties.get("target_map") if door_entities else None
        
        # Parse Kẻ thù
        enemies_list = []
        for e in self.game_map.entities:
            if e.type in ['tom', 'spike', 'vacuum_boss', 'enemy_adversarial']:
                hp = e.properties.get('hp', 3) # Mặc định 3 máu
                enemies_list.append((e.id, e.type, (e.y - offset_y, e.x), hp))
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
                    if isinstance(zone, dict) and (zone.get("name") == "spike_patrol_path" or zone.get("type") == "spike_patrol_path"):
                        spike_patrol_path_raw = zone.get("path", [])
                        break
            # Convert [x, y] to (y, x) row-col tuples
            self.spike_patrol_path = [(p[1], p[0]) for p in spike_patrol_path_raw]

        walls = set()
        costs = {}
        for y, row in enumerate(self.game_map.grid):
            actual_y = y - offset_y
            for x, tile in enumerate(row):
                if not tile.walkable:
                    walls.add((actual_y, x))
                costs[(actual_y, x)] = tile.cost
                
        self.state = GameState(
            jerry_pos=jerry_pos,
            jerry_hp=3,           # Khởi tạo 3 máu
            jerry_max_hp=3,
            jerry_stunned_turns=0,
            enemies=enemies_tuple,
            walls=frozenset(walls),
            cheese_pos=cheese_pos,
            grid_size=15 if is_lvl3 else max(self.game_map.width, self.game_map.height),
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
        from dataclasses import replace
        
        jerry_pos = state.jerry_pos
        hp_change = 0
        stun_change = 0
        
        if state.jerry_stunned_turns > 0:
            # Jerry đang bị choáng (bất động), lướt qua turn
            stun_change = -1
            # Cơ chế hồi sinh: Nếu hết choáng và máu đang bằng 0 thì hồi 1 máu
            if state.jerry_stunned_turns == 1 and state.jerry_hp == 0:
                hp_change = 1
            eff_action = Action.STAY
        else:
            eff_action = action

        is_level_4 = "level_4" in self.current_map_file
        
        if is_level_4:
            jr, jc = jerry_pos
            vy = getattr(state, 'jerry_velocity_y', 0)
            
            # 1. Bẻ cong Action Space
            if eff_action in [Action.JUMP, Action.JUMP_LEFT, Action.JUMP_RIGHT]:
                # Chỉ được nhảy nếu ngay dưới chân (jr+1, jc) là tường (đứng trên đất)
                if (jr+1, jc) in state.walls:
                    vy = -3  # Lực nảy lên 3 ô
                    # Nếu nhảy chéo, chuyển action thành trái/phải để tiếp tục di chuyển ngang
                    if eff_action == Action.JUMP_LEFT:
                        eff_action = Action.LEFT
                    elif eff_action == Action.JUMP_RIGHT:
                        eff_action = Action.RIGHT
                    else:
                        eff_action = Action.STAY # Nhảy tại chỗ thì hủy di chuyển ngang
            
            # 2. Xử lý Trọng lực & Vận tốc
            vy += 1 # Gia tốc trọng trường
            
            # 3. Tính toán vị trí mới theo vy
            nr = jr
            for _ in range(abs(vy)):
                step = 1 if vy > 0 else -1
                if (nr + step, jc) not in state.walls and 0 <= (nr + step) < state.grid_size:
                    nr += step
                else:
                    vy = 0 # Đập đầu vào trần hoặc chạm đất -> Vận tốc về 0
                    break
                    
            # Chồng tiếp di chuyển Trái/Phải của người chơi
            if eff_action == Action.LEFT and jc-1 >= 0 and (nr, jc-1) not in state.walls:
                jc -= 1
            elif eff_action == Action.RIGHT and jc+1 < state.grid_size and (nr, jc+1) not in state.walls:
                jc += 1
                
            jerry_pos = (nr, jc)
            state = state.apply_jerry_state(jerry_pos, hp_change=hp_change, stun_change=stun_change)
            state = replace(state, jerry_velocity_y=vy)
        else:
            dr, dc = 0, 0
            if eff_action == Action.UP: dr = -1
            elif eff_action == Action.DOWN: dr = 1
            elif eff_action == Action.LEFT: dc = -1
            elif eff_action == Action.RIGHT: dc = 1
            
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
        
        # ================================
        # 4. SCROLLING (LEVEL 3)
        # ================================
        is_level_3 = "level_3" in self.current_map_file
        if is_level_3:
            from dataclasses import replace
            # 1. Dịch chuyển tường
            new_walls = frozenset((r+1, c) for (r, c) in state.walls if r+1 < state.grid_size)
            
            # 2. Dịch chuyển Jerry
            jr, jc = state.jerry_pos
            new_jerry_pos = (jr+1, jc)
            
            # 3. Dịch chuyển Cheese
            cr, cc = state.cheese_pos
            new_cheese_pos = (cr+1, cc) if cr+1 < state.grid_size else (cr, cc)
            
            # 4. Dịch chuyển Costs (Bẫy)
            new_costs = {}
            if state.costs:
                for (r, c), cost in state.costs.items():
                    if r+1 < state.grid_size:
                        new_costs[(r+1, c)] = cost
            
            # KHI JERRY BỊ CUỘN RƠI KHỎI MÀN HÌNH -> THUA TRỰC TIẾP (Game Over)
            if new_jerry_pos[0] >= state.grid_size:
                state = state.apply_jerry_state(new_jerry_pos, hp_change=-999) # Trừ sạch máu
            else:
                state = replace(state, walls=new_walls, jerry_pos=new_jerry_pos, cheese_pos=new_cheese_pos, costs=new_costs)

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
