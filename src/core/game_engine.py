import os
from maps.map_loader import GameMap
from core.game_state import GameState

class GameEngine:
    """
    Game Engine manages the state of the game, including level loading, 
    tracking the GameState, and handling level transitions when Jerry reaches the door.
    """
    def __init__(self, map_file: str):
        self.map_dir = os.path.dirname(os.path.abspath(map_file))
        self.load_level(map_file)

    def load_level(self, map_file: str):
        """Loads a level from a JSON map file and initializes the GameState."""
        self.current_map_file = map_file
        self.game_map = GameMap(map_file)
        
        # Trích xuất các thực thể từ map
        jerry_entities = self.game_map.get_entity_by_type('jerry')
        tom_entities = self.game_map.get_entity_by_type('tom')
        cheese_entities = self.game_map.get_entity_by_type('cheese')
        door_entities = self.game_map.get_entity_by_type('door')
        
        # Tọa độ trong GameState dùng (row, col) tức là (y, x)
        jerry_pos = (jerry_entities[0].y, jerry_entities[0].x) if jerry_entities else (0, 0)
        tom_pos = (tom_entities[0].y, tom_entities[0].x) if tom_entities else None
        cheese_pos = (cheese_entities[0].y, cheese_entities[0].x) if cheese_entities else (0, 0)
        
        self.door_pos = (door_entities[0].y, door_entities[0].x) if door_entities else None
        self.door_target = door_entities[0].properties.get("target_map") if door_entities else None
        
        walls = set()
        costs = {}
        for y, row in enumerate(self.game_map.grid):
            for x, tile in enumerate(row):
                if not tile.walkable:
                    walls.add((y, x))
                costs[(y, x)] = tile.cost
                
        # Khởi tạo GameState
        self.state = GameState(
            tom_pos=tom_pos,
            jerry_pos=jerry_pos,
            walls=frozenset(walls),
            cheese_pos=cheese_pos,
            grid_size=max(self.game_map.width, self.game_map.height),
            costs=costs
        )
        self.game_over = False

    def check_level_transition(self) -> bool:
        """
        Kiểm tra xem Jerry có bước vào cửa (Gate) chưa.
        Nếu có và cửa có map tiếp theo, engine sẽ load map đó.
        Trả về True nếu có chuyển màn chơi.
        """
        if self.door_pos and self.state.jerry_pos == self.door_pos:
            if self.door_target:
                next_map_path = os.path.join(self.map_dir, self.door_target)
                if os.path.exists(next_map_path):
                    print(f"Chuyển sang màn chơi: {self.door_target}")
                    self.load_level(next_map_path)
                    return True
                else:
                    print(f"Không tìm thấy file màn chơi tiếp theo: {next_map_path}")
        return False
