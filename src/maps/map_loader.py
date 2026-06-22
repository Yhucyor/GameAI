import json
from numbers import Real
from pathlib import Path


class MapValidationError(ValueError):
    """Raised when a map file does not match the project map schema."""


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)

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
        self.filepath = str(filepath)
        self.grid = []
        self.entities = []
        self.zones = []
        self.env_params = {}
        self.load_map(filepath)

    def load_map(self, filepath):
        path = Path(filepath)
        try:
            with path.open('r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as exc:
            raise MapValidationError(
                f"{path}: JSON không hợp lệ tại dòng {exc.lineno}, cột {exc.colno}"
            ) from exc

        self._validate_map(data, path)
            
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

    @staticmethod
    def _validate_map(data, path):
        def fail(field, message):
            raise MapValidationError(f"{path}: trường '{field}' {message}")

        if not isinstance(data, dict):
            fail("root", "phải là một JSON object")

        info = data.get('map_info')
        if not isinstance(info, dict):
            fail("map_info", "phải là một object")
        for key in ('id', 'name', 'width', 'height', 'ai_category'):
            if key not in info:
                fail(f"map_info.{key}", "bị thiếu")

        width = info['width']
        height = info['height']
        if not _is_int(width) or width <= 0:
            fail("map_info.width", "phải là số nguyên dương")
        if not _is_int(height) or height <= 0:
            fail("map_info.height", "phải là số nguyên dương")

        tilesets = data.get('tilesets')
        if not isinstance(tilesets, dict) or not tilesets:
            fail("tilesets", "phải là object không rỗng")
        for tile_id, tile in tilesets.items():
            if not isinstance(tile, dict):
                fail(f"tilesets.{tile_id}", "phải là object")
            for key in ('name', 'walkable', 'cost'):
                if key not in tile:
                    fail(f"tilesets.{tile_id}.{key}", "bị thiếu")
            if not isinstance(tile['walkable'], bool):
                fail(f"tilesets.{tile_id}.walkable", "phải là boolean")
            if not isinstance(tile['cost'], Real) or isinstance(tile['cost'], bool):
                fail(f"tilesets.{tile_id}.cost", "phải là số")

        layers = data.get('layers')
        if not isinstance(layers, list):
            fail("layers", "phải là một mảng")
        terrain_layers = [layer for layer in layers
                          if isinstance(layer, dict) and layer.get('name') == 'terrain']
        if len(terrain_layers) != 1:
            fail("layers.terrain", "phải xuất hiện đúng một lần")
        terrain = terrain_layers[0].get('data')
        if not isinstance(terrain, list):
            fail("layers.terrain.data", "phải là một mảng hai chiều")
        if len(terrain) != height:
            fail("layers.terrain.data",
                 f"có {len(terrain)} hàng nhưng map_info.height là {height}")
        for row_index, row in enumerate(terrain):
            if not isinstance(row, list) or len(row) != width:
                actual = len(row) if isinstance(row, list) else "không phải mảng"
                fail(f"layers.terrain.data[{row_index}]",
                     f"có độ rộng {actual}, yêu cầu {width}")
            for column_index, tile_id in enumerate(row):
                if str(tile_id) not in tilesets:
                    fail(f"layers.terrain.data[{row_index}][{column_index}]",
                         f"tham chiếu tile id '{tile_id}' chưa được định nghĩa")

        entities = data.get('entities')
        if not isinstance(entities, list):
            fail("entities", "phải là một mảng")
        entity_ids = set()
        entity_types = []
        for index, entity in enumerate(entities):
            prefix = f"entities[{index}]"
            if not isinstance(entity, dict):
                fail(prefix, "phải là object")
            entity_type = entity.get('type')
            position = entity.get('position')
            if not isinstance(entity_type, str) or not entity_type:
                fail(f"{prefix}.type", "phải là chuỗi không rỗng")
            if not isinstance(position, dict):
                fail(f"{prefix}.position", "phải là object")
            x = position.get('x')
            y = position.get('y')
            if not _is_int(x) or not _is_int(y):
                fail(f"{prefix}.position", "phải chứa tọa độ nguyên x và y")
            if not (0 <= x < width and 0 <= y < height):
                fail(f"{prefix}.position",
                     f"({x}, {y}) nằm ngoài bản đồ {width}x{height}")
            entity_id = entity.get('id')
            if entity_id:
                if entity_id in entity_ids:
                    fail(f"{prefix}.id", f"bị trùng giá trị '{entity_id}'")
                entity_ids.add(entity_id)
            entity_types.append(entity_type)

        for required_type in ('jerry', 'cheese'):
            count = entity_types.count(required_type)
            if count != 1:
                fail("entities", f"phải có đúng một entity '{required_type}', hiện có {count}")

        zones = data.get('zones', [])
        if not isinstance(zones, (list, dict)):
            fail("zones", "phải là mảng hoặc object")
        if isinstance(zones, list):
            for index, zone in enumerate(zones):
                if not isinstance(zone, dict):
                    fail(f"zones[{index}]", "phải là object")
                path_points = zone.get('path', [])
                if path_points and not isinstance(path_points, list):
                    fail(f"zones[{index}].path", "phải là một mảng")
                for point_index, point in enumerate(path_points):
                    if (not isinstance(point, list) or len(point) != 2
                            or not all(_is_int(value) for value in point)):
                        fail(f"zones[{index}].path[{point_index}]",
                             "phải có dạng [x, y] với tọa độ nguyên")
                    x, y = point
                    if not (0 <= x < width and 0 <= y < height):
                        fail(f"zones[{index}].path[{point_index}]",
                             f"({x}, {y}) nằm ngoài bản đồ {width}x{height}")
                area_points = zone.get('area', [])
                if area_points and not isinstance(area_points, list):
                    fail(f"zones[{index}].area", "phải là một mảng")
                for point_index, point in enumerate(area_points):
                    if (not isinstance(point, list) or len(point) != 2
                            or not all(_is_int(value) for value in point)):
                        fail(f"zones[{index}].area[{point_index}]",
                             "phải có dạng [row, column] với tọa độ nguyên")
                    row, column = point
                    if not (0 <= row < height and 0 <= column < width):
                        fail(f"zones[{index}].area[{point_index}]",
                             f"({row}, {column}) nằm ngoài bản đồ {width}x{height}")

        env_params = data.get('environment_params', {})
        if not isinstance(env_params, dict):
            fail("environment_params", "phải là object")
        scrolling_speed = env_params.get('scrolling_speed')
        if scrolling_speed is not None:
            if (not _is_int(scrolling_speed) or scrolling_speed <= 0):
                fail("environment_params.scrolling_speed",
                     "phải là số nguyên dương")
        wind_chance = env_params.get('wind_chance')
        if wind_chance is not None:
            if (not isinstance(wind_chance, Real) or isinstance(wind_chance, bool)
                    or not 0.0 <= wind_chance <= 1.0):
                fail("environment_params.wind_chance", "phải nằm trong [0, 1]")
        vision_radius = env_params.get('vision_radius')
        if vision_radius is not None:
            if not _is_int(vision_radius) or vision_radius < 0:
                fail("environment_params.vision_radius", "phải là số nguyên không âm")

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
