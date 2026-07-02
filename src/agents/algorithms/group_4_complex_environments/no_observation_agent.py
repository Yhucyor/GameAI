import heapq

from agents.base_agent import BaseAgent
from agents.search_utils import CARDINAL_ACTIONS, manhattan, pos_to_action, within_jump_limit
from core.action import Action
from core.environment import ACTION_DELTAS


class NoObservationAgent(BaseAgent):
    """Conformant planner that localizes blind Jerry from a belief-state set."""

    # GRID_ACTIONS = CARDINAL_ACTIONS # DEAD CODE (Không sử dụng)
    PLATFORMER_ACTIONS = (
        Action.LEFT,
        Action.RIGHT,
        Action.JUMP,
        Action.JUMP_LEFT,
        Action.JUMP_RIGHT,
        Action.DOWN,
    )
    # Khởi tạo
    def __init__(self, max_localization_steps=80, max_belief_nodes=20000):
        self.max_localization_steps = max_localization_steps # Số bước tối đa để định vị.
        self.max_belief_nodes = max_belief_nodes # Số nút tối đa để định vị.
        self.plan = [] # Kế hoạch.
        self._visited_log = [] # Lịch sử đã ghé thăm.
        self._current_path = [] # Đường đi hiện tại.
        self._last_localization_plan = [] # Kế hoạch định vị cuối cùng.
        self._last_localized_position = None     # Vị trí định vị cuối cùng.
        self._last_belief_size = None # Kích thước tin tưởng cuối cùng.

    # @staticmethod
    # def _is_platformer_state(state):
    #     return True # DEAD CODE (Luôn trả về True, phần Grid bị vô hiệu hóa)
    
    # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
    @staticmethod
    def _can_stand(state, pos): # Vị trí hiện tại.
        row, col = pos # Tọa độ hàng và cột.
        return state.is_walkable(pos) and (row + 1 >= state.grid_size or (row + 1, col) in state.walls) # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
    
    # Lấy tất cả các vị trí có thể đứng ở trạng thái hiện tại.
    def _get_possible_positions(self, state): # Trả về tất cả các vị trí có thể đứng ở trạng thái hiện tại.
        cells = {
            (row, column) # Tọa độ hàng và cột.
            for row in range(state.grid_size) # Lặp lại số lần bằng kích thước bản đồ.
            for column in range(state.grid_size) # Lặp lại số lần bằng kích thước bản đồ.
            if state.is_walkable((row, column)) # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
        }
        # if self._is_platformer_state(state):
        standing_cells = {cell for cell in cells if self._can_stand(state, cell)} # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
        return standing_cells or cells # Trả về tất cả các vị trí có thể đứng ở trạng thái hiện tại.
        # return cells # DEAD CODE

    @staticmethod # Phương thức tĩnh
    def _bounding_box_size(belief_state): # Kích thước hộp giới hạn.
        if not belief_state: # Nếu không có trạng thái
            return 0 # Trả về 0
        rows = [position[0] for position in belief_state] # Tọa độ hàng.
        columns = [position[1] for position in belief_state] # Tọa độ cột.
        return max(rows) - min(rows) + max(columns) - min(columns) # Kích thước hộp giới hạn.

    @staticmethod # Phương thức tĩnh
    def _distance(pos, goal): # Khoảng cách. 
        return manhattan(pos, goal) # Tính khoảng cách Manhattan.

    def _actions_for_state(self, state): # Các hành động cho trạng thái.
        return self.PLATFORMER_ACTIONS # Luôn chạy platformer
        # return self.PLATFORMER_ACTIONS if self._is_platformer_state(state) else self.GRID_ACTIONS

    # def _apply_grid_action_to_position(self, position, action, state):
    #     delta_row, delta_col = ACTION_DELTAS.get(action, (0, 0))
    #     candidate = position[0] + delta_row, position[1] + delta_col
    #     return candidate if state.is_walkable(candidate) else position # DEAD CODE
    # Rơi xuống vị trí đứng.
    def _fall_to_standing_position(self, position, state): # Trả về vị trí đứng sau khi rơi xuống.
        row, col = position # Tọa độ hàng và cột.
        while row + 1 < state.grid_size and state.is_walkable((row + 1, col)): # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
            row += 1 # Rơi xuống.
        return row, col # Trả về vị trí đứng.
    # Áp dụng hành động platformer.
    def _apply_platformer_action_to_position(self, position, action, state): # Trả về vị trí sau khi áp dụng hành động.
        row, col = position # Tọa độ hàng và cột.
        horizontal_delta = 0 # Độ lệch ngang.
        should_jump = False # Có nên nhảy không.

        if action == Action.LEFT: # Nếu hành động là sang trái
            horizontal_delta = -1 # Độ lệch ngang là -1
        elif action == Action.RIGHT: # Nếu hành động là sang phải
            horizontal_delta = 1 # Độ lệch ngang là 1
        elif action == Action.JUMP: # Nếu hành động là nhảy
            should_jump = True # Có nên nhảy
        elif action == Action.JUMP_LEFT: # Nếu hành động là nhảy sang trái
            should_jump = True # Có nên nhảy
            horizontal_delta = -1 # Độ lệch ngang là -1
        elif action == Action.JUMP_RIGHT: # Nếu hành động là nhảy sang phải
            should_jump = True # Có nên nhảy
            horizontal_delta = 1 # Độ lệch ngang là 1

        if should_jump and self._can_stand(state, (row, col)): # Nếu có nên nhảy và có thể đứng ở vị trí hiện tại
            for _ in range(3): # Lặp lại 3 lần
                candidate = (row - 1, col) # Tọa độ ứng viên
                if not state.is_walkable(candidate): # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
                    break # Thoát vòng lặp
                row -= 1 # Rơi xuống

        if horizontal_delta: # Nếu có độ lệch ngang
            candidate = (row, col + horizontal_delta) # Tọa độ ứng viên
            if state.is_walkable(candidate): # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
                col += horizontal_delta # Độ lệch ngang

        return self._fall_to_standing_position((row, col), state) # Rơi xuống vị trí đứng.

    def _apply_action_to_position(self, position, action, state): # Trả về vị trí sau khi áp dụng hành động.
        return self._apply_platformer_action_to_position(position, action, state) # Áp dụng hành động platformer.
        # if self._is_platformer_state(state):
        #     return self._apply_platformer_action_to_position(position, action, state) # Áp dụng hành động platformer.
        # return self._apply_grid_action_to_position(position, action, state) # DEAD CODE
    # Áp dụng hành động platformer.
    def _apply_platformer_action_to_position(self, position, action, state): # Trả về vị trí sau khi áp dụng hành động.
        row, col = position # Tọa độ hàng và cột.
        horizontal_delta = 0 # Độ lệch ngang.
        should_jump = False # Có nên nhảy không.

        if action == Action.LEFT: # Nếu hành động là sang trái
            horizontal_delta = -1 # Độ lệch ngang là -1
        elif action == Action.RIGHT: # Nếu hành động là sang phải
            horizontal_delta = 1 # Độ lệch ngang là 1
        elif action == Action.JUMP: # Nếu hành động là nhảy
            should_jump = True # Có nên nhảy
        elif action == Action.JUMP_LEFT: # Nếu hành động là nhảy sang trái
            should_jump = True # Có nên nhảy
            horizontal_delta = -1 # Độ lệch ngang là -1
        elif action == Action.JUMP_RIGHT: # Nếu hành động là nhảy sang phải
            should_jump = True # Có nên nhảy
            horizontal_delta = 1 # Độ lệch ngang là 1

        if should_jump and self._can_stand(state, (row, col)): # Nếu có nên nhảy và có thể đứng ở vị trí hiện tại
            for _ in range(3): # Lặp lại 3 lần
                candidate = (row - 1, col) # Tọa độ ứng viên
                if not state.is_walkable(candidate): # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
                    break # Thoát vòng lặp
                row -= 1 # Rơi xuống

        if horizontal_delta: # Nếu có độ lệch ngang
            candidate = (row, col + horizontal_delta) # Tọa độ ứng viên
            if state.is_walkable(candidate): # Kiểm tra xem có thể đứng ở vị trí hiện tại không.
                col += horizontal_delta # Độ lệch ngang

        return self._fall_to_standing_position((row, col), state) # Rơi xuống vị trí đứng.
    # Áp dụng hành động.
    def _apply_action_to_position(self, position, action, state): # Trả về vị trí sau khi áp dụng hành động.
        return self._apply_platformer_action_to_position(position, action, state) # Áp dụng hành động platformer.
        # if self._is_platformer_state(state): # Kiểm tra xem có phải là trạng thái platformer không.
        #     return self._apply_platformer_action_to_position(position, action, state) # Áp dụng hành động platformer.
        # return self._apply_grid_action_to_position(position, action, state) # DEAD CODE

    def _simulate_action(self, belief_state, action, state): # Mô phỏng hành động.
        return frozenset(
            self._apply_action_to_position(position, action, state)
            for position in belief_state
        ) # Tập hợp các vị trí sau khi áp dụng hành động.

    def _belief_priority(self, belief, depth): # Ưu tiên belief.
        return (len(belief), self._bounding_box_size(belief), depth) # Trả về độ ưu tiên.
    # Localize belief. Localize belief là quá trình tìm kiếm vị trí chính xác của Jerry.
    # Nó hoạt động bằng cách xây dựng một cây tìm kiếm, trong đó mỗi nút là một tập hợp các vị trí có thể của Jerry.
    def _localize_belief(self, initial_belief, state): # Localize belief.
        frontier = [] # Hàng đợi.
        counter = 0 # Bộ đếm.
        heapq.heappush(
            frontier,
            (*self._belief_priority(initial_belief, 0), counter, initial_belief, []),
        ) # Thêm belief ban đầu vào hàng đợi.
        best_depth = {initial_belief: 0} # Độ sâu tốt nhất.
        expanded = 0 # Số belief đã mở rộng.
        best_belief = initial_belief # Belief tốt nhất.

        while frontier and expanded < self.max_belief_nodes: # Lặp lại khi có belief và chưa đạt số belief tối đa.
            _, _, depth, _, belief, plan = heapq.heappop(frontier) # Lấy belief có độ ưu tiên cao nhất.
            if depth != len(plan) or depth > best_depth.get(belief, float("inf")): # Nếu độ sâu không bằng độ dài plan hoặc độ sâu lớn hơn độ sâu tốt nhất.
                continue

            expanded += 1 # Tăng số belief đã mở rộng.
            if len(belief) < len(best_belief): # Nếu độ sâu nhỏ hơn độ sâu tốt nhất.
                best_belief = belief # Cập nhật belief tốt nhất.
            if belief: # Nếu có belief.
                self._visited_log.append(min(belief)) # Thêm belief vào log.
            if len(belief) == 1:
                self._last_belief_size = 1 # Cập nhật kích thước belief cuối cùng.
                return plan, belief
            if depth >= self.max_localization_steps: # Nếu độ sâu lớn hơn độ sâu tối đa.
                continue

            for action in self._actions_for_state(state): # Lặp lại các hành động.
                next_belief = self._simulate_action(belief, action, state)
                if next_belief == belief: # Nếu belief không thay đổi.
                    continue
                next_depth = depth + 1
                if next_depth >= best_depth.get(next_belief, float("inf")):# Nếu độ sâu lớn hơn độ sâu tốt nhất.
                    continue
                best_depth[next_belief] = next_depth # Cập nhật độ sâu tốt nhất.
                counter += 1 # Tăng bộ đếm.
                heapq.heappush(
                    frontier,
                    (*self._belief_priority(next_belief, next_depth), counter, next_belief, plan + [action]),
                )

        self._last_belief_size = len(best_belief) # Cập nhật kích thước belief cuối cùng.   
        return None, None
    # Tìm kiếm plan.
    def _find_conformant_plan(self, state): # Tìm kiếm plan.
        initial_belief = frozenset(self._get_possible_positions(state)) # Khởi tạo belief.
        localization_plan, localized_belief = self._localize_belief(initial_belief, state) # Localize belief.
        
        if localized_belief is None or len(localized_belief) != 1: # Nếu belief không có hoặc không phải là một vị trí.
            self._last_localization_plan = [] # Reset plan localization.
            self._last_localized_position = None # Reset vị trí localized.
            return [] # Trả về plan rỗng.

        localized_position = next(iter(localized_belief)) # Lấy vị trí localized.
        self._last_localization_plan = list(localization_plan) # Cập nhật plan localization.
        self._last_localized_position = localized_position # Cập nhật vị trí localized.

        route = self._astar(localized_position, state.cheese_pos, state) # Tìm kiếm route.
        if not route: # Nếu không tìm thấy route.
            return localization_plan # Trả về plan localization.
        route_actions = [pos_to_action(a, b) for a, b in zip(route, route[1:])] # Chuyển đổi route thành hành động.
        return localization_plan + route_actions # Trả về plan hoàn chỉnh.
    # Tìm kiếm A*. A* là một thuật toán tìm kiếm đường đi ngắn nhất.
    def _astar(self, start, goal, state): # Tìm kiếm A*.
        frontier = [(self._distance(start, goal), 0, 0, start, [start])] # Hàng đợi.
        best_cost = {start: 0} # Chi phí tốt nhất.
        counter = 0 # Bộ đếm.

        while frontier: # Lặp lại khi có frontier.
            _, cost, _, current, path = heapq.heappop(frontier) # Lấy frontier có chi phí tốt nhất.
            if current == goal: # Nếu frontier là đích.
                return path # Trả về path.
            if cost > best_cost.get(current, float("inf")): # Nếu chi phí lớn hơn chi phí tốt nhất.
                continue

            for neighbor in state.get_neighbors(current): # Lặp lại các neighbor.
                if not within_jump_limit(state, current, neighbor): # Kiểm tra xem có thể nhảy đến neighbor không.
                    continue
                new_cost = cost + 1 # Tăng chi phí.
                if new_cost >= best_cost.get(neighbor, float("inf")): # Nếu chi phí lớn hơn chi phí tốt nhất.
                    continue
                best_cost[neighbor] = new_cost # Cập nhật chi phí tốt nhất.
                counter += 1 # Tăng bộ đếm.
                heapq.heappush(
                    frontier,
                    (new_cost + self._distance(neighbor, goal), new_cost, counter, neighbor, path + [neighbor]),
                )
        return [] # Trả về [] nếu không tìm thấy route.

    # def _search(self, state):
    #     self._visited_log = []
    #     current = state.jerry_pos
    #     path = [current]
    #     for action in self._find_conformant_plan(state):
    #         current = self._apply_action_to_position(current, action, state)
    #         path.append(current)
    #     self._current_path = path
    #     return path # DEAD CODE (Hàm get_action đã viết đè và không gọi hàm này)
    
    # Hàm get_action để lấy hành động.
    def get_action(self, state): # Hàm get_action để lấy hành động. 
        self._visited_log = [] # Xóa log.
        if not self.plan: # Nếu không có plan.
            self.plan = self._find_conformant_plan(state) # Tìm kiếm plan.
        if not self.plan: # Nếu không có plan.
            self._current_path = [state.jerry_pos] # Reset plan.
            return Action.STAY
        return self.plan.pop(0)

    # _pos_to_action = staticmethod(pos_to_action) # DEAD CODE
