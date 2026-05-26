from abc import ABC, abstractmethod
from core.game_state import GameState
from core.action import Action

class BaseAgent(ABC):
    """Mọi thuật toán đều kế thừa class này"""

    @abstractmethod
    def get_action(self, state: GameState) -> Action:
        """Nhận state → trả về 1 hành động"""
        pass

    def get_visited_log(self) -> list:
        """Trả về danh sách ô đã thăm (cho visualizer)"""
        return []  # override trong các thuật toán tìm kiếm