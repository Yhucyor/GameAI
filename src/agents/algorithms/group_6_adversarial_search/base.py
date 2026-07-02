from __future__ import annotations

from typing import List, Tuple

from agents.base_agent import BaseAgent
from agents.search_utils import legal_cardinal_actions, manhattan
from core.action import Action
from core.boss_logic import BossLogic
from core.environment import apply_grid_action
from core.game_state import GameState


Position = Tuple[int, int]
BossEntry = Tuple[int, Tuple[str, str, Position, int]]


# Lớp cơ sở chung cho tất cả các thuật toán AI Đối kháng (Adversarial Search) như Minimax, Alpha-Beta, Expectimax.
class AdversarialAgentBase(BaseAgent):
    # Danh sách các kẻ thù "có não" (Boss) mà thuật toán này sẽ phải đấu trí.
    BOSS_TYPES = frozenset({"vacuum_boss", "enemy_adversarial", "tom"})

    def __init__(self, depth: int = 4):
        # Độ sâu tối đa mà AI có thể nhìn trước (Ví dụ: depth = 4 nghĩa là nhìn trước 4 lượt đi)
        self._max_depth = depth
        self._visited_log = [] # Lưu vết các ô đã mô phỏng để vẽ lên màn hình
        self._current_path = [] # Đường đi hiện tại (để vẽ tia chỉ đường lên UI)
        self._grid_size = 0
        self._walls = frozenset()

    # Lấy danh sách các nước đi hợp lệ của Boss (Mèo Tom)
    def _get_valid_moves(self, pos: Position, state: GameState, etype: str = None) -> List[Position]:
        return BossLogic.valid_moves(state, etype or "", pos)

    # Lấy danh sách các nước đi hợp lệ của Jerry (Bao gồm Cả việc Đứng im - STAY)
    def _get_jerry_actions(self, state: GameState) -> List[Action]:
        return legal_cardinal_actions(state, include_stay=True)

    # Mô phỏng hành động của Jerry: Trả về một "Thế giới giả lập" (GameState) sau khi Jerry đi 1 bước
    def _apply_jerry_action(self, state: GameState, action: Action) -> GameState:
        next_pos = apply_grid_action(state.jerry_pos, action, state.walls, state.grid_size)
        return state.apply_jerry_state(next_pos)

    # Mô phỏng hành động của Boss: Trả về "Thế giới giả lập" sau khi Boss đi 1 bước
    def _apply_boss_move(self, state: GameState, boss_idx: int, new_pos: Position) -> GameState:
        enemies = list(state.enemies) # Lấy danh sách kẻ địch hiện tại
        enemy_id, enemy_type, _, hp = enemies[boss_idx]
        # Cập nhật vị trí mới cho Boss trong thế giới giả lập
        enemies[boss_idx] = (enemy_id, enemy_type, new_pos, hp)
        return state.apply_enemies_state(tuple(enemies)) # Trả về thế giới mới

    # Trích xuất thông tin của Boss (Tìm xem trong map có con Boss nào thuộc danh sách BOSS_TYPES không)
    def _get_boss_entry(self, state: GameState) -> BossEntry | None:
        for index, enemy in enumerate(state.enemies):
            if enemy[1] in self.BOSS_TYPES:
                return index, enemy # Trả về vị trí (index) và thông tin của Boss
        return None

    def _get_boss_index(self, state: GameState) -> int:
        entry = self._get_boss_entry(state)
        return -1 if entry is None else entry[0]

    def _get_boss_pos(self, state: GameState) -> Position | None:
        entry = self._get_boss_entry(state)
        return None if entry is None else entry[1][2]

    # Hàm ĐÁNH GIÁ ĐIỂM SỐ (EVALUATION FUNCTION) - TRÁI TIM CỦA THUẬT TOÁN ĐỐI KHÁNG!
    # Hàm này gán 1 con số cho một tình trạng cụ thể trên bàn cờ. Điểm CÀNG CAO thì JERRY CÀNG CÓ LỢI.
    def _evaluate(self, state: GameState) -> float:
        jerry_pos = state.jerry_pos
        cheese_pos = state.cheese_pos
        boss_entry = self._get_boss_entry(state)

        # CHIẾN THẮNG TUYỆT ĐỐI: Lấy được phô mai -> +10000 điểm
        if jerry_pos == cheese_pos:
            return 10000

        dist_to_boss = 0
        if boss_entry is not None:
            _, (_, boss_type, boss_pos, _) = boss_entry
            # THẤT BẠI THẢM HẠI: Bị Boss bắt -> -10000 điểm
            if BossLogic.hits_jerry(state, boss_type, boss_pos):
                return -10000
            dist_to_boss = BossLogic.distance_to_jerry(state, boss_type, boss_pos)

        # Phạt điểm nặng nếu dẫm bẫy (ví dụ bãi nhớt làm chậm)
        trap_penalty = -200 if state.get_cost(jerry_pos) >= 3.0 else 0
        
        # CÔNG THỨC CHẤM ĐIỂM BÌNH THƯỜNG TRÊN ĐƯỜNG CHẠY:
        # - Ưu tiên số 1: Trừ điểm theo khoảng cách đến phô mai (Ép Jerry luôn có xu hướng chạy về đích)
        # - Ưu tiên số 2: Cộng điểm thuận theo khoảng cách tới Boss (Càng cách xa Tom càng nhận nhiều điểm an toàn)
        # - Trừ điểm bẫy (Nếu có)
        return -10 * manhattan(jerry_pos, cheese_pos) + 3 * dist_to_boss + trap_penalty

    # Ghi nhận các ô Jerry đã "tưởng tượng" dẫm qua để vẽ mấy cái chấm vàng lên UI
    def _mark_visited(self, state: GameState):
        if state.jerry_pos not in self._visited_log:
            self._visited_log.append(state.jerry_pos)

    # Kiểm tra xem tình huống hiện tại Jerry có đang bị Boss bắt chưa (để kích hoạt điểm -10000 sớm)
    def _boss_collision_score(self, state: GameState):
        boss_entry = self._get_boss_entry(state)
        if boss_entry is None:
            return None
        _, (_, boss_type, boss_pos, _) = boss_entry
        return self._evaluate(state) if BossLogic.hits_jerry(state, boss_type, boss_pos) else None

    # Xóa sạch trí nhớ (Reset dữ liệu) trước khi bắt đầu thuật toán tìm kiếm mới ở mỗi khung hình
    def _reset_for_search(self, state: GameState):
        self._visited_log = []
        self._grid_size = state.grid_size
        self._walls = state.walls

    # Tổng hợp và chốt lại hành động cuối cùng để trả về cho Game Engine chạy thật
    def _finish_action(self, state: GameState, action: Action | None) -> Action:
        action = action or Action.STAY
        self._current_path = [state.jerry_pos] # Vẽ một nét gạch từ chỗ hiện tại...
        if action != Action.STAY:
            # ...tới ô sắp đi tới
            self._current_path.append(self._apply_jerry_action(state, action).jerry_pos)
        return action
