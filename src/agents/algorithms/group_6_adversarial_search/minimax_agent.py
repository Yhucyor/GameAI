from typing import Optional, Tuple

from agents.algorithms.group_6_adversarial_search.base import AdversarialAgentBase
from core.action import Action
from core.game_state import GameState


# Thuật toán Minimax: AI "Lo xa" cơ bản nhất. 
# Giả định đối thủ (Tom) luôn có những nước đi hoàn hảo nhất để chống lại mình (Jerry).
class MinimaxAgent(AdversarialAgentBase):
    # Hàm Đệ quy Minimax: Mô phỏng đan xen lượt của Jerry (MAX) và lượt của Tom (MIN)
    def _minimax(self, state: GameState, depth: int, is_max_turn: bool) -> Tuple[float, Optional[Action]]:
        self._mark_visited(state) # Vẽ chấm vàng lên UI
        
        # ĐIỀU KIỆN DỪNG: Đã nhìn trước đủ xa (hết depth), hoặc Jerry đã nhặt được phô mai
        if depth == 0 or state.jerry_pos == state.cheese_pos:
            return self._evaluate(state), None # Dừng tưởng tượng, lấy thước ra đo điểm của tình huống hiện tại!

        # Nếu trong quá trình tưởng tượng mà Jerry bị Tom vồ trúng -> Trả về điểm cực thấp ngay (-10000)
        collision_score = self._boss_collision_score(state)
        if collision_score is not None:
            return collision_score, None

        # LƯỢT CỦA JERRY (MAX): Nhiệm vụ là TÌM ĐIỂM SỐ CAO NHẤT
        if is_max_turn:
            best_score = float("-inf") # Điểm khởi đầu là âm vô cực (Càng cao càng tốt)
            best_action = Action.STAY
            
            # Thử tất cả các ngã rẽ mà Jerry có thể đi
            for action in self._get_jerry_actions(state):
                # Tưởng tượng dẫm chân vào 1 ngã rẽ, rồi NHƯỜNG LƯỢT (False) cho Mèo Tom suy nghĩ
                score, _ = self._minimax(self._apply_jerry_action(state, action), depth - 1, False)
                
                # Nếu ngã rẽ này mang lại điểm số cao hơn ngã rẽ trước đó, Jerry sẽ chọn nó!
                if score > best_score:
                    best_score = score
                    best_action = action
            return best_score, best_action

        # LƯỢT CỦA MÈO TOM (MIN): Nhiệm vụ là TÌM ĐIỂM SỐ THẤP NHẤT (Ép Jerry vào đường chết)
        boss_entry = self._get_boss_entry(state)
        if boss_entry is None:
            return self._evaluate(state), None # Nếu map không có Tom thì không cần tính lượt của Tom

        boss_idx, (_, boss_type, boss_pos, _) = boss_entry
        moves = self._get_valid_moves(boss_pos, state, boss_type)
        if not moves:
            return self._evaluate(state), None # Tom bị nhốt không đi được

        best_score = float("inf") # Điểm khởi đầu là dương vô cực (Càng thấp càng tốt)
        # Thử tất cả các ngã rẽ mà Mèo Tom có thể đi
        for move in moves:
            # Tưởng tượng Tom dẫm chân vào 1 ngã rẽ, rồi NHƯỜNG LƯỢT (True) lại cho Jerry bỏ chạy
            score, _ = self._minimax(self._apply_boss_move(state, boss_idx, move), depth - 1, True)
            
            # Tom khôn ngoan sẽ LUÔN LUÔN chọn ngã rẽ nào ép điểm số xuống thấp nhất (min)
            best_score = min(best_score, score)
        
        # Mèo Tom chỉ trả về cái Điểm tồi tệ nhất mà nó có thể gây ra cho Jerry, không cần trả về Hành động của nó (vì mình chỉ điều khiển Jerry)
        return best_score, None

    # HÀM KÍCH HOẠT CHÍNH
    def get_action(self, state: GameState) -> Action:
        self._reset_for_search(state)
        # Bắt đầu gọi đệ quy với Lượt đầu tiên là của Jerry (is_max_turn = True)
        _, action = self._minimax(state, self._max_depth, True)
        # Trả về hành động xịn nhất cho Game Engine chạy thật!
        return self._finish_action(state, action)
