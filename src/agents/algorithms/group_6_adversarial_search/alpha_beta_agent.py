from typing import Optional, Tuple

from agents.algorithms.group_6_adversarial_search.base import AdversarialAgentBase
from core.action import Action
from core.game_state import GameState


class AlphaBetaAgent(AdversarialAgentBase):
    def __init__(self, depth: int = 4):
        super().__init__(depth) # Khởi tạo depth
        self._nodes_pruned = 0 # Khởi tạo số nút bị cắt tỉa

    def _alpha_beta(
        self,
        state: GameState, # Trạng thái hiện tại
        depth: int, # Độ sâu hiện tại
        alpha: float, # Giá trị alpha (Lower bound)
        beta: float, # Giá trị beta (Upper bound)
        is_max_turn: bool, # Lượt của Jerry (True) hay lượt của Boss (False)
    ) -> Tuple[float, Optional[Action]]: # Trả về điểm và hành động
        self._mark_visited(state) # Đánh dấu trạng thái đã thăm
        if depth == 0 or state.jerry_pos == state.cheese_pos: # ĐIỀU KIỆN DỪNG
            return self._evaluate(state), None # Trả về điểm và hành động

        collision_score = self._boss_collision_score(state) # Lấy điểm va chạm
        if collision_score is not None: # Nếu bị vồ trúng
            return collision_score, None # Trả về điểm và hành động

        if is_max_turn: # Nếu là lượt của Jerry
            best_score = float("-inf") # Khởi tạo điểm tốt nhất là âm vô cùng
            best_action = Action.STAY # Khởi tạo hành động tốt nhất là đứng yên
            for action in self._get_jerry_actions(state):
                score, _ = self._alpha_beta(
                    self._apply_jerry_action(state, action), depth - 1, alpha, beta, False
                )
                if score > best_score: # Nếu điểm cao hơn điểm tốt nhất hiện tại
                    best_score = score # Cập nhật điểm tốt nhất
                    best_action = action # Cập nhật hành động tốt nhất
                alpha = max(alpha, best_score) # Cập nhật alpha
                if alpha >= beta: # Nếu alpha lớn hơn beta
                    self._nodes_pruned += 1 # Tăng số nút bị cắt tỉa
                    break # Dừng tìm kiếm
            return best_score, best_action # Trả về điểm tốt nhất và hành động tốt nhất

        boss_entry = self._get_boss_entry(state) # Lấy thông tin Boss
        if boss_entry is None: # Nếu không tìm thấy Boss
            return self._evaluate(state), None # Trả về điểm và hành động

        boss_idx, (_, boss_type, boss_pos, _) = boss_entry
        moves = self._get_valid_moves(boss_pos, state, boss_type) # Lấy các bước di chuyển hợp lệ của Boss
        if not moves:
            return self._evaluate(state), None # Trả về điểm và hành động

        best_score = float("inf") # Khởi tạo điểm tốt nhất là dương vô cùng
        for move in moves:
            score, _ = self._alpha_beta(
                self._apply_boss_move(state, boss_idx, move), depth - 1, alpha, beta, True
            )
            best_score = min(best_score, score) # Cập nhật điểm tốt nhất
            beta = min(beta, best_score) # Cập nhật beta
            if alpha >= beta: # Nếu alpha lớn hơn beta
                self._nodes_pruned += 1 # Tăng số nút bị cắt tỉa
                break # Dừng tìm kiếm
        return best_score, None # Trả về điểm tốt nhất và hành động tốt nhất

    def get_action(self, state: GameState) -> Action:
        self._reset_for_search(state) # Reset trạng thái tìm kiếm
        self._nodes_pruned = 0 # Reset số nút bị cắt tỉa
        _, action = self._alpha_beta(state, self._max_depth, float("-inf"), float("inf"), True) # Bắt đầu tìm kiếm
        return self._finish_action(state, action) # Trả về hành động tốt nhất
