from dataclasses import dataclass
from typing import Dict, Optional, Tuple, Type

from agents.base_agent import BaseAgent
from agents.algorithms.group_1_2_search.a_star_agent import AStarAgent
from agents.algorithms.group_4_complex_environments.and_or_search_graph_agent import AndOrSearchGraphAgent
from agents.algorithms.group_5_csp.backtracking_csp_agent import BacktrackingCSPAgent
from agents.algorithms.group_1_2_search.bfs_agent import BFSAgent
from agents.algorithms.group_1_2_search.dfs_agent import DFSAgent
from agents.algorithms.group_1_2_search.greedy_agent import GreedyAgent
from agents.algorithms.group_1_2_search.ids_agent import IDSAgent
from agents.algorithms.group_1_2_search.idastar_agent import IDAStarAgent
from agents.algorithms.group_3_local_search.local_beam_search_agent import LocalBeamSearchAgent
from agents.algorithms.group_4_complex_environments.no_observation_agent import NoObservationAgent
from agents.algorithms.group_4_complex_environments.partial_observable_agent import PartialObservableAgent
from agents.algorithms.group_3_local_search.simple_hill_climbing_agent import HillClimbingAgent
from agents.algorithms.group_3_local_search.simulated_annealing_agent import SimulatedAnnealingAgent
from agents.algorithms.group_1_2_search.ucs_agent import UCSAgent
from agents.algorithms.group_5_csp.forward_checking_csp_agent import ForwardCheckingCSPAgent
from agents.algorithms.group_5_csp.ac3_csp_agent import AC3CSPAgent
from agents.algorithms.group_6_adversarial_search.minimax_agent import MinimaxAgent
from agents.algorithms.group_6_adversarial_search.alpha_beta_agent import AlphaBetaAgent
from agents.algorithms.group_6_adversarial_search.expectimax_agent import ExpectimaxAgent


class UnknownAlgorithmError(KeyError):
    pass


class AlgorithmUnavailableError(RuntimeError):
    pass


@dataclass(frozen=True)
class AlgorithmSpec:
    name: str
    group: str
    level: int
    agent_class: Optional[Type[BaseAgent]]
    search_method: Optional[str] = None
    aliases: Tuple[str, ...] = ()

    @property
    def available(self) -> bool:
        return self.agent_class is not None

    def create_agent(self) -> BaseAgent:
        if self.agent_class is None:
            raise AlgorithmUnavailableError(
                f"Thuật toán '{self.name}' đã được đăng ký nhưng chưa được cài đặt"
            )
        return self.agent_class()


OFFICIAL_ALGORITHMS: Tuple[AlgorithmSpec, ...] = (
    AlgorithmSpec('BFS', 'Uninformed Search', 1, BFSAgent, '_bfs'),
    AlgorithmSpec('DFS', 'Uninformed Search', 1, DFSAgent, '_dfs'),
    AlgorithmSpec('UCS', 'Uninformed Search', 1, UCSAgent, '_ucs'),
    AlgorithmSpec('Greedy Best-First', 'Informed Search', 2, GreedyAgent,
                  '_greedy', ('Greedy',)),
    AlgorithmSpec('A*', 'Informed Search', 2, AStarAgent, '_astar', ('AStar',)),
    AlgorithmSpec('IDS', 'Uninformed Search', 1, IDSAgent, '_ids',
                  ('Iterative Deepening Search',)),
    AlgorithmSpec('IDA*', 'Informed Search', 2, IDAStarAgent, '_ida_star', ('IDAStar',)),
    AlgorithmSpec('Hill Climbing', 'Local Search', 3, HillClimbingAgent, '_shc'),
    AlgorithmSpec('Simulated Annealing', 'Local Search', 3,
                  SimulatedAnnealingAgent, '_sa'),
    AlgorithmSpec('Local Beam Search', 'Local Search', 3,
                  LocalBeamSearchAgent, '_local_beam_search'),
    AlgorithmSpec('Partial Observation', 'Complex Environments', 4,
                  PartialObservableAgent, '_search'),
    AlgorithmSpec('No Observation', 'Complex Environments', 4,
                  NoObservationAgent, '_search'),
    AlgorithmSpec('AND-OR Search', 'Complex Environments', 4,
                  AndOrSearchGraphAgent, '_search', ('AND-OR',)),
    AlgorithmSpec('Backtracking', 'CSP', 5, BacktrackingCSPAgent,
                  '_solve_csp', ('Backtracking CSP',)),
    AlgorithmSpec('Forward Checking', 'CSP', 5, ForwardCheckingCSPAgent, '_solve_csp'),
    AlgorithmSpec('AC-3', 'CSP', 5, AC3CSPAgent, '_solve_csp', aliases=('AC3',)),
    AlgorithmSpec('Minimax', 'Adversarial Search', 6, MinimaxAgent),
    AlgorithmSpec('Alpha-Beta', 'Adversarial Search', 6, AlphaBetaAgent,
                  aliases=('Alpha Beta',)),
    AlgorithmSpec('Expectimax', 'Adversarial Search', 6, ExpectimaxAgent),
)


_BY_NAME: Dict[str, AlgorithmSpec] = {}
for _spec in OFFICIAL_ALGORITHMS:
    for _name in (_spec.name, *_spec.aliases):
        _key = _name.strip().casefold()
        if _key in _BY_NAME:
            raise RuntimeError(f"Tên thuật toán bị trùng trong registry: {_name}")
        _BY_NAME[_key] = _spec


def get_algorithm(name: str) -> AlgorithmSpec:
    if not isinstance(name, str) or not name.strip():
        raise UnknownAlgorithmError("Tên thuật toán phải là chuỗi không rỗng")
    try:
        return _BY_NAME[name.strip().casefold()]
    except KeyError as exc:
        raise UnknownAlgorithmError(f"Thuật toán chưa được đăng ký: '{name}'") from exc


def algorithms_for_level(level: int) -> Tuple[AlgorithmSpec, ...]:
    return tuple(spec for spec in OFFICIAL_ALGORITHMS if spec.level == level)


def official_algorithm_names() -> Tuple[str, ...]:
    return tuple(spec.name for spec in OFFICIAL_ALGORITHMS)
