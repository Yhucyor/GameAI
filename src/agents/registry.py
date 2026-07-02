from dataclasses import dataclass  # Import thư viện dataclass giúp nhanh chóng tạo các lớp chứa dữ liệu
from typing import Dict, Optional, Tuple, Type  # Import các kiểu dữ liệu hỗ trợ mô tả gợi ý (Type hints)

from agents.base_agent import BaseAgent  # Lớp cơ sở trừu tượng đại diện cho mọi tác nhân AI
# Import các lớp Agent cụ thể từ các nhóm thuật toán để chuẩn bị đăng ký
from agents.algorithms.group_2_informed_search.a_star_agent import AStarAgent  # A* (Tìm kiếm Heuristic tối ưu)
from agents.algorithms.group_4_complex_environments.and_or_search_graph_agent import AndOrSearchGraphAgent  # AND-OR (Gió ngẫu nhiên)
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent  # Backtracking (Quay lui CSP)
from agents.algorithms.group_1_uninformed_search.bfs_agent import BFSAgent  # BFS (Chiều rộng)
from agents.algorithms.group_1_uninformed_search.dfs_agent import DFSAgent  # DFS (Chiều sâu)
from agents.algorithms.group_2_informed_search.greedy_agent import GreedyAgent  # Greedy Best-First (Tham lam)
from agents.algorithms.group_2_informed_search.idastar_agent import IDAStarAgent  # IDA* (Duyệt sâu lặp Heuristic)
from agents.algorithms.group_3_local_search.local_beam_search_agent import LocalBeamSearchAgent  # Local Beam (Chùm tia cục bộ)
from agents.algorithms.group_4_complex_environments.no_observation_agent import NoObservationAgent  # No Obs (Không quan sát/mù)
from agents.algorithms.group_4_complex_environments.partial_observable_agent import PartialObservableAgent  # Partial Obs (Tầm nhìn hẹp)
from agents.algorithms.group_3_local_search.simple_hill_climbing_agent import HillClimbingAgent  # Hill Climbing (Leo đồi)
from agents.algorithms.group_3_local_search.simulated_annealing_agent import SimulatedAnnealingAgent  # Simulated Annealing (Luyện kim)
from agents.algorithms.group_1_uninformed_search.ucs_agent import UCSAgent  # UCS (Dijkstra chi phí thấp nhất)
from agents.algorithms.group_5_csp.forward_checking_csp_agent import ForwardCheckingCSPAgent  # Forward Checking (CSP nâng cao)
from agents.algorithms.group_5_csp.ac3_csp_agent import AC3CSPAgent  # AC-3 (Ràng buộc cung)
from agents.algorithms.group_6_adversarial_search.minimax_agent import MinimaxAgent  # Minimax (Đối kháng với Tom)
from agents.algorithms.group_6_adversarial_search.alpha_beta_agent import AlphaBetaAgent  # Alpha-Beta (Minimax cắt tỉa)
from agents.algorithms.group_6_adversarial_search.expectimax_agent import ExpectimaxAgent  # Expectimax (Đối kháng ngẫu nhiên)


class UnknownAlgorithmError(KeyError):
    """Ném ra khi người chơi yêu cầu một thuật toán chưa được đăng ký hoặc không có tên trong hệ thống."""
    pass


class AlgorithmUnavailableError(RuntimeError):
    """Ném ra khi thuật toán đã có tên đăng ký nhưng lớp đối tượng Agent chưa được cài đặt hoàn thiện (None)."""
    pass


@dataclass(frozen=True)
class AlgorithmSpec:
    """
    Mô tả chi tiết đặc tả cấu hình của một thuật toán tìm kiếm được đăng ký trong game.
    Lớp này bất biến (frozen=True) giúp bảo vệ thông tin đăng ký cố định.
    """
    name: str  # Tên hiển thị chính thức của thuật toán (ví dụ: 'A*')
    group: str  # Tên nhóm thuật toán (ví dụ: 'Informed Search', 'CSP')
    level: int  # Cấp độ màn chơi tương ứng mà thuật toán này được áp dụng (từ 1 đến 6)
    agent_class: Optional[Type[BaseAgent]]  # Lớp class của Agent tương ứng (phải kế thừa từ BaseAgent), có thể là None
    search_method: Optional[str] = None  # Tên hàm tìm kiếm nội bộ bổ trợ (nếu có)
    aliases: Tuple[str, ...] = ()  # Các tên gọi khác (bí danh) được chấp nhận của thuật toán

    @property
    def available(self) -> bool:
        """Kiểm tra xem lớp Agent tương ứng đã được lập trình và sẵn sàng khởi tạo hay chưa."""
        return self.agent_class is not None

    def create_agent(self) -> BaseAgent:
        """Phương thức nhà máy (Factory) dùng để tạo mới một đối tượng Agent của thuật toán này."""
        if self.agent_class is None:
            # Báo lỗi nếu lớp Agent trống (chưa được cài đặt)
            raise AlgorithmUnavailableError(
                f"Thuật toán '{self.name}' đã được đăng ký nhưng chưa được cài đặt"
            )
        return self.agent_class()  # Khởi tạo đối tượng Agent và trả về


