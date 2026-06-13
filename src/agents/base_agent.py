from abc import ABC, abstractmethod
from core.game_state import GameState
from core.action import Action

class BaseAgent(ABC):
    """
    BaseAgent - Lớp trừu tượng (Abstract Base Class) làm khung xương cho tất cả thuật toán AI.
    
    Bất kỳ một AI Agent nào được tạo ra (từ Nhóm 1 đến Nhóm 6) đều phải:
    1. Kế thừa từ lớp BaseAgent này.
    2. Ghi đè (override) phương thức `get_action(state)`.
    """

    @abstractmethod
    def get_action(self, state: GameState) -> Action:
        """
        Nhận vào trạng thái trò chơi hiện tại và trả về một hành động tiếp theo.
        
        Tham số:
            state (GameState): Trạng thái bản đồ và các thực thể hiện tại.
            
        Trả về:
            Action: Một trong các hành động (UP, DOWN, LEFT, RIGHT, STAY).
        """
        pass

    def get_visited_log(self) -> list:
        """
        Trả về danh sách các ô (tọa độ) mà thuật toán đã quét qua trong quá trình tư duy.
        Hàm này chủ yếu phục vụ cho lớp Visualizer vẽ hoạt ảnh (Animation) lan truyền.
        
        Trả về:
            list: Danh sách các Tuple(int, int).
        """
        return []