import random

from agents.base_agent import BaseAgent
from agents.search_utils import first_step_action, local_search_neighbors, manhattan, pos_to_action


class LocalBeamSearchAgent(BaseAgent):
    def __init__(self, k=5, max_steps=None, seed=0):
        # k: Số lượng "lính dù" (chùm tia) - số trạng thái tốt nhất luôn được giữ lại
        self.k = k
        # max_steps: Giới hạn số bước duyệt để tránh lặp vô hạn
        self.max_steps = max_steps
        # Khởi tạo bộ sinh số ngẫu nhiên với seed cố định để dễ bắt lỗi (tính tái lập)
        self._rng = random.Random(seed)
        self._visited_log = []
        self._current_path = []

    def set_seed(self, seed):
        # Hàm cấp lại seed mới nếu cần đổi sự ngẫu nhiên
        self._rng.seed(seed)

    def get_action(self, state):
        self._visited_log = []
        # Chạy thuật toán Beam Search để tìm nguyên một đường đi
        self._current_path = self._local_beam_search(state)
        # Chỉ trích xuất hành động (UP/DOWN/LEFT/RIGHT) của ô đầu tiên để thực thi
        return first_step_action(state.jerry_pos, self._current_path)

    def _step_limit(self, state):
        # Tính toán số bước tối đa, nếu không cấu hình thì bằng diện tích bản đồ
        return self.max_steps if self.max_steps is not None else state.grid_size * state.grid_size

    def _heuristic(self, state, pos):
        # Điểm đánh giá: Khoảng cách Manhattan + Tiền phạt lội bùn. 
        # LƯU Ý: Ở đây dùng dấu CỘNG (+). Khoảng cách xa thì điểm cao.
        # Thuật toán sẽ ưu tiên chọn các ô có điểm THẤP (gần đích nhất).
        return manhattan(pos, state.cheese_pos) + max(0.0, state.get_cost(pos) - 1.0)

    def _best_states(self, state, states):
        # Nhận vào 1 mảng các ô, lọc ra k ô ngon nhất (điểm thấp nhất)
        decorated = [
            # Gói mỗi ô thành Tuple: (Điểm số, Số random tie-breaker, Tọa độ, Đường đi)
            (self._heuristic(state, pos), self._rng.random(), pos, path)
            for pos, path in states
        ]
        # .sort() sẽ ưu tiên xếp các phần tử có 'Điểm số' (thông số đầu) nhỏ nhất lên đầu mảng
        decorated.sort()
        # Chặt lấy k phần tử trên cùng, tháo bỏ Điểm số và Số random, trả về Tọa độ & Đường đi gốc
        return [(pos, path) for _, _, pos, path in decorated[: self.k]]

    def _random_path_from_start(self, state, start):
        # Mô phỏng việc nhắm mắt chạy loạn xạ từ vạch xuất phát để rải rác lính dù
        current = start
        path = [start]
        # Chạy lung tung tối đa từ 1 đến kích thước bản đồ bước
        max_depth = max(1, min(state.grid_size, self._step_limit(state)))

        # Lặp random số bước
        for _ in range(self._rng.randint(1, max_depth)):
            neighbors = sorted(local_search_neighbors(state, current))
            if not neighbors:
                break
            # Chọn bừa 1 hướng lân cận để đi
            current = self._rng.choice(neighbors)
            path.append(current)
            if current == state.cheese_pos:
                break

        return current, path

    def _initial_states(self, state, start):
        # Giai đoạn 1: Tạo ra K lính dù rải rác ở các vị trí khác nhau
        states = []
        seen = set()
        attempts = 0

        # Cố gắng thả đủ K lính dù (nhưng giới hạn thử 20 lần để tránh treo máy nếu map quá bé)
        while len(states) < self.k and attempts < self.k * 20:
            attempts += 1
            # Thả 1 con chạy loạn xạ
            pos, path = self._random_path_from_start(state, start)
            # Nếu nó không dẫm chân tại chỗ và không rớt trúng ô đã có lính dù khác
            if pos != start and pos not in seen:
                states.append((pos, path)) # Đăng ký vị trí
                seen.add(pos)

        if states:
            return states

        # Nếu xui xẻo map quá bé không thả được lính dù, thì nhặt đại k ô xung quanh vạch xuất phát
        neighbors = sorted(local_search_neighbors(state, start))
        self._rng.shuffle(neighbors)
        return [(neighbor, [start, neighbor]) for neighbor in neighbors[: self.k]]

    def _local_beam_search(self, state):
        start = state.jerry_pos
        self._visited_log.append(start)

        # Trúng ngay phô mai từ gốc thì nghỉ luôn
        if start == state.cheese_pos:
            return [start]

        # Khởi tạo k vị trí lính dù đầu tiên
        current_states = self._initial_states(state, start)
        if not current_states:
            return [start]

        # Kiểm tra xem lính dù rớt xuống có trúng luôn phô mai không
        for pos, path in current_states:
            self._visited_log.append(pos)
            if pos == state.cheese_pos:
                self._current_path = path
                return path

        # Giai đoạn 2: Bắt đầu đi tìm phô mai
        for _ in range(self._step_limit(state)):
            neighbor_states = []
            
            # GOM THÔNG TIN: TẤT CẢ K lính dù cùng báo cáo về TẤT CẢ các ô lân cận của chúng
            for current, path in current_states:
                for neighbor in sorted(local_search_neighbors(state, current)):
                    candidate_path = path + [neighbor]
                    neighbor_states.append((neighbor, candidate_path)) # Đổ dồn hết vào 1 danh sách khổng lồ
                    self._visited_log.append(neighbor)

            # Nếu tất cả lính dù đều bị kẹt cứng (ngõ cụt tập thể) -> Chấp nhận thất bại, lấy đại ô ngon nhất hiện tại
            if not neighbor_states:
                _, best_path = self._best_states(state, current_states)[0]
                self._current_path = best_path
                return best_path

            # Kiểm tra xem trong cái đống ô lân cận gom được, có ô nào trúng phô mai không
            for neighbor, path in neighbor_states:
                if neighbor == state.cheese_pos:
                    self._current_path = path
                    return path

            # LỌC TOP K: Đem hàng đống ô lân cận đi chấm điểm, chém vứt hết, chỉ giữ lại đúng K ô xịn nhất
            # Và ngay lập tức biến K ô xịn nhất đó thành vị trí hiện tại của nhóm lính dù cho vòng lặp sau
            current_states = self._best_states(state, neighbor_states)

        # Nếu chạy hết sức chịu đựng (max_steps) mà không thấy phô mai, trả về cái đường ngon nhất có thể
        _, best_path = self._best_states(state, current_states)[0]
        self._current_path = best_path
        return best_path

    _pos_to_action = staticmethod(pos_to_action)