# Khai báo tuple OFFICIAL_ALGORITHMS lưu trữ thông tin đăng ký của 18 thuật toán chính thức của game
OFFICIAL_ALGORITHMS: Tuple[AlgorithmSpec, ...] = (
    # Định nghĩa các thuật toán cho Level 1 (Tìm kiếm mù)
    AlgorithmSpec('BFS', 'Uninformed Search', 1, BFSAgent, '_bfs'),
    AlgorithmSpec('DFS', 'Uninformed Search', 1, DFSAgent, '_dfs'),
    AlgorithmSpec('UCS', 'Uninformed Search', 1, UCSAgent, '_ucs'),
    
    # Định nghĩa các thuật toán cho Level 2 (Tìm kiếm có thông tin Heuristic)
    AlgorithmSpec('Greedy Best-First', 'Informed Search', 2, GreedyAgent,
                  '_greedy', ('Greedy',)),
    AlgorithmSpec('A*', 'Informed Search', 2, AStarAgent, '_astar', ('AStar',)),
    AlgorithmSpec('IDA*', 'Informed Search', 2, IDAStarAgent, '_ida_star', ('IDAStar',)),
    
    # Định nghĩa các thuật toán cho Level 3 (Tìm kiếm cục bộ leo đồi)
    AlgorithmSpec('Hill Climbing', 'Local Search', 3, HillClimbingAgent, '_shc'),
    AlgorithmSpec('Simulated Annealing', 'Local Search', 3,
                  SimulatedAnnealingAgent, '_sa'),
    AlgorithmSpec('Local Beam Search', 'Local Search', 3,
                  LocalBeamSearchAgent, '_local_beam_search'),
                  
    # Định nghĩa các thuật toán cho Level 4 (Môi trường phức tạp sương mù/gió ngẫu nhiên)
    AlgorithmSpec('Partial Observation', 'Complex Environments', 4,
                  PartialObservableAgent, '_search'),
    AlgorithmSpec('No Observation', 'Complex Environments', 4,
                  NoObservationAgent, '_search'),
    AlgorithmSpec('AND-OR Search', 'Complex Environments', 4,
                  AndOrSearchGraphAgent, '_search', ('AND-OR',)),
                  
    # Định nghĩa các thuật toán cho Level 5 (Lập kế hoạch di chuyển CSP tránh Spike)
    AlgorithmSpec('Backtracking', 'CSP', 5, BacktrackingCSPAgent,
                  '_solve_csp', ('Backtracking CSP',)),
    AlgorithmSpec('Forward Checking', 'CSP', 5, ForwardCheckingCSPAgent, '_solve_csp'),
    AlgorithmSpec('AC-3', 'CSP', 5, AC3CSPAgent, '_solve_csp', aliases=('AC3',)),
    
    # Định nghĩa các thuật toán cho Level 6 (Đối kháng rượt đuổi với Tom)
    AlgorithmSpec('Minimax', 'Adversarial Search', 6, MinimaxAgent),
    AlgorithmSpec('Alpha-Beta', 'Adversarial Search', 6, AlphaBetaAgent,
                  aliases=('Alpha Beta',)),
    AlgorithmSpec('Expectimax', 'Adversarial Search', 6, ExpectimaxAgent),
)


# Khởi tạo một từ điển tra cứu nhanh nội bộ theo tên (và các bí danh) của thuật toán
_BY_NAME: Dict[str, AlgorithmSpec] = {}

# Duyệt qua từng cấu hình thuật toán đã được đăng ký chính thức
for _spec in OFFICIAL_ALGORITHMS:
    # Duyệt qua tên chính thức và tất cả các bí danh của thuật toán đó
    for _name in (_spec.name, *_spec.aliases):
        # Chuẩn hóa tên: xóa khoảng trắng thừa ở hai đầu và chuyển về dạng chữ thường không phân biệt chữ hoa/thường (casefold)
        _key = _name.strip().casefold()
        # Nếu khóa này đã tồn tại trong từ điển, ném ra lỗi Runtime đề phòng khai báo trùng lặp trong mã nguồn
        if _key in _BY_NAME:
            raise RuntimeError(f"Tên thuật toán bị trùng trong registry: {_name}")
        # Lưu trữ cặp khóa - giá trị vào từ điển tra cứu
        _BY_NAME[_key] = _spec


def get_algorithm(name: str) -> AlgorithmSpec:
    """Lấy ra thông tin đặc tả AlgorithmSpec của một thuật toán dựa theo tên hoặc bí danh bất kỳ (không phân biệt chữ hoa/thường)."""
    # Đảm bảo đầu vào tên thuật toán phải là chuỗi không rỗng
    if not isinstance(name, str) or not name.strip():
        raise UnknownAlgorithmError("Tên thuật toán phải là chuỗi không rỗng")
    try:
        # Chuẩn hóa chuỗi tìm kiếm và tra cứu nhanh trong từ điển _BY_NAME
        return _BY_NAME[name.strip().casefold()]
    except KeyError as exc:
        # Báo lỗi nếu tên thuật toán này hoàn toàn chưa được đăng ký trong hệ thống game
        raise UnknownAlgorithmError(f"Thuật toán chưa được đăng ký: '{name}'") from exc


def algorithms_for_level(level: int) -> Tuple[AlgorithmSpec, ...]:
    """Lấy ra danh sách tất cả các thuật toán AI được đăng ký hoạt động cho một Level màn chơi cụ thể."""
    return tuple(spec for spec in OFFICIAL_ALGORITHMS if spec.level == level)


def official_algorithm_names() -> Tuple[str, ...]:
    """Lấy danh sách các tên hiển thị chính thức của tất cả các thuật toán có trong game."""
    return tuple(spec.name for spec in OFFICIAL_ALGORITHMS)

