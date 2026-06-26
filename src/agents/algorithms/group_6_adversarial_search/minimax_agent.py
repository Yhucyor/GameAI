from agents.base_agent import BaseAgent
from core.action import Action
from core.boss_logic import BossLogic
from core.game_state import GameState
from typing import List, Tuple, Optional


class MinimaxAgent(BaseAgent):
    """
    Thuật toán Minimax cho Map 6 - Nhà Kho (Adversarial Search).
    
    Jerry (MAX player) đấu trí với Boss máy hút bụi (MIN player).
    - Jerry muốn TỐI ĐA hóa cơ hội lấy cheese (tiến gần cheese, xa boss).
    - Boss muốn TỐI THIỂU hóa cơ hội của Jerry (đuổi theo Jerry).
    
    Cây trò chơi:
    - Tầng MAX: Jerry chọn hành động (UP/DOWN/LEFT/RIGHT/STAY).
    - Tầng MIN: Boss chọn hành động phản ứng.
    - Depth limit: giới hạn độ sâu duyệt để đảm bảo hiệu năng.
    
    Hàm đánh giá (Evaluation Function):
    - Khoảng cách Jerry đến cheese (càng gần càng tốt)
    - Khoảng cách Jerry đến boss (càng xa càng tốt)  
    - Phạt nặng nếu Jerry ở ô bẫy (cost >= 3.0)
    - Thưởng lớn nếu Jerry đến cheese, phạt nặng nếu bị boss bắt
    """
    
    def __init__(self, depth: int = 4):
        self._max_depth = depth
        self._visited_log = []
        self._current_path = []
        self._grid_size = 0
        self._walls = frozenset()
    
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
        """Tìm index của boss trong danh sách enemies."""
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

    def _minimax(self, state: GameState, depth: int, is_max_turn: bool) -> Tuple[float, Optional[Action]]:
        """Thuat toan Minimax chinh."""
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
                score, _ = self._minimax(new_state, depth - 1, False)
                if score > max_score:
                    max_score = score
                    best_action = action

            return max_score, best_action

        min_score = float('inf')
        best_action = None
        boss_idx = self._get_boss_index(state)
        if boss_idx < 0 or not boss_pos:
            return self._evaluate(state), None

        for move in self._get_valid_moves(boss_pos, state, boss_type):
            new_state = self._apply_boss_move(state, boss_idx, move)
            score, _ = self._minimax(new_state, depth - 1, True)
            if score < min_score:
                min_score = score
                best_action = None

        return min_score, best_action

    def get_action(self, state: GameState) -> Action:
        """Hàm chính được Engine gọi để lấy hành động tiếp theo."""
        self._visited_log = []
        self._grid_size = state.grid_size
        self._walls = state.walls
        
        score, action = self._minimax(state, self._max_depth, True)
        
        # Lưu path cho visualization
        self._current_path = [state.jerry_pos]
        if action and action != Action.STAY:
            new_state = self._apply_jerry_action(state, action)
            self._current_path.append(new_state.jerry_pos)
        
        return action if action else Action.STAY
    
    def get_visited_log(self) -> List[Tuple[int, int]]:
        """Trả về các trạng thái đã duyệt."""
        return self._visited_log
