import os
import random
from dataclasses import replace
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
    def __init__(self, map_file: str, seed: int = 0, enable_wind: bool = True):
        """
        Khởi tạo Engine với đường dẫn map đầu tiên.
        
        Tham số:
            map_file (str): Đường dẫn tuyệt đối hoặc tương đối tới file JSON của map.
        """
        self.map_dir = os.path.dirname(os.path.abspath(map_file))
        self._rng = random.Random(seed)
        self.enable_wind = enable_wind
        self.door_pos = None
        self.door_target = None
        self.load_level(map_file)

    def load_level(self, map_file: str):
        self.current_map_file = map_file
        self.game_map = GameMap(map_file)
        
        jerry_entities = self.game_map.get_entity_by_type('jerry')
        cheese_entities = self.game_map.get_entity_by_type('cheese')
        door_entities = self.game_map.get_entity_by_type('door')

        is_scrolling = bool(self.game_map.env_params.get('scrolling_speed'))
        offset_y = 0
        if is_scrolling:
            viewport_size = min(15, self.game_map.height)
            desired_row = max(0, viewport_size - 2)
            max_offset = max(0, self.game_map.height - viewport_size)
            offset_y = min(max(0, jerry_entities[0].y - desired_row), max_offset)
        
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

        fog_cells = set()
        for zone in self.game_map.zones if isinstance(self.game_map.zones, list) else []:
            if isinstance(zone, dict) and zone.get('type') == 'fog_of_war':
                fog_cells.update(tuple(point) for point in zone.get('area', []))

        # Parse Spike patrol path from zones
        self.spike_patrol_path = []
        if hasattr(self.game_map, 'zones'):
            zones = self.game_map.zones
            spike_patrol_path_raw = []
            if isinstance(zones, dict):
                spike_patrol_path_raw = zones.get("spike_patrol_path", [])
            elif isinstance(zones, list):
                for zone in zones:
                    if (isinstance(zone, dict)
                            and zone.get("type", zone.get("name")) == "spike_patrol_path"):
                        spike_patrol_path_raw = zone.get("path", [])
                        break
            # Convert [x, y] to (y, x) row-col tuples
            self.spike_patrol_path = [(p[1], p[0]) for p in spike_patrol_path_raw]

        state_grid_size = 15 if is_scrolling else max(
            self.game_map.width, self.game_map.height
        )
        walls = set()
        costs = {}
        for y, row in enumerate(self.game_map.grid):
            actual_y = y - offset_y
            for x, tile in enumerate(row):
                if not (0 <= actual_y < state_grid_size):
                    continue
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
            grid_size=state_grid_size,
            costs=costs,
            fog_cells=frozenset(fog_cells),
            vision_radius=int(self.game_map.env_params.get('vision_radius', 2)),
        )
        self.game_over = self.state.is_win() or self.state.is_lose()

    def step(self, action: Action, apply_scroll: bool = False) -> GameState:
        """
        Thực thi một Lượt chơi (Turn) dựa trên hành động do Người chơi / AI truyền vào.
        
        Đây là luồng xử lý chính bao gồm 3 Giai đoạn:
        1. Giai đoạn của Jerry: Tính toán hướng di chuyển, cập nhật thời gian Stun.
        2. Giai đoạn Va chạm: Kiểm tra xem Jerry có đâm sầm vào Kẻ thù không (Trừ HP, gây Stun).
        3. Giai đoạn của Kẻ thù: Tính toán AI di chuyển cho Kẻ thù (Tuần tra / Rượt đuổi).
        
        Tham số:
            action (Action): Hướng di chuyển mong muốn (UP, DOWN, LEFT, RIGHT, STAY).
            apply_scroll (bool): Chỉ bật ở auto-tick của level scrolling.
        """
        state = self.state
        if state.is_win() or state.is_lose():
            self.game_over = True
            return state

        # ================================
        # 1. JERRY'S TURN
        # ================================
        jerry_pos = state.jerry_pos
        hp_change = 0
        stun_change = 0
        
        if state.jerry_stunned_turns > 0:
            # Jerry đang bị choáng (bất động), lướt qua turn
            stun_change = -1
            eff_action = Action.STAY
        else:
            eff_action = action

        is_level_4 = bool(self.game_map.env_params.get('gravity'))

        if (is_level_4 and self.enable_wind
                and eff_action in (Action.LEFT, Action.RIGHT)):
            wind_chance = float(self.game_map.env_params.get('wind_chance', 0.0))
            if self._rng.random() < wind_chance:
                eff_action = Action.STAY
        
        if is_level_4:
            jr, jc = jerry_pos
            vy = getattr(state, 'jerry_velocity_y', 0)

            # Store horizontal movement direction
            horizontal_move = Action.STAY
            
            if eff_action == Action.UP:
                eff_action = Action.JUMP
            elif eff_action == Action.DOWN:
                # Fast-fall khi đang ở trên không; nếu đang đứng trên nền thì giữ nguyên.
                vy = max(vy, 1)
                eff_action = Action.STAY
            elif eff_action == Action.JUMP_LEFT:
                horizontal_move = Action.LEFT
                eff_action = Action.JUMP
            elif eff_action == Action.JUMP_RIGHT:
                horizontal_move = Action.RIGHT
                eff_action = Action.JUMP
            elif eff_action in [Action.LEFT, Action.RIGHT]:
                horizontal_move = eff_action
                eff_action = Action.STAY  # No vertical jump, just horizontal movement
            
            # 1. Xử lý nhảy
            if eff_action == Action.JUMP:
                # Chỉ được nhảy nếu ngay dưới chân (jr+1, jc) là tường (đứng trên đất)
                if (jr+1, jc) in state.walls:
                    vy = -3  # Lực nảy lên 3 ô
            
            # 2. Xử lý Trọng lực & Vận tốc
            vy += 1 # Gia tốc trọng trường
            
            # 3. Tính toán vị trí mới theo vy (vertical movement)
            nr = jr
            for _ in range(abs(vy)):
                step = 1 if vy > 0 else -1
                if (nr + step, jc) not in state.walls and 0 <= (nr + step) < state.grid_size:
                    nr += step
                else:
                    vy = 0 # Đập đầu vào trần hoặc chạm đất -> Vận tốc về 0
                    break
                    
            # 4. Áp dụng di chuyển ngang (horizontal movement) - hoạt động cả khi nhảy và đi bộ
            if horizontal_move == Action.LEFT and jc-1 >= 0 and (nr, jc-1) not in state.walls:
                jc -= 1
            elif horizontal_move == Action.RIGHT and jc+1 < state.grid_size and (nr, jc+1) not in state.walls:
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
        entered_trap = state.jerry_pos != self.state.jerry_pos
        if entered_trap and cost >= 3.0:
            # Lửa/bẫy chỉ gây sát thương lúc bước vào, không khóa điều khiển.
            state = state.apply_jerry_state(state.jerry_pos, hp_change=-1)
        
        # ================================
        # 2. XỬ LÝ VA CHẠM (JERRY TÔNG KẺ THÙ)
        # ================================
        enemy_positions = {}
        for e in state.enemies:
            eid, etype, epos, ehp = e
            enemy_positions[epos] = e
            if etype in ['tom', 'spike']:
                enemy_positions[(epos[0]+1, epos[1])] = e
                enemy_positions[(epos[0], epos[1]+1)] = e
                enemy_positions[(epos[0]+1, epos[1]+1)] = e

        if state.jerry_pos in enemy_positions:
            # Va chạm: Bật ngược lại chỗ cũ, mất 1 máu, choáng 2 turn
            state = state.apply_jerry_state(self.state.jerry_pos, hp_change=-1, stun_change=2)
            
        # ================================
        # 3. KẺ THÙ'S TURN (Di chuyển)
        # ================================
        new_enemies = []
        for (eid, etype, epos, ehp) in state.enemies:
            if ehp <= 0:
                # Kẻ thù tự động hồi sinh máu sau vài turn (cơ chế cơ bản)
                new_enemies.append((eid, etype, epos, 1))
                continue
                
            next_epos = epos # Mặc định đứng im.
            
            if etype == 'spike' and hasattr(self, 'spike_patrol_path') and self.spike_patrol_path:
                next_epos = self.spike_patrol_path[(state.turn + 1) % len(self.spike_patrol_path)]
            elif etype in ['tom', 'vacuum_boss', 'enemy_adversarial']:
                # Boss truy đuổi Jerry
                target = state.jerry_pos
                
                def is_valid_boss(r, c):
                    if etype in ['tom', 'spike']:
                        for dr, dc in [(0,0), (0,1), (1,0), (1,1)]:
                            nr, nc = r+dr, c+dc
                            if not (0 <= nr < state.grid_size and 0 <= nc < state.grid_size):
                                return False
                            if (nr, nc) in state.walls:
                                return False
                        return True
                    else:
                        return 0 <= r < state.grid_size and 0 <= c < state.grid_size and (r, c) not in state.walls

                def hits_jerry(r, c):
                    if etype in ['tom', 'spike']:
                        return target in [(r,c), (r+1,c), (r,c+1), (r+1,c+1)]
                    return target == (r, c)
                
                from collections import deque
                queue = deque([(epos[0], epos[1], [])])
                visited = {epos}
                found_path = None
                
                while queue:
                    r, c, path = queue.popleft()
                    if hits_jerry(r, c):
                        found_path = path
                        break
                        
                    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                        nr, nc = r + dr, c + dc
                        if (nr, nc) not in visited and is_valid_boss(nr, nc):
                            visited.add((nr, nc))
                            queue.append((nr, nc, path + [(nr, nc)]))
                
                if found_path:
                    next_epos = found_path[0]
                else:
                    # Fallback greedy
                    best_dist = abs(epos[0] - target[0]) + abs(epos[1] - target[1])
                    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                        nr, nc = epos[0] + dr, epos[1] + dc
                        if is_valid_boss(nr, nc):
                            dist = abs(nr - target[0]) + abs(nc - target[1])
                            if dist < best_dist:
                                best_dist = dist
                                next_epos = (nr, nc)

            # Kiểm tra va chạm (Kẻ thù tông Jerry khi di chuyển)
            hit_jerry = False
            if next_epos == state.jerry_pos:
                hit_jerry = True
            elif etype in ['tom', 'spike']:
                if state.jerry_pos in [
                    (next_epos[0]+1, next_epos[1]),
                    (next_epos[0], next_epos[1]+1),
                    (next_epos[0]+1, next_epos[1]+1)
                ]:
                    hit_jerry = True
            
            if hit_jerry:
                state = state.apply_jerry_state(state.jerry_pos, hp_change=-1, stun_change=2)
            
            new_enemies.append((eid, etype, next_epos, ehp))
            
        state = state.apply_enemies_state(tuple(new_enemies))
        
        # ================================
        # 4. SCROLLING (LEVEL 3)
        # ================================
        is_level_3 = bool(self.game_map.env_params.get('scrolling_speed'))
        if (is_level_3 and apply_scroll
                and not state.is_win() and not state.is_lose()):
            state = self._scroll_state(state)

        state = state.advance_turn()
        
        # Store the action for animation
        state = replace(state, last_action=action)
        
        self.state = state
        self.game_over = state.is_win() or state.is_lose()
        return state

    def _scroll_state(self, state: GameState) -> GameState:
        amount = max(1, int(self.game_map.env_params.get('scrolling_speed', 1)))

        def shifted(position):
            return position[0] + amount, position[1]

        next_jerry = shifted(state.jerry_pos)
        next_cheese = shifted(state.cheese_pos)
        if next_jerry[0] >= state.grid_size:
            return replace(
                state,
                jerry_hp=0,
                loss_reason='fell_outside_viewport',
                scroll_offset_y=state.scroll_offset_y + amount,
            )
        if next_cheese[0] >= state.grid_size:
            return replace(
                state,
                loss_reason='missed_cheese',
                scroll_offset_y=state.scroll_offset_y + amount,
            )

        walls = frozenset(
            shifted(position) for position in state.walls
            if shifted(position)[0] < state.grid_size
        )
        costs = {
            shifted(position): cost for position, cost in (state.costs or {}).items()
            if shifted(position)[0] < state.grid_size
        }
        enemies = tuple(
            (enemy_id, enemy_type, shifted(position), hp)
            for enemy_id, enemy_type, position, hp in state.enemies
            if shifted(position)[0] < state.grid_size
        )
        if self.door_pos is not None:
            next_door = shifted(self.door_pos)
            self.door_pos = next_door if next_door[0] < state.grid_size else None

        return replace(
            state,
            jerry_pos=next_jerry,
            cheese_pos=next_cheese,
            walls=walls,
            costs=costs,
            enemies=enemies,
            scroll_offset_y=state.scroll_offset_y + amount,
        )

    def check_level_transition(self) -> bool:
        if self.door_pos and self.state.jerry_pos == self.door_pos:
            if self.door_target:
                next_map_path = os.path.join(self.map_dir, self.door_target)
                if os.path.exists(next_map_path):
                    self.load_level(next_map_path)
                    return True
        return False
