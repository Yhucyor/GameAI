from agents.base_agent import BaseAgent
from core.action import Action


class AndOrSearchGraphAgent(BaseAgent):
    """
    Đại diện cho Thuật toán Tìm kiếm Đồ thị AND-OR (AND-OR Search Graph).
    Dành cho môi trường không xác định (nondeterministic).

    Cơ chế hoạt động:
    1. Ở mỗi Nút OR, tác tử lựa chọn một hành động (UP, DOWN, LEFT, RIGHT).
    2. Ở mỗi Nút AND, hành động dẫn đến nhiều kết quả có thể xảy ra
       (Ví dụ: đi thành công hoặc trượt chân ở lại chỗ cũ).
    3. Kế hoạch (Conditional Plan) thành công nếu mọi nhánh kết quả
       của nút AND đều dẫn đến mục tiêu.
    4. Trích xuất đường đi chính (Primary Path) để cung cấp cho
       Visualizer vẽ hoạt ảnh.
    """

    def __init__(self):
        self.plan = None
        self.current_plan_node = None
        self._visited_log = []
        self._current_path = []
        self._grid_size = 0
        self._walls = frozenset()

    def _get_transition_results(self, pos, action, state):
        """
        Trả về danh sách các vị trí có thể xảy ra khi thực hiện hành động tại pos.

        Giả lập tính không xác định của môi trường:
        - Kết quả 1 (Primary): Di chuyển thành công theo hướng hành động.
        - Kết quả 2 (Secondary Stay): Trượt chân, đứng yên tại chỗ cũ.
        """
        r, c = pos
        dr, dc = 0, 0

        if action == Action.UP:
            dr = -1
        elif action == Action.DOWN:
            dr = 1
        elif action == Action.LEFT:
            dc = -1
        elif action == Action.RIGHT:
            dc = 1

        nr, nc = r + dr, c + dc

        if (
            0 <= nr < state.grid_size
            and 0 <= nc < state.grid_size
            and (nr, nc) not in state.walls
        ):
            primary = (nr, nc)
        else:
            primary = pos

        secondary_stay = pos

        return list({primary, secondary_stay})

    def _and_or_graph_search(self, state):
        """
        Tìm kiếm đồ thị AND-OR xuất phát từ vị trí hiện tại của Jerry.
        Trả về một conditional plan hoặc None nếu thất bại.
        """
        start = state.jerry_pos
        self._visited_log = []
        return self._or_search(start, state, [])

    def _or_search(self, pos, state, path):
        """
        Tìm kiếm tại nút OR (chọn hành động).
        """

        if pos == state.cheese_pos:
            return []

        if pos in path:
            return None

        self._visited_log.append(pos)

        actions = [
            Action.UP,
            Action.DOWN,
            Action.LEFT,
            Action.RIGHT
        ]

        for action in actions:
            outcomes = self._get_transition_results(pos, action, state)

            sub_plan = self._and_search(
                outcomes,
                action,
                state,
                [pos] + path
            )

            if sub_plan is not None:
                return [action, sub_plan]

        return None

    def _and_search(self, outcomes, action, state, path):
        """
        Tìm kiếm tại nút AND
        (xử lý mọi kết quả có thể xảy ra của hành động).
        """

        current_pos = path[0]  # FIX: path[0] là vị trí hiện tại (vì path = [pos] + path)

        has_progress = any(
            outcome != current_pos
            for outcome in outcomes
        )

        if not has_progress:
            return None

        plan = {}

        for outcome in outcomes:

            if outcome == current_pos:
                plan[outcome] = "LOOP"

            else:
                sub_plan = self._or_search(
                    outcome,
                    state,
                    path
                )

                if sub_plan is None:
                    return None

                plan[outcome] = sub_plan

        return plan

    def _extract_primary_path(self, plan, start):
        """
        Trích xuất đường đi chính từ kế hoạch có điều kiện
        (conditional plan) để phục vụ vẽ đồ họa hiển thị.
        """

        path = [start]
        curr = start
        curr_plan = plan
        visited = {start}

        while (
            curr_plan
            and isinstance(curr_plan, list)
            and len(curr_plan) == 2
        ):
            action, outcomes_dict = curr_plan

            r, c = curr
            dr, dc = 0, 0

            if action == Action.UP:
                dr = -1
            elif action == Action.DOWN:
                dr = 1
            elif action == Action.LEFT:
                dc = -1
            elif action == Action.RIGHT:
                dc = 1

            nr, nc = r + dr, c + dc

            if (
                0 <= nr < self._grid_size
                and 0 <= nc < self._grid_size
                and (nr, nc) not in self._walls
            ):
                primary = (nr, nc)
            else:
                primary = curr

            if primary == curr or primary not in outcomes_dict:
                break

            next_plan = outcomes_dict[primary]

            if next_plan == "LOOP":
                break

            path.append(primary)
            curr = primary
            curr_plan = next_plan

            if curr in visited:
                break

            visited.add(curr)

        return path

    def get_action(self, state):
        """
        Hàm chính được Engine gọi để lấy hành động tiếp theo của Jerry.
        Tự động theo dõi việc thực thi kế hoạch có điều kiện.
        """

        self._visited_log = []
        self._grid_size = state.grid_size
        self._walls = state.walls

        if (
            self.current_plan_node
            and hasattr(self, "_last_pos")
            and hasattr(self, "_last_action")
        ):
            last_action, outcomes_dict = self.current_plan_node
            actual_pos = state.jerry_pos

            if actual_pos in outcomes_dict:
                next_node = outcomes_dict[actual_pos]

                if next_node == "LOOP":
                    pass
                else:
                    self.current_plan_node = next_node

            else:
                self.current_plan_node = None

        if (
            not self.current_plan_node
            or state.jerry_pos == state.cheese_pos
        ):
            self.plan = self._and_or_graph_search(state)
            self.current_plan_node = self.plan

        if not self.current_plan_node:
            self._current_path = []
            return Action.STAY

        action, outcomes_dict = self.current_plan_node

        self._last_pos = state.jerry_pos
        self._last_action = action

        self._current_path = self._extract_primary_path(
            self.current_plan_node,
            state.jerry_pos
        )

        return action

    def get_visited_log(self):
        """
        Trả về lịch sử các ô đã được thuật toán duyệt qua
        trong lúc suy nghĩ.
        """
        return self._visited_log