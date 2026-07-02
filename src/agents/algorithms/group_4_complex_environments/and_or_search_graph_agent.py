from agents.base_agent import BaseAgent
from agents.search_utils import manhattan, pos_to_action, within_jump_limit
from core.action import Action
from core.environment import nondeterministic_outcomes


class AndOrSearchGraphAgent(BaseAgent):
    """
    Thuật toán tìm kiếm AND-OR dành cho môi trường không xác định (Nondeterministic).
    Ví dụ: Khi Jerry bước sang phải, có thể có gió thổi khiến Jerry bị trượt sang trái hoặc đứng yên.
    Vì vậy, Jerry không thể lập 1 đường đi cố định, mà phải lập ra một "Chiến lược" (Contingency Plan)
    để đối phó với MỌI trường hợp có thể xảy ra.
    """

    def __init__(self, max_nodes=2000):
        # Giới hạn số ô tối đa được phép duyệt trong lúc lập kế hoạch, tránh việc thuật toán chạy mãi không dừng
        self.max_nodes = max_nodes
        # Cuốn "Cẩm nang Kế hoạch B" tổng thể (Policy), được tạo ra 1 lần duy nhất ở đầu game
        self.plan = None
        # Đánh dấu xem Jerry hiện tại đang đứng ở trang nào, nhánh nào của cuốn Cẩm nang
        self.current_plan_node = None
        # Con đường lý tưởng (màu xanh lá) dùng để gửi cho UI vẽ lên màn hình game
        self._current_path = []
        # Lịch sử các ô đã duyệt qua trong lúc tính toán (để gửi cho UI vẽ màu vàng)
        self._visited_log = []
        # Kích thước bản đồ (sẽ được cập nhật sau khi lấy được dữ liệu state)
        self._grid_size = 0
        # Danh sách tọa độ các bức tường. Dùng frozenset() (tập hợp bất biến) để tra cứu siêu nhanh và tiết kiệm RAM
        self._walls = frozenset()

    def _get_transition_results(self, pos, action, state):
        return list(nondeterministic_outcomes(pos, action, state.walls, state.grid_size))

    def _actions_from(self, pos, state):
        actions = []
        for neighbor in state.get_neighbors(pos):
            if within_jump_limit(state, pos, neighbor):
                actions.append(pos_to_action(pos, neighbor))
        return sorted(set(actions), key=lambda action: action.value)

    def _outcome_score(self, pos, state):
        return manhattan(pos, state.cheese_pos)

    def _and_or_graph_search(self, state):
        # Đây là hàm KÍCH HOẠT toàn bộ quá trình lập kế hoạch
        # Xóa sạch lịch sử duyệt ô cũ (nếu có)
        self._visited_log = []
        # Lấy thông tin bản đồ hiện tại (Kích thước và các Tường chắn)
        self._grid_size = state.grid_size
        self._walls = state.walls
        
        # Bắt đầu gọi hàm đệ quy OR_SEARCH đầu tiên (Vì lượt đi đầu tiên là lượt của Jerry)
        # Truyền vào vị trí xuất phát, thông tin bản đồ, và 1 mảng 'path' rỗng (frozenset)
        plan = self._or_search(state.jerry_pos, state, frozenset())
        
        # Sau khi lập xong Cẩm nang Kế hoạch (plan):
        # Nếu thất bại (plan is None), đường đi = rỗng.
        # Nếu thành công, gọi hàm _extract_primary_path để tạo ra con đường lý tưởng nhất (màu xanh) vẽ lên UI
        self._current_path = [] if plan is None else self._extract_primary_path(plan, state.jerry_pos)
        
        return plan

    def _or_search(self, pos, state, path):
        """
        LƯỢT CỦA JERRY (OR - HOẶC):
        Jerry có nhiều hành động (Đi lên, xuống, trái, phải).
        Jerry chỉ cần HÀNH ĐỘNG NÀO ĐÓ (Một trong số chúng) mang lại chiến thắng là đủ.
        """
        # Nếu duyệt quá số node giới hạn, từ chối nhánh này (Trả về None) để tránh treo máy
        if len(self._visited_log) >= self.max_nodes:
            return None
        # Ghi nhận ô này vào danh sách đã đi qua để phục vụ cho giao diện UI
        self._visited_log.append(pos)

        # Trạng thái mục tiêu: Đã tới được ô chứa phô mai
        if pos == state.cheese_pos:
            return [] # Trả về mảng rỗng (Kế hoạch hoàn tất thành công, không cần đi thêm bước nào nữa)
        
        # Nếu ô hiện tại đã nằm trong con đường mình đang đi -> Bị kẹt vào vòng lặp lẩn quẩn
        if pos in path:
            return None # Kế hoạch nhánh này thất bại (Trả về None)

        # Cập nhật con đường hiện tại: Thêm ô vừa bước vào (pos) vào tập hợp các ô đã đi qua
        next_path = path | {pos}
        
        # Lấy danh sách các hướng có thể đi, và Sắp xếp ưu tiên các hướng có Heuristic tốt
        actions = sorted(
            self._actions_from(pos, state), # Lấy các hành động Hợp lệ (Không đụng tường)
            # Hàm sắp xếp: Tính xem hành động này có thể dẫn đến những ô kết quả nào. Lấy ô gần đích nhất (min outcome_score) làm mốc ưu tiên.
            key=lambda action: min(
                self._outcome_score(outcome, state)
                for outcome in self._get_transition_results(pos, action, state)
            ),
        )
        
        # Bắt đầu vòng lặp: Thử từng hành động một theo thứ tự ưu tiên
        for action in actions:
            # Truyền hành động này cho hàm AND_SEARCH để Môi trường (Gió) vùi dập và kiểm tra rủi ro
            plan = self._and_search(self._get_transition_results(pos, action, state), state, next_path, pos)
            
            # Nếu hàm AND_SEARCH trả về một plan (không phải None) -> Nghĩa là hành động này TUYỆT ĐỐI AN TOÀN trước mọi cơn gió
            if plan is not None:
                # Đóng gói và Trả về kế hoạch: [Hành động gốc, {Từ điển chứa các kịch bản nhánh do gió thổi}]
                return [action, plan]
                
        # Nếu đã thử qua TẤT CẢ các hành động mà Môi trường đều tìm ra rủi ro chí mạng -> Bó tay, trả về None
        return None

    def _and_search(self, outcomes, state, path, source_pos):
        """
        LƯỢT CỦA MÔI TRƯỜNG (AND - VÀ):
        Jerry vừa đưa ra 1 hành động. Môi trường có thể trả về n kết quả ngẫu nhiên.
        Để chiến thắng, Jerry phải có kế hoạch ứng phó cho TẤT CẢ (AND) các kết quả đó.
        """
        plan = {} # Tạo một cuốn Cẩm nang (Dictionary) để chứa Kế hoạch dự phòng cho từng rủi ro
        
        # Duyệt qua TẤT CẢ các kết quả (outcomes) có thể xảy ra do môi trường (Gió) thổi
        for outcome in outcomes:
            # Trường hợp 1: Gió cản bước, khiến Jerry giậm chân tại vị trí cũ (source_pos)
            if outcome == source_pos:
                # Ghi vào cẩm nang: "Nếu bị giậm chân tại chỗ, hãy cố gắng thực hiện LẠI hành động đó" (LOOP)
                plan[outcome] = "LOOP"
                continue # Bỏ qua vòng lặp, duyệt rủi ro tiếp theo
                
            # Trường hợp 2: Gió thổi bay Jerry sang một ô mới (outcome).
            # Phải gọi ngược lại hàm OR_SEARCH để Jerry từ ô mới này bắt đầu tìm đường đi tiếp
            subplan = self._or_search(outcome, state, path)
            
            # Nếu hàm OR_SEARCH trả về None -> Nghĩa là từ ô mới này đi đường nào cũng chết (Ngõ cụt)
            if subplan is None:
                # Chỉ cần 1 RỦI RO không có đường thoát, TOÀN BỘ KẾ HOẠCH BỊ HỦY BỎ. Lệnh trả về None ngay lập tức.
                return None
                
            # Nếu tìm được đường thoát (subplan hợp lệ) -> Ghi kịch bản này vào Cẩm nang
            plan[outcome] = subplan
            
        # Nếu xuất sắc vượt qua bài kiểm tra của mọi rủi ro -> Trả cuốn Cẩm nang Kế hoạch B này về cho hàm OR
        return plan

    def _extract_primary_path(self, plan, start):
        path = [start]
        current = start
        node = plan
        visited = {start}

        while isinstance(node, list) and len(node) == 2:
            action, branches = node
            outcomes = self._get_transition_results_from_grid(current, action)
            moved = next((outcome for outcome in outcomes if outcome != current), None)
            if moved is None or moved in visited or moved not in branches:
                break
            path.append(moved)
            visited.add(moved)
            current = moved
            node = branches[moved]
        return path

    def _get_transition_results_from_grid(self, pos, action):
        return list(nondeterministic_outcomes(pos, action, self._walls, self._grid_size))

    def _search(self, state):
        plan = self._and_or_graph_search(state)
        return [] if plan is None else self._current_path

    def get_action(self, state):
        """
        CƠ CHẾ THỰC THI (Execution Phase):
        AI không tính toán lại từ đầu ở mỗi bước nữa, mà sẽ "Dò kế hoạch" (Policy) đã lập 1 lần duy nhất.
        """
        self._grid_size = state.grid_size # Lưu kích thước map
        self._walls = state.walls # Lưu vị trí tường

        # KIỂM TRA KẾT QUẢ BƯỚC ĐI VỪA RỒI: 
        # Nếu mình đang cầm Cẩm nang trên tay, và đã đi được ít nhất 1 bước (có _last_pos)
        if self.current_plan_node and hasattr(self, "_last_pos"):
            # Trích xuất dữ liệu của Cẩm nang trang hiện tại (Bỏ qua hành động gốc _, chỉ lấy phần Cẩm nang branches)
            _, branches = self.current_plan_node
            # Quan sát xem bước vừa rồi Môi trường đã thực sự ném Jerry vào tọa độ nào (outcome)
            outcome = branches.get(state.jerry_pos)
            
            # Đối chiếu vào cẩm nang
            if outcome == "LOOP":
                # Nếu cẩm nang bảo LOOP -> Jerry bị giậm chân tại chỗ. KHÔNG lật trang, giữ nguyên kế hoạch cũ để thử đi lại.
                pass
            else:
                # Nếu bị văng sang ô mới (outcome) -> Lật Cẩm nang sang trang (Subplan) tương ứng để đi tiếp.
                self.current_plan_node = outcome

        # NẾU CHƯA CÓ KẾ HOẠCH (Ví dụ: Lúc mới bắt đầu Game)
        if not self.current_plan_node:
            # Đứng im và chạy thuật toán AND_SEARCH để lập Kế hoạch tổng thể
            self.plan = self._and_or_graph_search(state)
            # Cầm cuốn Cẩm nang (Policy) vừa lập lên tay
            self.current_plan_node = self.plan
            
        # Nếu chạy thuật toán xong mà vẫn không tìm ra Kế hoạch (Bị nhốt kín vòng vây)
        if not self.current_plan_node:
            self._current_path = [] # Xóa đường vẽ UI
            return Action.STAY # Bất lực, đứng im chịu trận

        # ĐỌC LỆNH TỪ CẨM NANG: Lấy hành động (action) cần làm ở trang Cẩm nang hiện tại
        action, _ = self.current_plan_node
        self._last_pos = state.jerry_pos # Lưu lại vị trí trước khi bước để hiệp sau đối chiếu gió thổi
        
        # Vẽ lại con đường lý tưởng màu xanh lá lên màn hình dựa vào những trang Cẩm nang tiếp theo
        self._current_path = self._extract_primary_path(self.current_plan_node, state.jerry_pos)
        
        # Gửi hành động cho Game engine thực thi
        return action

    _pos_to_action = staticmethod(pos_to_action)
