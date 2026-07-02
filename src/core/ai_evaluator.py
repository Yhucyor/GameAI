import time
from typing import Iterable, List

from agents.registry import AlgorithmUnavailableError, get_algorithm
from agents.search_result import SearchResult
from agents.search_utils import CARDINAL_ACTIONS
from core.boss_logic import BossLogic
from core.environment import apply_grid_action


class AIEvaluator:
    """Runs registered algorithms and returns normalized search results."""

    @staticmethod
    def _path_cost(state, path) -> float:
        """Hàm tính tổng chi phí (cost) của đoạn đường mà AI đã tìm ra."""
        if not path:
            return 0.0 # Nếu không có đường đi, chi phí bằng 0
        
        # Nếu điểm đầu tiên trong mảng path là vị trí hiện tại của Jerry, ta bỏ qua nó (start_index = 1)
        # để không tính phí đứng yên, chỉ tính phí của các ô sẽ bước tới.
        start_index = 1 if path[0] == state.jerry_pos else 0
        
        # Duyệt qua từng ô trong đoạn đường, hỏi bản đồ xem ô đó tốn bao nhiêu cost và cộng dồn lại
        return sum(state.get_cost(position) for position in path[start_index:])

    @staticmethod
    def _is_success(state, engine, path, spec=None) -> bool:
        """Hàm kiểm tra xem thuật toán có tìm được đường đến miếng phô mai thành công không."""
        if not path:
            return False # Không tìm được đường -> Thất bại
        
        # Kiểm tra phần tử cuối cùng của mảng đường đi có trùng với tọa độ của phô mai hay không
        return path[-1] == state.cheese_pos

    @staticmethod
    def _simulate_adversarial(agent, state, engine, max_steps=30):
        """Hàm chuyên dụng mô phỏng trận đấu theo lượt giữa Jerry và Boss (Minimax/Alpha-Beta)"""
        from core.action import Action

        path = [state.jerry_pos] # Mảng lưu tọa độ các bước đi của Jerry
        history_states = [state] # Mảng lưu lại toàn bộ ảnh chụp bản đồ qua từng lượt (để UI phát lại)
        current_state = state

        # Cho phép trận đấu diễn ra tối đa 30 lượt (tránh vòng lặp vô hạn nếu 2 bên cứ nhảy qua nhảy lại)
        for _ in range(max_steps):
            # Nếu Jerry đã ăn được phô mai, kết thúc trận đấu
            if current_state.jerry_pos == current_state.cheese_pos:
                break

            # LƯỢT CỦA JERRY: Gọi AI của Jerry suy nghĩ xem nên đi hướng nào
            action = agent.get_action(current_state)
            if action == Action.STAY:
                break # Nếu AI chọn đứng im (hoặc đầu hàng), kết thúc trận đấu

            # Di chuyển Jerry trên bản đồ mô phỏng
            jerry_pos = apply_grid_action(
                current_state.jerry_pos,
                action if action in CARDINAL_ACTIONS else Action.STAY,
                current_state.walls,
                current_state.grid_size,
            )
            current_state = current_state.apply_jerry_state(jerry_pos) # Cập nhật vị trí mới vào bản đồ

            # LƯỢT CỦA BOSS: Duyệt qua tất cả kẻ địch trên bản đồ
            new_enemies = []
            for eid, etype, epos, ehp in current_state.enemies:
                # Nếu kẻ địch là Boss hút bụi, Boss đối kháng hoặc Tom...
                if etype in ["vacuum_boss", "enemy_adversarial", "tom"]:
                    # Cho Boss tự suy nghĩ và di chuyển đuổi theo Jerry
                    epos = BossLogic.move(current_state, etype, epos)
                new_enemies.append((eid, etype, epos, ehp))
            
            # Cập nhật lại vị trí mới của Boss vào bản đồ
            current_state = current_state.apply_enemies_state(tuple(new_enemies))

            # Lưu lại dữ liệu lượt đi này vào lịch sử
            path.append(current_state.jerry_pos)
            history_states.append(current_state)

            # KIỂM TRA VA CHẠM: Xem sau lượt đi vừa rồi Boss có vồ được Jerry chưa?
            for _, etype, epos, _ in current_state.enemies:
                if etype in ["vacuum_boss", "enemy_adversarial", "tom"]:
                    if BossLogic.hits_jerry(current_state, etype, epos):
                        # Nếu bị bắt, trả về kết quả (thua) ngay lập tức
                        return path, history_states

        # Trả về toàn bộ đoạn đường đã đi và lịch sử bản đồ
        return path, history_states

    @staticmethod
    def run(algo_name: str, state, engine=None, seed=0) -> SearchResult:
        spec = get_algorithm(algo_name) # Lấy cấu hình thuật toán từ registry
        start = time.perf_counter()     # Bấm giờ bắt đầu đo thời gian chạy
        path = []                       # Khởi tạo danh sách đường đi
        visited = []                    # Khởi tạo danh sách các ô đã duyệt
        actions = []                    # Khởi tạo danh sách các nút bấm
        history_states = None           # Lịch sử các bước di chuyển (dành cho Minimax)
        error = None                    # Biến lưu trữ lỗi nếu có

        try:
            agent = spec.create_agent() # Khởi tạo đối tượng AI (Ví dụ: BFSAgent)
            
            # Khởi tạo các thông số phụ (nếu có)
            if hasattr(agent, "set_seed"):
                agent.set_seed(seed)
            if (
                hasattr(agent, "set_spike_patrol_path")
                and engine is not None
                and getattr(engine, "spike_patrol_path", None)
            ):
                # Giao trước đường đi của chó Spike cho AI để né
                agent.set_spike_patrol_path(engine.spike_patrol_path)

            # Phân nhánh cách chạy thuật toán theo từng loại (Group)
            if spec.group == "Adversarial Search":
                # Nhóm 3 (Minimax/Alpha-Beta): Cho chơi mô phỏng theo lượt thay vì giải 1 mạch
                path, history_states = AIEvaluator._simulate_adversarial(
                    agent, state, engine, max_steps=30
                )
            elif spec.search_method:
                # Nhóm định nghĩa sẵn hàm tìm kiếm (gọi thẳng hàm đó)
                path = getattr(agent, spec.search_method)(state) or []
            else:
                # Nhóm tiêu chuẩn: Gọi get_action để ép AI suy nghĩ
                agent.get_action(state)
                # Sau đó moi móc đường đi từ bên trong biến nội bộ của AI ra
                path = (
                    getattr(agent, "_current_path", None)
                    or getattr(agent, "current_path", None)
                    or []
                )
                # Đảm bảo điểm bắt đầu luôn là vị trí hiện tại của Jerry
                if path and path[0] != state.jerry_pos:
                    path = [state.jerry_pos, *path]
            
            # Moi móc danh sách action và số ô đã khám phá (visited) từ AI
            actions = (getattr(agent, "_current_actions", None) or getattr(agent, "current_actions", None) or [])
            visited = agent.get_visited_log() or []
        
        # Xử lý ngoại lệ để game không bị sập nếu code AI viết sai (Bắt lỗi an toàn)
        except AlgorithmUnavailableError as exc:
            error = str(exc)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"

        # Dừng bấm giờ và tính mili-giây
        elapsed_ms = (time.perf_counter() - start) * 1000
        # Xác định thuật toán có tới được miếng phô mai thành công hay không
        success = error is None and AIEvaluator._is_success(state, engine, path, spec)
        
        # Đóng gói tất cả thành tấm bằng khen/bảng điểm để xuất ra UI
        return SearchResult(
            algorithm=spec.name,
            group=spec.group,
            path=tuple(path),
            visited=tuple(visited),
            success=success,
            elapsed_ms=elapsed_ms,
            path_cost=AIEvaluator._path_cost(state, path),
            error=error,
            history_states=tuple(history_states) if history_states else None,
            actions=tuple(actions),
        )

    @staticmethod
    def evaluate_all(
        algos: Iterable[str], state, engine=None, seed=0
    ) -> List[SearchResult]:
        """Chạy tất cả các thuật toán trong danh sách và trả về mảng kết quả của từng cái."""
        # Dùng List Comprehension (vòng lặp thu gọn) để gọi hàm run() cho từng thuật toán
        return [AIEvaluator.run(name, state, engine, seed) for name in algos]

    @staticmethod
    def evaluate(algos: Iterable[str], state, engine=None, seed=0) -> SearchResult:
        """Chạy một loạt thuật toán và TÌM RA THUẬT TOÁN XUẤT SẮC NHẤT."""
        # Bước 1: Cho tất cả các thuật toán chạy thử (để lấy điểm)
        results = AIEvaluator.evaluate_all(algos, state, engine, seed)
        if not results:
            raise ValueError("Algorithm list cannot be empty")

        # Bước 2: Chỉ lọc ra những bảng điểm CÓ ĂN ĐƯỢC PHÔ MAI (thành công)
        successful = [result for result in results if result.success]
        
        # Bước 3: Nếu có người thành công, tìm ra người giỏi nhất
        if successful:
            # Hàm min() sẽ tìm ra kết quả nhỏ nhất dựa trên 3 tiêu chí xếp hạng:
            # Ưu tiên 1: Chi phí đi đường thấp nhất (path_cost)
            # Ưu tiên 2: Số bước đi ít nhất (len(path))
            # Ưu tiên 3: Tốc độ suy nghĩ nhanh nhất (elapsed_ms)
            return min(
                successful,
                key=lambda result: (result.path_cost, len(result.path), result.elapsed_ms),
            )
            
        # Nếu không có ai giải được bài toán (bị kẹt, đụng tường hết), thì đành trả về bảng điểm của thằng đầu tiên
        return results[0]
