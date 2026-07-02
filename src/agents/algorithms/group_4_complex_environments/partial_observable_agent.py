import heapq
from dataclasses import replace

from agents.base_agent import BaseAgent
from agents.search_utils import manhattan, pos_to_action
from core.action import Action
from core.environment import visible_positions


class PartialObservableAgent(BaseAgent):
    """Online planning from a belief map built from local percepts."""
    PLATFORMER_ACTIONS = ( 
        Action.LEFT,
        Action.RIGHT,
        Action.JUMP,
        Action.JUMP_LEFT,
        Action.JUMP_RIGHT,
        Action.DOWN,
        Action.STAY,
    )

    def __init__(self, vision_radius=None, max_nodes=2000):
        # Tầm nhìn của Jerry (bán kính ô xung quanh). Ngoài vùng này là sương mù.
        self.vision_radius = vision_radius
        # Giới hạn số ô tối đa A* được phép duyệt để tránh treo máy.
        self.max_nodes = max_nodes
        # Sổ tay ghi chép trí nhớ: Tọa độ những bức tường đã nhìn thấy.
        self.known_walls = set()
        # Sổ tay ghi chép trí nhớ: Tọa độ những ô đất trống (an toàn) đã nhìn thấy.
        self.known_free = set()
        # Kế hoạch tạm thời: Danh sách tọa độ dự kiến đi qua. (Sẽ xóa lập lại nếu đụng tường chưa biết)
        self.current_path = []
        # Kế hoạch tạm thời: Danh sách lệnh di chuyển tương ứng.
        self.current_actions = []
        # Các biến nội bộ dùng để xuất dữ liệu vẽ đường (tia đỏ) lên màn hình UI.
        self._current_path = []
        self._current_actions = []
        # Lưu vết các ô AI đã tưởng tượng duyệt qua (để vẽ các chấm vàng lên màn hình).
        self._visited_log = []

    def _visible_positions(self, state):
        radius = state.vision_radius if self.vision_radius is None else self.vision_radius
        return visible_positions(state.jerry_pos, state.grid_size, radius)

    def _update_belief_state(self, state):
        visible = self._visible_positions(state)
        visible_walls = {pos for pos in visible if pos in state.walls}
        self.known_walls.update(visible_walls)
        self.known_free.update(pos for pos in visible if pos not in visible_walls)
        self.known_free.add(state.jerry_pos)
        self.known_free.difference_update(self.known_walls)

    @staticmethod
    def _heuristic(pos, goal):
        return manhattan(pos, goal)

    @staticmethod
    def _in_bounds(pos, state):
        row, column = pos
        return 0 <= row < state.grid_size and 0 <= column < state.grid_size

    def _is_blocked(self, pos, state, use_true_walls=False):
        if not self._in_bounds(pos, state):
            return True
        walls = state.walls if use_true_walls else self.known_walls
        return pos in walls

    def _has_ground(self, pos, state, use_true_walls=False):
        row, column = pos
        below = (row + 1, column)
        if below[0] >= state.grid_size:
            return True
        if use_true_walls:
            return below in state.walls
        if below in self.known_walls:
            return True
        if below in self.known_free:
            return False
        return True

    def _apply_vertical_motion(self, row, column, velocity_y, state, use_true_walls=False):
        step = 1 if velocity_y > 0 else -1
        for _ in range(abs(velocity_y)):
            next_row = row + step
            if self._is_blocked((next_row, column), state, use_true_walls):
                return row, 0
            row = next_row
        return row, velocity_y

    def _apply_horizontal_motion(self, row, column, action, state, use_true_walls=False):
        if action == Action.LEFT:
            candidate = (row, column - 1)
        elif action == Action.RIGHT:
            candidate = (row, column + 1)
        else:
            return column
        return column if self._is_blocked(candidate, state, use_true_walls) else candidate[1]

    def _step_platformer(self, pos, velocity_y, action, state, use_true_walls=False):
        row, column = pos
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

        if action == Action.JUMP and self._has_ground((row, column), state, use_true_walls):
            velocity_y = -3

        velocity_y += 1
        row, velocity_y = self._apply_vertical_motion(row, column, velocity_y, state, use_true_walls)
        column = self._apply_horizontal_motion(row, column, horizontal, state, use_true_walls)
        return (row, column), velocity_y

    def _platformer_successors(self, node, state, use_true_walls=False):
        pos, velocity_y = node
        for action in self.PLATFORMER_ACTIONS:
            next_pos, next_velocity = self._step_platformer(pos, velocity_y, action, state, use_true_walls)
            if next_pos == pos and next_velocity == velocity_y and action != Action.STAY:
                continue
            yield action, next_pos, next_velocity

    def _replanning_astar(self, state):
        start = (state.jerry_pos, state.jerry_velocity_y)
        goal = state.cheese_pos
        frontier = [(self._heuristic(state.jerry_pos, goal), 0, 0, start, [state.jerry_pos], [])]
        best_cost = {start: 0}
        counter = 0

        while frontier and len(self._visited_log) < self.max_nodes:
            _, cost, _, node, path, actions = heapq.heappop(frontier)
            if cost > best_cost.get(node, float("inf")):
                continue

            current_pos, _ = node
            self._visited_log.append(current_pos)
            if current_pos == goal:
                return path, actions

            for action, next_pos, next_velocity in self._platformer_successors(node, state):
                next_node = (next_pos, next_velocity)
                new_cost = cost + 1
                if new_cost >= best_cost.get(next_node, float("inf")):
                    continue
                best_cost[next_node] = new_cost
                counter += 1
                heapq.heappush(
                    frontier,
                    (
                        new_cost + self._heuristic(next_pos, goal),
                        new_cost,
                        counter,
                        next_node,
                        path + [next_pos],
                        actions + [action],
                    ),
                )
        return [], []

    def _execute_planned_step(self, current, velocity_y, action, planned_next, state):
        actual_next, actual_velocity = self._step_platformer(current, velocity_y, action, state, use_true_walls=True)
        if actual_next != planned_next:
            self.known_walls.add(planned_next)
            self.known_free.discard(planned_next)
        return actual_next, actual_velocity

    def _search(self, state):
        self.known_walls = set()
        self.known_free = set()
        self._visited_log = []
        self._current_actions = []
        current = state.jerry_pos
        velocity_y = state.jerry_velocity_y
        path = [current]

        for _ in range(state.grid_size * state.grid_size * 4):
            view = replace(state, jerry_pos=current, jerry_velocity_y=velocity_y)
            self._update_belief_state(view)
            plan, actions = self._replanning_astar(view)
            if len(plan) < 2 or not actions:
                break

            action = actions[0]
            planned_next = plan[1]
            current, velocity_y = self._execute_planned_step(current, velocity_y, action, planned_next, state)
            self._current_actions.append(action)
            path.append(current)
            if current == state.cheese_pos:
                break

        self._current_path = path
        return path

    def get_action(self, state):
        self._visited_log = []
        self._update_belief_state(state)
        if self.current_path and self.current_path[0] in self.known_walls:
            self.current_path = []
            self.current_actions = []
        if not self.current_actions:
            path, actions = self._replanning_astar(state)
            self._current_path = path
            self._current_actions = actions
            if not actions:
                return Action.STAY
            self.current_path = path[1:]
            self.current_actions = actions
        if self.current_path:
            self.current_path.pop(0)
        return self.current_actions.pop(0)

    _pos_to_action = staticmethod(pos_to_action)
