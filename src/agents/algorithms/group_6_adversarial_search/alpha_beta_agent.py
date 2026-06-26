from agents.base_agent import BaseAgent
from core.action import Action
from core.boss_logic import BossLogic
from core.game_state import GameState
from typing import List, Tuple, Optional


class AlphaBetaAgent(BaseAgent):
    """
    Thuật toán Minimax + Alpha-Beta Pruning cho Map 6 - Nhà Kho.
    
    Tối ưu hóa Minimax bằng cách cắt tỉa các nhánh không cần thiết:
    - Alpha (α): Giá trị tốt nhất MAX đã tìm được trên đường đi hiện tại.
    - Beta (β): Giá trị tốt nhất MIN đã tìm được trên đường đi hiện tại.
    - Khi α ≥ β → cắt nhánh (prune), không cần duyệt thêm.
    
    Kết quả GIỐNG HỆT Minimax thuần nhưng nhanh hơn đáng kể vì
    loại bỏ được nhiều nhánh cây trò chơi không ảnh hưởng đến quyết định.
    """
    
    def __init__(self, depth: int = 4):
        self._max_depth = depth
        self._visited_log = []
        self._current_path = []
        self._grid_size = 0
        self._walls = frozenset()
        self._nodes_pruned = 0  # Đếm số nhánh bị cắt
    
    def _get_valid_moves(self, pos: Tuple[int, int], state: GameState, etype: str = None) -> List[Tuple[int, int]]:
        """Lay danh sach vi tri hop le tu pos."""
        return BossLogic.valid_moves(state, etype or "", pos)

    def _get_jerry_actions(self, state: GameState) -> List[Action]:
        """Lấy danh sách hành động hợp lệ của Jerry."""
        actions = []
        r, c = state.jerry_pos
        for action, (dr, dc) in [(Action.UP, (-1, 0)), (Action.DOWN, (1, 0)),
                                  (Action.LEFT, (0, -1)), (Action.RIGHT, (0, 1))]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
                actions.append(action)
        actions.append(Action.STAY)
        return actions
    
    def _apply_jerry_action(self, state: GameState, action: Action) -> GameState:
        """Áp dụng hành động của Jerry lên state."""
        r, c = state.jerry_pos
        dr, dc = 0, 0
        if action == Action.UP: dr = -1
        elif action == Action.DOWN: dr = 1
        elif action == Action.LEFT: dc = -1
        elif action == Action.RIGHT: dc = 1
        
        nr, nc = r + dr, c + dc
        if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
            return state.apply_jerry_state((nr, nc))
        return state
    
    def _apply_boss_move(self, state: GameState, boss_idx: int, new_pos: Tuple[int, int]) -> GameState:
        """Di chuyển boss đến vị trí mới."""
        enemies_list = list(state.enemies)
        eid, etype, epos, ehp = enemies_list[boss_idx]
        enemies_list[boss_idx] = (eid, etype, new_pos, ehp)
        return state.apply_enemies_state(tuple(enemies_list))
    
    def _get_boss_index(self, state: GameState) -> int:
        """Tìm index của boss."""
        for i, (eid, etype, epos, ehp) in enumerate(state.enemies):
            if etype in ['vacuum_boss', 'enemy_adversarial', 'tom']:
                return i
        return -1
    
    def _get_boss_pos(self, state: GameState) -> Optional[Tuple[int, int]]:
        """Lấy vị trí boss."""
        for eid, etype, epos, ehp in state.enemies:
            if etype in ['vacuum_boss', 'enemy_adversarial', 'tom']:
                return epos
        return None
    
    def _evaluate(self, state: GameState) -> float:
        """Danh gia state theo dung footprint cua boss."""
        jerry_pos = state.jerry_pos
        cheese_pos = state.cheese_pos
        boss_pos = self._get_boss_pos(state)
        boss_type = None

        if boss_pos:
            for eid, etype, epos, ehp in state.enemies:
                if epos == boss_pos:
                    boss_type = etype
                    break

        dist_to_cheese = abs(jerry_pos[0] - cheese_pos[0]) + abs(jerry_pos[1] - cheese_pos[1])
        dist_to_boss = (
            BossLogic.distance_to_jerry(state, boss_type or "", boss_pos)
            if boss_pos else 0
        )

        if jerry_pos == cheese_pos:
            return 10000

        if boss_pos and BossLogic.hits_jerry(state, boss_type or "", boss_pos):
            return -10000

        trap_penalty = -200 if state.get_cost(jerry_pos) >= 3.0 else 0
        return -10 * dist_to_cheese + 3 * dist_to_boss + trap_penalty

    def _alpha_beta(self, state: GameState, depth: int,
                    alpha: float, beta: float,
                    is_max_turn: bool) -> Tuple[float, Optional[Action]]:
        """Thuat toan Minimax voi Alpha-Beta Pruning."""
        if state.jerry_pos not in self._visited_log:
            self._visited_log.append(state.jerry_pos)

        if depth == 0 or state.jerry_pos == state.cheese_pos:
            return self._evaluate(state), None

        boss_pos = self._get_boss_pos(state)
        boss_type = None
        if boss_pos:
            for eid, etype, epos, ehp in state.enemies:
                if epos == boss_pos:
                    boss_type = etype
                    break
            if BossLogic.hits_jerry(state, boss_type or "", boss_pos):
                return self._evaluate(state), None

        if is_max_turn:
            max_score = float('-inf')
            best_action = Action.STAY

            for action in self._get_jerry_actions(state):
                new_state = self._apply_jerry_action(state, action)
                score, _ = self._alpha_beta(new_state, depth - 1, alpha, beta, False)
                if score > max_score:
                    max_score = score
                    best_action = action
                alpha = max(alpha, score)
                if alpha >= beta:
                    self._nodes_pruned += 1
                    break

            return max_score, best_action

        min_score = float('inf')
        best_action = None
        boss_idx = self._get_boss_index(state)
        if boss_idx < 0 or not boss_pos:
            return self._evaluate(state), None

        for move in self._get_valid_moves(boss_pos, state, boss_type):
            new_state = self._apply_boss_move(state, boss_idx, move)
            score, _ = self._alpha_beta(new_state, depth - 1, alpha, beta, True)
            if score < min_score:
                min_score = score
                best_action = None
            beta = min(beta, score)
            if alpha >= beta:
                self._nodes_pruned += 1
                break

        return min_score, best_action

    def get_action(self, state: GameState) -> Action:
        """Hàm chính được Engine gọi để lấy hành động tiếp theo."""
        self._visited_log = []
        self._nodes_pruned = 0
        self._grid_size = state.grid_size
        self._walls = state.walls
        
        score, action = self._alpha_beta(
            state, self._max_depth,
            float('-inf'), float('inf'),
            True
        )
        
        # Lưu path cho visualization
        self._current_path = [state.jerry_pos]
        if action and action != Action.STAY:
            new_state = self._apply_jerry_action(state, action)
            self._current_path.append(new_state.jerry_pos)
        
        return action if action else Action.STAY
    
    def get_visited_log(self) -> List[Tuple[int, int]]:
        """Trả về các trạng thái đã duyệt."""
        return self._visited_log
