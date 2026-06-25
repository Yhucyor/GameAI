from agents.base_agent import BaseAgent
from core.action import Action
from core.game_state import GameState
from typing import List, Tuple, Optional
from dataclasses import replace


class ExpectimaxAgent(BaseAgent):
    """
    Thuật toán Expectimax cho Map 6 - Nhà Kho (Adversarial Search).
    
    Biến thể của Minimax trong đó đối thủ (Boss) hành động NGẪU NHIÊN
    thay vì tối ưu. Phù hợp khi đối thủ không hoàn toàn lý trí.
    
    Cây trò chơi:
    - Tầng MAX: Jerry chọn hành động tối đa hóa giá trị kỳ vọng.
    - Tầng CHANCE: Boss di chuyển ngẫu nhiên, tính TRUNG BÌNH các kết quả.
      + 70% xác suất đuổi theo Jerry (hướng gần Jerry nhất).
      + 30% xác suất di chuyển ngẫu nhiên.
    
    Khác biệt so với Minimax:
    - Minimax: Tầng MIN = min(children) → Giả sử đối thủ chơi tối ưu.
    - Expectimax: Tầng CHANCE = avg(children, weighted) → Đối thủ chơi ngẫu nhiên.
    - Expectimax thường cho kết quả "mạo hiểm" hơn Minimax vì không bi quan.
    """
    
    def __init__(self, depth: int = 4):
        self._max_depth = depth
        self._visited_log = []
        self._current_path = []
        self._grid_size = 0
        self._walls = frozenset()
    
    def _get_valid_moves(self, pos: Tuple[int, int], state: GameState, etype: str = None) -> List[Tuple[int, int]]:
        """Lấy danh sách vị trí hợp lệ từ pos."""
        r, c = pos
        moves = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (0, 0)]:
            nr, nc = r + dr, c + dc
            if etype in ['tom', 'spike']:
                is_valid = True
                for br, bc in [(0,0), (0,1), (1,0), (1,1)]:
                    nnr, nnc = nr + br, nc + bc
                    if not (0 <= nnr < state.grid_size and 0 <= nnc < state.grid_size):
                        is_valid = False
                        break
                    if (nnr, nnc) in state.walls:
                        is_valid = False
                        break
                if is_valid:
                    moves.append((nr, nc))
            else:
                if 0 <= nr < state.grid_size and 0 <= nc < state.grid_size and (nr, nc) not in state.walls:
                    moves.append((nr, nc))
        return moves
    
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
        """Hàm đánh giá trạng thái (giống Minimax)."""
        jerry_pos = state.jerry_pos
        cheese_pos = state.cheese_pos
        boss_pos = self._get_boss_pos(state)
        
        dist_to_cheese = abs(jerry_pos[0] - cheese_pos[0]) + abs(jerry_pos[1] - cheese_pos[1])
        
        dist_to_boss = 0
        if boss_pos:
            dist_to_boss = abs(jerry_pos[0] - boss_pos[0]) + abs(jerry_pos[1] - boss_pos[1])
        
        if jerry_pos == cheese_pos:
            return 10000
        
        boss_type = None
        for eid, etype, epos, ehp in state.enemies:
            if epos == boss_pos:
                boss_type = etype
                break
                
        if boss_pos:
            hit = False
            if boss_type in ['tom', 'spike']:
                if jerry_pos in [boss_pos, (boss_pos[0]+1, boss_pos[1]), (boss_pos[0], boss_pos[1]+1), (boss_pos[0]+1, boss_pos[1]+1)]:
                    hit = True
            else:
                if jerry_pos == boss_pos:
                    hit = True
                    
            if hit:
                return -10000
        
        trap_penalty = 0
        cost = state.get_cost(jerry_pos)
        if cost >= 3.0:
            trap_penalty = -200
        
        score = -10 * dist_to_cheese + 3 * dist_to_boss + trap_penalty
        return score
    
    def _get_boss_move_probabilities(self, boss_pos: Tuple[int, int], 
                                      jerry_pos: Tuple[int, int],
                                      state: GameState,
                                      etype: str = None) -> List[Tuple[Tuple[int, int], float]]:
        """
        Tính xác suất cho mỗi nước đi của Boss.
        - Boss có 70% cơ hội chọn nước đi giúp rút ngắn khoảng cách tới Jerry.
        - Boss có 30% cơ hội di chuyển ngẫu nhiên.
        
        Returns:
            List[(position, probability)]
        """
        all_moves = self._get_valid_moves(boss_pos, state, etype)
        if not all_moves:
            return [(boss_pos, 1.0)]
        
        jerry_dist = abs(boss_pos[0] - jerry_pos[0]) + abs(boss_pos[1] - jerry_pos[1])
        
        # Tìm nước đi đuổi theo Jerry (giảm khoảng cách)
        chase_moves = []
        for move in all_moves:
            move_dist = abs(move[0] - jerry_pos[0]) + abs(move[1] - jerry_pos[1])
            if move_dist < jerry_dist:
                chase_moves.append(move)
        
        if not chase_moves:
            chase_moves = all_moves  # Nếu không có nước đi nào rút ngắn thì tất cả ngẫu nhiên
        
        # Phân phối xác suất
        move_probs = {}
        chase_prob = 0.7 / len(chase_moves)  # Chia đều 70% cho các nước đuổi
        random_prob = 0.3 / len(all_moves)   # Chia đều 30% cho tất cả
        
        for move in all_moves:
            prob = random_prob
            if move in chase_moves:
                prob += chase_prob
            move_probs[move] = move_probs.get(move, 0) + prob
        
        # Chuẩn hóa xác suất
        total = sum(move_probs.values())
        return [(move, prob / total) for move, prob in move_probs.items()]
    
    def _expectimax(self, state: GameState, depth: int,
                    is_max_turn: bool) -> Tuple[float, Optional[Action]]:
        """
        Thuật toán Expectimax chính.
        
        Args:
            state: Trạng thái trò chơi hiện tại.
            depth: Độ sâu còn lại.
            is_max_turn: True = MAX (Jerry), False = CHANCE (Boss).
            
        Returns:
            (score, action)
        """
        # Log vị trí đã duyệt
        if state.jerry_pos not in self._visited_log:
            self._visited_log.append(state.jerry_pos)
        
        # Base case
        if depth == 0 or state.jerry_pos == state.cheese_pos:
            return self._evaluate(state), None
        
        boss_pos = self._get_boss_pos(state)
        boss_type = None
        for eid, etype, epos, ehp in state.enemies:
            if epos == boss_pos:
                boss_type = etype
                break
                
        if boss_pos:
            hit = False
            if boss_type in ['tom', 'spike']:
                if state.jerry_pos in [boss_pos, (boss_pos[0]+1, boss_pos[1]), (boss_pos[0], boss_pos[1]+1), (boss_pos[0]+1, boss_pos[1]+1)]:
                    hit = True
            else:
                if state.jerry_pos == boss_pos:
                    hit = True
                    
            if hit:
                return self._evaluate(state), None
        
        if is_max_turn:
            # MAX player (Jerry): Chọn action tối đa hóa giá trị kỳ vọng
            max_score = float('-inf')
            best_action = Action.STAY
            
            for action in self._get_jerry_actions(state):
                new_state = self._apply_jerry_action(state, action)
                score, _ = self._expectimax(new_state, depth - 1, False)
                
                if score > max_score:
                    max_score = score
                    best_action = action
            
            return max_score, best_action
        else:
            # CHANCE node (Boss): Tính giá trị KỲ VỌNG (trung bình có trọng số)
            boss_idx = self._get_boss_index(state)
            if boss_idx < 0 or not boss_pos:
                return self._evaluate(state), None
            
            expected_score = 0.0
            move_probs = self._get_boss_move_probabilities(
                boss_pos, state.jerry_pos, state, boss_type
            )
            
            for move, prob in move_probs:
                new_state = self._apply_boss_move(state, boss_idx, move)
                score, _ = self._expectimax(new_state, depth - 1, True)
                expected_score += prob * score
            
            return expected_score, None
    
    def get_action(self, state: GameState) -> Action:
        """Hàm chính được Engine gọi để lấy hành động tiếp theo."""
        self._visited_log = []
        self._grid_size = state.grid_size
        self._walls = state.walls
        
        score, action = self._expectimax(state, self._max_depth, True)
        
        # Lưu path cho visualization
        self._current_path = [state.jerry_pos]
        if action and action != Action.STAY:
            new_state = self._apply_jerry_action(state, action)
            self._current_path.append(new_state.jerry_pos)
        
        return action if action else Action.STAY
    
    def get_visited_log(self) -> List[Tuple[int, int]]:
        """Trả về các trạng thái đã duyệt."""
        return self._visited_log
