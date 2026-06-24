import unittest
import sys
import os

# Bổ sung src/ vào sys.path để test chạy được
sys.path.append(os.path.join(os.path.dirname(__file__), '../../src'))

from core.game_state import GameState
from core.action import Action
from agents.algorithms.group_4_complex_environments.partial_observable_agent import PartialObservableAgent

class TestPartialObservableAgent(unittest.TestCase):
    def setUp(self):
        """
        Khởi tạo một bản đồ 5x5 giả lập.
        J . W . C
        . . W . .
        . . W . .
        . . . . .
        . . . . .
        (J: Jerry ở 0,0 | W: Wall cột 2 | C: Cheese ở 0,4)
        """
        self.walls = frozenset({(0, 2), (1, 2), (2, 2)})
        self.state = GameState(
            jerry_pos=(0, 0),
            jerry_hp=3,
            jerry_max_hp=3,
            jerry_stunned_turns=0,
            enemies=tuple(),
            walls=self.walls,
            cheese_pos=(0, 4),
            grid_size=5,
        )
        # Khởi tạo Agent với tầm nhìn 1 ô (Manhattan distance <= 1)
        self.agent = PartialObservableAgent(vision_radius=1)

    def test_belief_state_initialization(self):
        """Ban đầu (turn 0), agent chưa có tí thông tin nào về bức tường."""
        self.assertEqual(len(self.agent.known_walls), 0)
        self.assertEqual(len(self.agent.current_path), 0)

    def test_sensor_vision(self):
        """Kiểm tra cảm biến: khi lại gần tường (0,1), có thấy được tường (0,2) không?"""
        state_step_1 = self.state.apply_jerry_state((0, 1))
        self.agent._update_belief_state(state_step_1)
        
        # Ở (0,1), bán kính 1 sẽ bao phủ (0,2), (1,1), (-1,1), (0,0)
        # Vậy nó phải đưa (0,2) vào known_walls
        self.assertIn((0, 2), self.agent.known_walls)
        # Nhưng tường ở (1,2) thì khoảng cách manhattan = |1-0| + |2-1| = 2 > vision_radius=1
        self.assertNotIn((1, 2), self.agent.known_walls)

    def test_replanning_logic(self):
        """
        Kiểm tra luồng xử lý Replanning:
        Lượt 1: Không thấy tường, nghĩ thẳng đường là đi -> đi RIGHT đến (0,1).
        Lượt 2: Điểm (0,1) nhìn thấy tường (0,2). Lập tức huỷ kế hoạch đâm tường, tính lại đường (đi DOWN).
        """
        # --- LƯỢT 1 ---
        action1 = self.agent.get_action(self.state)
        # Tại (0,0), đường ngây thơ nhất (không biết có tường) là đi ngang (0,1) -> (0,2) -> (0,3) -> (0,4)
        self.assertEqual(action1, Action.RIGHT)
        
        # Jerry nhận kết quả và đi tới (0,1)
        state_step_1 = self.state.apply_jerry_state((0, 1))
        
        # --- LƯỢT 2 ---
        action2 = self.agent.get_action(state_step_1)
        
        # Vừa lấy hành động xong, nó sẽ phát hiện ra tường (0,2) trong belief_state
        self.assertIn((0, 2), self.agent.known_walls)
        
        # Do (0,2) là tường, nó không thể trả về RIGHT tiếp.
        # Bắt buộc nó phải né tường bằng cách đi xuống (DOWN) đến (1,1)
        self.assertEqual(action2, Action.DOWN)

if __name__ == '__main__':
    unittest.main()
