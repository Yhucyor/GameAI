import os
import random
from dataclasses import replace

from core.action import Action
from core.boss_logic import BossLogic
from core.environment import ACTION_DELTAS
from core.game_state import GameState
from maps.map_loader import GameMap


ENEMY_TYPES = {"tom", "spike", "vacuum_boss", "enemy_adversarial"}
CHASER_TYPES = {"tom", "vacuum_boss", "enemy_adversarial"}
TWO_BY_TWO_TYPES = {"tom", "spike"}


class GameEngine:
    def __init__(self, map_file: str, seed: int = 0, enable_wind: bool = True):
        self.map_dir = os.path.dirname(os.path.abspath(map_file))
        self._rng = random.Random(seed)
        self.enable_wind = enable_wind
        self.door_pos = None
        self.door_target = None
        self.spike_patrol_path = []
        self.load_level(map_file)

    def load_level(self, map_file: str):
        self.current_map_file = map_file
        self.game_map = GameMap(map_file)
        offset_y = self._initial_scroll_offset()

        jerry = self._first_entity("jerry")
        cheese = self._first_entity("cheese")
        door = self._first_entity("door")
        self.door_pos = self._entity_pos(door, offset_y) if door else None
        self.door_target = door.properties.get("target_map") if door else None
        self.spike_patrol_path = self._load_spike_patrol_path()

        state_grid_size = 15 if self._is_scrolling_level() else max(self.game_map.width, self.game_map.height)
        walls, costs = self._visible_tiles(offset_y, state_grid_size)
        fog_cells = self._load_fog_cells()
        enemies = tuple(
            (entity.id, entity.type, self._entity_pos(entity, offset_y), entity.properties.get("hp", 3))
            for entity in self.game_map.entities
            if entity.type in ENEMY_TYPES
        )

        self.state = GameState(
            jerry_pos=self._entity_pos(jerry, offset_y),
            jerry_hp=3,
            jerry_max_hp=3,
            jerry_stunned_turns=0,
            enemies=enemies,
            walls=frozenset(walls),
            cheese_pos=self._entity_pos(cheese, offset_y),
            grid_size=state_grid_size,
            costs=costs,
            fog_cells=frozenset(fog_cells),
            vision_radius=int(self.game_map.env_params.get("vision_radius", 2)),
        )
        self.game_over = self.state.is_win() or self.state.is_lose()

    def _first_entity(self, entity_type: str):
        entities = self.game_map.get_entity_by_type(entity_type)
        return entities[0] if entities else None

    @staticmethod
    def _entity_pos(entity, offset_y: int):
        return (entity.y - offset_y, entity.x) if entity else (0, 0)

    def _is_scrolling_level(self) -> bool:
        return bool(self.game_map.env_params.get("scrolling_speed"))

    def _is_platformer_level(self) -> bool:
        return bool(self.game_map.env_params.get("gravity"))

    def _initial_scroll_offset(self) -> int:
        if not self._is_scrolling_level():
            return 0
        jerry = self._first_entity("jerry")
        viewport_size = min(15, self.game_map.height)
        desired_row = max(0, viewport_size - 2)
        max_offset = max(0, self.game_map.height - viewport_size)
        return min(max(0, jerry.y - desired_row), max_offset)

    def _visible_tiles(self, offset_y: int, grid_size: int):
        walls = set()
        costs = {}
        for y, row in enumerate(self.game_map.grid):
            actual_y = y - offset_y
            if not 0 <= actual_y < grid_size:
                continue
            for x, tile in enumerate(row):
                pos = (actual_y, x)
                if not tile.walkable:
                    walls.add(pos)
                costs[pos] = tile.cost
        return walls, costs

    def _load_fog_cells(self):
        cells = set()
        if not isinstance(self.game_map.zones, list):
            return cells
        for zone in self.game_map.zones:
            if isinstance(zone, dict) and zone.get("type") == "fog_of_war":
                cells.update(tuple(point) for point in zone.get("area", []))
        return cells

    def _load_spike_patrol_path(self):
        zones = self.game_map.zones
        raw_path = []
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
        return [(point[1], point[0]) for point in raw_path]

    def step(self, action: Action, apply_scroll: bool = False) -> GameState:
        state = self.state
        if state.is_win() or state.is_lose():
            self.game_over = True
            return state

        effective_action, stun_change = self._effective_action(state, action)
        if self._is_platformer_level():
            state = self._step_platformer(state, effective_action, stun_change)
        else:
            state = self._step_grid(state, effective_action, stun_change)

        state = self._apply_trap_damage(state)
        state = self._handle_jerry_enemy_collision(state)
        state = self._move_enemies(state)

        if self._is_scrolling_level() and apply_scroll and not state.is_win() and not state.is_lose():
            state = self._scroll_state(state)

        state = replace(state.advance_turn(), last_action=action)
        self.state = state
        self.game_over = state.is_win() or state.is_lose()
        return state

    def _effective_action(self, state: GameState, action: Action):
        if state.jerry_stunned_turns > 0:
            return Action.STAY, -1
        if self._is_platformer_level() and self.enable_wind and action in (Action.LEFT, Action.RIGHT):
            wind_chance = float(self.game_map.env_params.get("wind_chance", 0.0))
            if self._rng.random() < wind_chance:
                return Action.STAY, 0
        return action, 0

    def _step_grid(self, state: GameState, action: Action, stun_change: int) -> GameState:
        dr, dc = ACTION_DELTAS.get(action, (0, 0))
        row, column = state.jerry_pos
        candidate = (row + dr, column + dc)
        if (
            0 <= candidate[0] < state.grid_size
            and 0 <= candidate[1] < state.grid_size
            and candidate not in state.walls
        ):
            row, column = candidate
        return state.apply_jerry_state((row, column), stun_change=stun_change)

    def _step_platformer(self, state: GameState, action: Action, stun_change: int) -> GameState:
        row, column = state.jerry_pos
        velocity_y = state.jerry_velocity_y
        horizontal = Action.STAY

        if action == Action.UP:
            action = Action.JUMP
        elif action == Action.DOWN:
            velocity_y = max(velocity_y, 1)
            action = Action.STAY
        elif action == Action.JUMP_LEFT:
            horizontal, action = Action.LEFT, Action.JUMP
        elif action == Action.JUMP_RIGHT:
            horizontal, action = Action.RIGHT, Action.JUMP
        elif action in (Action.LEFT, Action.RIGHT):
            horizontal, action = action, Action.STAY

        if action == Action.JUMP and (row + 1, column) in state.walls:
            velocity_y = -3

        velocity_y += 1
        row, velocity_y = self._apply_vertical_motion(state, row, column, velocity_y)
        column = self._apply_horizontal_motion(state, row, column, horizontal)
        return replace(
            state.apply_jerry_state((row, column), stun_change=stun_change),
            jerry_velocity_y=velocity_y,
        )

    @staticmethod
    def _apply_vertical_motion(state: GameState, row: int, column: int, velocity_y: int):
        step = 1 if velocity_y > 0 else -1
        for _ in range(abs(velocity_y)):
            next_row = row + step
            if (next_row, column) in state.walls or not 0 <= next_row < state.grid_size:
                return row, 0
            row = next_row
        return row, velocity_y

    @staticmethod
    def _apply_horizontal_motion(state: GameState, row: int, column: int, action: Action):
        if action == Action.LEFT:
            candidate = column - 1
        elif action == Action.RIGHT:
            candidate = column + 1
        else:
            return column
        if 0 <= candidate < state.grid_size and (row, candidate) not in state.walls:
            return candidate
        return column

    def _apply_trap_damage(self, state: GameState) -> GameState:
        entered_new_cell = state.jerry_pos != self.state.jerry_pos
        if entered_new_cell and state.get_cost(state.jerry_pos) >= 3.0:
            return state.apply_jerry_state(state.jerry_pos, hp_change=-1)
        return state

    def _handle_jerry_enemy_collision(self, state: GameState) -> GameState:
        if any(state.jerry_pos in self._enemy_footprint(etype, epos) for _, etype, epos, _ in state.enemies):
            return state.apply_jerry_state(self.state.jerry_pos, hp_change=-1, stun_change=2)
        return state

    @staticmethod
    def _enemy_footprint(enemy_type: str, position):
        row, column = position
        if enemy_type in TWO_BY_TWO_TYPES:
            return (
                (row, column),
                (row + 1, column),
                (row, column + 1),
                (row + 1, column + 1),
            )
        return (position,)

    def _move_enemies(self, state: GameState) -> GameState:
        enemies = []
        for enemy_id, enemy_type, position, hp in state.enemies:
            if hp <= 0:
                enemies.append((enemy_id, enemy_type, position, 1))
                continue

            next_pos = self._next_enemy_position(state, enemy_type, position)
            if state.jerry_pos in self._enemy_footprint(enemy_type, next_pos):
                state = state.apply_jerry_state(state.jerry_pos, hp_change=-1, stun_change=2)
            enemies.append((enemy_id, enemy_type, next_pos, hp))
        return state.apply_enemies_state(tuple(enemies))

    def _next_enemy_position(self, state: GameState, enemy_type: str, position):
        if enemy_type == "spike" and self.spike_patrol_path:
            return self.spike_patrol_path[(state.turn + 1) % len(self.spike_patrol_path)]
        if enemy_type in CHASER_TYPES:
            return BossLogic.move(state, enemy_type, position)
        return position

    def _scroll_state(self, state: GameState) -> GameState:
        amount = max(1, int(self.game_map.env_params.get("scrolling_speed", 1)))

        def shifted(position):
            return position[0] + amount, position[1]

        next_jerry = shifted(state.jerry_pos)
        next_cheese = shifted(state.cheese_pos)
        if next_jerry[0] >= state.grid_size:
            return replace(
                state,
                jerry_hp=0,
                loss_reason="fell_outside_viewport",
                scroll_offset_y=state.scroll_offset_y + amount,
            )
        if next_cheese[0] >= state.grid_size:
            return replace(
                state,
                loss_reason="missed_cheese",
                scroll_offset_y=state.scroll_offset_y + amount,
            )

        walls = frozenset(
            shifted(position) for position in state.walls if shifted(position)[0] < state.grid_size
        )
        costs = {
            shifted(position): cost
            for position, cost in (state.costs or {}).items()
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
        if self.door_pos and self.state.jerry_pos == self.door_pos and self.door_target:
            next_map_path = os.path.join(self.map_dir, self.door_target)
            if os.path.exists(next_map_path):
                self.load_level(next_map_path)
                return True
        return False
