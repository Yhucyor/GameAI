import json

class Tile:
    def __init__(self, x, y, name, walkable, cost):
        self.x = x
        self.y = y
        self.name = name
        self.walkable = walkable
        self.cost = cost

    def __repr__(self):
        return f"Tile({self.x}, {self.y}, {self.name})"

class Entity:
    def __init__(self, data):
        self.id = data.get('id', '')
        self.type = data['type']
        self.x = data['position']['x']
        self.y = data['position']['y']
        self.properties = data.get('properties', {})

    def __repr__(self):
        return f"Entity({self.type} at {self.x}, {self.y})"

class GameMap:
    def __init__(self, filepath):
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

    def get_neighbors(self, x, y):
        """
        Lấy danh sách các ô kề cạnh (Trên, Dưới, Trái, Phải) có thể đi được.
        Hỗ trợ cho các thuật toán tìm kiếm (BFS, DFS, UCS, A*, ...).
        """
        neighbors = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                tile = self.grid[ny][nx]
                if tile.walkable:
                    neighbors.append(tile)
        return neighbors

    def get_entity_by_type(self, entity_type):
        """Lấy danh sách thực thể theo loại (vd: 'jerry', 'cheese', 'door')"""
        return [e for e in self.entities if e.type == entity_type]

    def is_walkable(self, x, y):
        """Kiểm tra xem tọa độ (x, y) có thể đi vào được không"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x].walkable
        return False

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
