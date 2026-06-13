import json

class Tile:
    """
    Đại diện cho một ô đơn lẻ (Tile/Cell) trên bản đồ lưới (Grid).
    """
    def __init__(self, x: int, y: int, name: str, walkable: bool, cost: float):
        self.x = x
        self.y = y
        self.name = name
        self.walkable = walkable # Cho phép nhân vật đi qua hay không
        self.cost = cost         # Chi phí khi đi vào ô này (dành cho thuật toán có trọng số)

    def __repr__(self):
        return f"Tile({self.x}, {self.y}, {self.name})"

class Entity:
    """
    Đại diện cho một thực thể (Nhân vật, Đồ vật) xuất hiện trên bản đồ.
    Ví dụ: Chuột Jerry, Mèo Tom, Miếng Phô Mai, Cánh Cửa.
    """
    def __init__(self, data: dict):
        self.id = data.get('id', '')
        self.type = data['type'] # Loại thực thể (jerry, tom, cheese)
        self.x = data['position']['x']
        self.y = data['position']['y']
        self.properties = data.get('properties', {}) # Các thuộc tính bổ sung (vd: hp, target_map)

    def __repr__(self):
        return f"Entity({self.type} at {self.x}, {self.y})"

class GameMap:
    """
    GameMap - Hệ thống nạp (Load) bản đồ từ tệp tin JSON cấu trúc sẵn.
    
    Chịu trách nhiệm phân tích (Parse) dữ liệu thô thành các mảng ma trận Tile 
    và danh sách các Entity để GameEngine có thể khởi tạo GameState.
    """
    def __init__(self, filepath: str):
        self.grid = []
        self.entities = []
        self.zones = []
        self.env_params = {}
        self.load_map(filepath)

    def load_map(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        self.info = data['map_info']
        self.width = self.info['width']
        self.height = self.info['height']
        
        # Load Tilesets
        tilesets = data.get('tilesets', {})
        
        # Load Terrain Grid
        terrain_layer = next((l for l in data['layers'] if l['name'] == 'terrain'), None)
        if terrain_layer:
            for y, row in enumerate(terrain_layer['data']):
                grid_row = []
                for x, tile_id in enumerate(row):
                    t_info = tilesets[str(tile_id)]
                    grid_row.append(Tile(x, y, t_info['name'], t_info['walkable'], t_info['cost']))
                self.grid.append(grid_row)
                
        # Load Entities
        self.entities = [Entity(e) for e in data.get('entities', [])]
        
        # Load Zones & Params
        self.zones = data.get('zones', [])
        self.env_params = data.get('environment_params', {})

    def get_entity_by_type(self, entity_type):
        """Lấy danh sách thực thể theo loại (vd: 'jerry', 'cheese', 'door')"""
        return [e for e in self.entities if e.type == entity_type]


# ----- Đoạn mã test thử (Có thể xóa khi tích hợp) -----
if __name__ == "__main__":
    import os
    
    # Giả sử chạy từ thư mục root của dự án
    map_path = os.path.join(os.path.dirname(__file__), "../../maps", "level_1.json")
    if os.path.exists(map_path):
        game_map = GameMap(map_path)
        print(f"Loaded Map: {game_map.info['name']} ({game_map.width}x{game_map.height})")
        
        jerry = game_map.get_entity_by_type('jerry')[0]
        cheese = game_map.get_entity_by_type('cheese')[0]
        
        print(f"Jerry bắt đầu tại: ({jerry.x}, {jerry.y})")
        print(f"Mục tiêu Phô mai tại: ({cheese.x}, {cheese.y})")
        
        neighbors = game_map.get_neighbors(jerry.x, jerry.y)
        print(f"Các ô Jerry có thể đi từ điểm xuất phát: {neighbors}")
    else:
        print(f"Chưa tìm thấy file map tại: {map_path}")
