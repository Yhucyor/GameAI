import json  # Thư viện chuẩn dùng để phân tích cú pháp (parse) và làm việc với dữ liệu JSON
from numbers import Real  # Import lớp cơ sở Real dùng để kiểm tra kiểu dữ liệu (số thực/số nguyên)
from pathlib import Path  # Import lớp Path giúp quản lý đường dẫn tệp tin một cách hướng đối tượng và độc lập hệ điều hành
from paths import MAP_LEVELS_DIR  # Import hằng số đường dẫn trỏ tới thư mục chứa các bản đồ game


class MapValidationError(ValueError):
    """
    Lớp ngoại lệ tự định nghĩa (Kế thừa từ ValueError).
    Sử dụng để ném ra thông báo lỗi khi cấu trúc file JSON bản đồ không khớp với định dạng chuẩn đã quy định.
    """
    pass


def _is_int(value):
    """
    Hàm kiểm tra nội bộ xem một giá trị có thực sự là số nguyên (int) hay không.
    isinstance(True, int) sẽ trả về True trong Python vì kiểu bool kế thừa từ int,
    do đó cần kiểm tra thêm điều kiện `not isinstance(value, bool)` để loại bỏ kiểu boolean.
    """
    return isinstance(value, int) and not isinstance(value, bool)  # Trả về True nếu đúng là số nguyên, ngược lại là False


class Tile:
    """
    Đại diện cho một ô vuông đơn lẻ (Tile/Cell) trên bản đồ lưới (Grid).
    Lớp này lưu trữ các thông tin tĩnh của từng ô đất tại tọa độ xác định.
    """
    def __init__(self, x: int, y: int, name: str, walkable: bool, cost: float):
        self.x = x  # Tọa độ cột (trục X) của ô này trên lưới bản đồ
        self.y = y  # Tọa độ hàng (trục Y) của ô này trên lưới bản đồ
        self.name = name  # Tên định danh của loại ô đất (ví dụ: 'floor', 'wall', 'mud', 'sand'...)
        self.walkable = walkable  # Thuộc tính True/False xác định nhân vật có thể đi qua ô này được không
        self.cost = cost  # Trọng số chi phí di chuyển (dùng cho thuật toán tìm đường như A* hoặc Dijkstra)

    def __repr__(self):
        """Trả về chuỗi đại diện rút gọn của đối tượng Tile giúp dễ in ra màn hình khi cần debug."""
        return f"Tile({self.x}, {self.y}, {self.name})"  # Trả về chuỗi định dạng mô tả ô đất


class Entity:
    """
    Đại diện cho một thực thể động hoặc tĩnh xuất hiện trên bản đồ ngoài nền gạch.
    Ví dụ: Nhân vật (Jerry, Tom), chướng ngại vật nguy hiểm (bẫy, Chó Spike), hoặc vật phẩm (Phô mai).
    """
    def __init__(self, data: dict):
        self.id = data.get('id', '')  # Lấy ID định danh của thực thể từ JSON (nếu không có thì mặc định là chuỗi rỗng)
        self.type = data['type']  # Loại thực thể (ví dụ: 'jerry', 'tom', 'cheese', 'spike'...)
        self.x = data['position']['x']  # Tọa độ X (cột) ban đầu nơi thực thể xuất hiện trên lưới bản đồ
        self.y = data['position']['y']  # Tọa độ Y (hàng) ban đầu nơi thực thể xuất hiện trên lưới bản đồ
        self.properties = data.get('properties', {})  # Các thuộc tính phụ thêm vào cho từng thực thể (như hp, hướng ban đầu, chỉ số)

    def __repr__(self):
        """Trả về chuỗi đại diện rút gọn mô tả thông tin thực thể phục vụ việc in ấn và kiểm tra lỗi."""
        return f"Entity({self.type} at {self.x}, {self.y})"  # Trả về chuỗi định dạng mô tả thực thể


class GameMap:
    """
    Lớp chính chịu trách nhiệm tải (load), kiểm tra tính hợp lệ (validate), và phân tích cấu trúc dữ liệu bản đồ.
    Nó biến dữ liệu thô từ file JSON thành cấu trúc ma trận ô lưới (grid) và danh sách thực thể (entities).
    """
    def __init__(self, filepath: str):
        self.filepath = str(filepath)  # Lưu đường dẫn của file bản đồ dưới dạng chuỗi ký tự
        self.grid = []  # Ma trận lưới hai chiều chứa các đối tượng Tile của bản đồ
        self.entities = []  # Danh sách chứa tất cả các thực thể (Entity) được định nghĩa trên bản đồ
        self.zones = []  # Các vùng đặc biệt được phân chia trên bản đồ (như vùng hồi máu, vùng tuần tra)
        self.env_params = {}  # Các tham số môi trường đi kèm (ví dụ: tỷ lệ có gió thổi, tầm nhìn tối đa)
        self.load_map(filepath)  # Tiến hành chạy hàm đọc dữ liệu bản đồ ngay khi khởi tạo đối tượng

    def load_map(self, filepath):
        """Đọc file JSON bản đồ, kiểm tra định dạng và phân tích thành các thành phần dữ liệu trong game."""
        path = Path(filepath)  # Chuyển đổi đường dẫn chuỗi thành đối tượng Path để tiện thao tác đọc/ghi
        try:
            # Mở file với chế độ đọc ('r') và thiết lập mã hóa tiếng Việt UTF-8 để tránh lỗi hiển thị
            with path.open('r', encoding='utf-8') as f:
                data = json.load(f)  # Chuyển đổi văn bản JSON thô thành một cấu trúc Python dict tương ứng
        except json.JSONDecodeError as exc:
            # Nếu file JSON bị lỗi cú pháp (thiếu ngoặc, phẩy...), ném ra lỗi MapValidationError kèm vị trí cụ thể
            raise MapValidationError(
                f"{path}: JSON không hợp lệ tại dòng {exc.lineno}, cột {exc.colno}"
            ) from exc

        # Gọi hàm kiểm thử tĩnh (static method) để kiểm tra cấu trúc dữ liệu của dict có đúng định dạng yêu cầu không
        self._validate_map(data, path)
            
        self.info = data['map_info']  # Lưu thông tin mô tả chung của bản đồ (tên bản đồ, ID, cấu hình AI...)
        self.width = self.info['width']  # Ghi nhận chiều rộng bản đồ (số lượng cột)
        self.height = self.info['height']  # Ghi nhận chiều cao bản đồ (số lượng hàng)
        
        # Lấy từ điển định nghĩa các ô đất mẫu (tilesets) trong tệp tin bản đồ
        tilesets = data.get('tilesets', {})
        
        # Phân tích lớp địa hình nền (terrain layer) từ danh sách các layer của bản đồ
        # Hàm `next` tìm layer đầu tiên có tên thuộc tính 'name' bằng 'terrain'
        terrain_layer = next((l for l in data['layers'] if l['name'] == 'terrain'), None)
        if terrain_layer:
            # Duyệt qua từng hàng dữ liệu của lớp địa hình (terrain data là mảng 2 chiều chứa ID)
            for y, row in enumerate(terrain_layer['data']):
                grid_row = []  # Tạo một danh sách rỗng để lưu trữ các Tile của hàng hiện tại
                # Duyệt qua từng cột trong hàng đó để lấy ra ID của ô gạch
                for x, tile_id in enumerate(row):
                    t_info = tilesets[str(tile_id)]  # Tìm cấu hình chi tiết (tên, walkable, cost) của ID này trong tilesets
                    # Khởi tạo một đối tượng Tile mới và đưa vào hàng lưới
                    grid_row.append(Tile(x, y, t_info['name'], t_info['walkable'], t_info['cost']))
                self.grid.append(grid_row)  # Đẩy hàng lưới hoàn chỉnh vào ma trận bản đồ grid chung
                
        # Duyệt qua danh sách thực thể thô trong JSON và chuyển đổi chúng thành các đối tượng Entity
        self.entities = [Entity(e) for e in data.get('entities', [])]
        
        # Lưu các phân vùng đặc biệt và tham số môi trường thô từ JSON sang biến tương ứng
        self.zones = data.get('zones', [])
        self.env_params = data.get('environment_params', {})

    @staticmethod
    def _validate_map(data, path):
        """Hàm xác thực tĩnh kiểm tra toàn bộ cấu trúc dữ liệu JSON để đảm bảo bản đồ có thể chạy được mượt mà."""
        def fail(field, message):
            """Hàm tiện ích nội bộ dùng để ném nhanh lỗi xác thực kèm tên trường bị lỗi."""
            raise MapValidationError(f"{path}: trường '{field}' {message}")  # Ném lỗi MapValidationError kèm thông tin cụ thể

        # Kiểm tra dữ liệu gốc của file JSON phải là một Object (dict trong Python)
        if not isinstance(data, dict):
            fail("root", "phải là một JSON object")  # Ném lỗi nếu dữ liệu gốc không phải dict

        # Kiểm tra thông tin mô tả chung 'map_info' phải có dạng Object
        info = data.get('map_info')  # Lấy trường map_info từ dữ liệu JSON
        if not isinstance(info, dict):
            fail("map_info", "phải là một object")  # Ném lỗi nếu map_info không phải dict
            
        # Các thông tin bắt buộc phải xuất hiện trong map_info của bản đồ
        for key in ('id', 'name', 'width', 'height', 'ai_category'):
            if key not in info:
                fail(f"map_info.{key}", "bị thiếu")  # Ném lỗi nếu thiếu bất kỳ trường bắt buộc nào

        width = info['width']  # Lấy chiều rộng từ thông tin bản đồ
        height = info['height']  # Lấy chiều cao từ thông tin bản đồ
        # Đảm bảo chiều rộng bản đồ là số nguyên dương hợp lệ
        if not _is_int(width) or width <= 0:
            fail("map_info.width", "phải là số nguyên dương")  # Báo lỗi nếu chiều rộng sai định dạng
        # Đảm bảo chiều cao bản đồ là số nguyên dương hợp lệ
        if not _is_int(height) or height <= 0:
            fail("map_info.height", "phải là số nguyên dương")  # Báo lỗi nếu chiều cao sai định dạng

        # Xác thực thuộc tính 'tilesets'
        tilesets = data.get('tilesets')  # Lấy trường tilesets từ JSON
        if not isinstance(tilesets, dict) or not tilesets:
            fail("tilesets", "phải là object không rỗng")  # Ném lỗi nếu tilesets trống hoặc không phải dict
        # Kiểm thử thông tin của từng ô đất mẫu trong tilesets
        for tile_id, tile in tilesets.items():
            if not isinstance(tile, dict):
                fail(f"tilesets.{tile_id}", "phải là object")  # Ném lỗi nếu thông tin tile không phải dict
            # Mỗi ô mẫu bắt buộc phải định nghĩa rõ: tên, walkable (có đi qua được không), và cost (trọng số)
            for key in ('name', 'walkable', 'cost'):
                if key not in tile:
                    fail(f"tilesets.{tile_id}.{key}", "bị thiếu")  # Ném lỗi nếu thiếu thuộc tính
            # Kiểu dữ liệu của walkable phải là dạng Boolean (True/False)
            if not isinstance(tile['walkable'], bool):
                fail(f"tilesets.{tile_id}.walkable", "phải là boolean")  # Báo lỗi nếu sai kiểu dữ liệu
            # Kiểu dữ liệu của cost phải là số thực (Real) và không được phép bị nhầm lẫn với kiểu Boolean
            if not isinstance(tile['cost'], Real) or isinstance(tile['cost'], bool):
                fail(f"tilesets.{tile_id}.cost", "phải là số")  # Báo lỗi nếu chi phí di chuyển sai kiểu dữ liệu

        # Xác thực thuộc tính 'layers' chứa cấu trúc hiển thị lưới địa hình
        layers = data.get('layers')  # Lấy danh sách các layers
        if not isinstance(layers, list):
            fail("layers", "phải là một mảng")  # Báo lỗi nếu layers không phải kiểu list
            
        # Tìm các lớp layer được đặt tên là 'terrain' trong mảng
        terrain_layers = [layer for layer in layers
                          if isinstance(layer, dict) and layer.get('name') == 'terrain']  # Lọc ra layer tên là terrain
        # Bản đồ bắt buộc phải định nghĩa duy nhất đúng một lớp địa hình nền tên là 'terrain'
        if len(terrain_layers) != 1:
            fail("layers.terrain", "phải xuất hiện đúng một lần")  # Ném lỗi nếu không có hoặc có nhiều hơn 1 terrain layer
            
        terrain = terrain_layers[0].get('data')  # Lấy ma trận dữ liệu từ terrain layer đầu tiên tìm thấy
        # Dữ liệu ma trận của địa hình phải là mảng hai chiều
        if not isinstance(terrain, list):
            fail("layers.terrain.data", "phải là một mảng hai chiều")  # Ném lỗi nếu địa hình không phải list
        # Đảm bảo số lượng hàng dữ liệu trong mảng hai chiều khớp chính xác với chiều cao 'height' của bản đồ
        if len(terrain) != height:
            fail("layers.terrain.data",
                 f"có {len(terrain)} hàng nhưng map_info.height là {height}")  # Ném lỗi nếu số lượng hàng bị lệch
                 
        # Duyệt qua từng hàng trong ma trận địa hình để kiểm tra
        for row_index, row in enumerate(terrain):
            # Mỗi hàng phải là mảng chứa số cột bằng đúng với chiều rộng 'width' của bản đồ
            if not isinstance(row, list) or len(row) != width:
                actual = len(row) if isinstance(row, list) else "không phải mảng"  # Xác định kiểu dữ liệu hàng lỗi để thông báo
                fail(f"layers.terrain.data[{row_index}]",
                     f"có độ rộng {actual}, yêu cầu {width}")  # Ném lỗi nếu độ rộng hàng không khớp width
            # Duyệt qua từng ô nhỏ trong hàng để xác minh tính chính xác của ID ô đất
            for column_index, tile_id in enumerate(row):
                # ID ô đất tham chiếu bắt buộc phải nằm trong tập hợp các ô đất mẫu đã định nghĩa trước ở 'tilesets'
                if str(tile_id) not in tilesets:
                    fail(f"layers.terrain.data[{row_index}][{column_index}]",
                         f"tham chiếu tile id '{tile_id}' chưa được định nghĩa")  # Ném lỗi nếu dùng ID rác

        # Xác thực cấu hình các thực thể 'entities'
        entities = data.get('entities')  # Lấy danh sách entities
        if not isinstance(entities, list):
            fail("entities", "phải là một mảng")  # Báo lỗi nếu entities không phải list
            
        entity_ids = set()  # Tập hợp lưu trữ ID của các thực thể để kiểm tra tính trùng lặp ID
        entity_types = []  # Danh sách lưu các loại thực thể nhằm kiểm tra sự xuất hiện của các thực thể bắt buộc
        for index, entity in enumerate(entities):
            prefix = f"entities[{index}]"  # Chuỗi prefix mô tả vị trí thực thể đang xét phục vụ thông báo lỗi
            # Mỗi thực thể phải khai báo ở dạng Object
            if not isinstance(entity, dict):
                fail(prefix, "phải là object")  # Ném lỗi nếu thực thể không phải dict
            entity_type = entity.get('type')  # Lấy loại thực thể
            position = entity.get('position')  # Lấy toạ độ thực thể
            # Thuộc tính loại thực thể 'type' phải là chuỗi không rỗng
            if not isinstance(entity_type, str) or not entity_type:
                fail(f"{prefix}.type", "phải là chuỗi không rỗng")  # Ném lỗi nếu type rỗng hoặc sai kiểu
            # Thực thể phải khai báo vị trí tọa độ 'position' dạng Object
            if not isinstance(position, dict):
                fail(f"{prefix}.position", "phải là object")  # Ném lỗi nếu thiếu toạ độ
            x = position.get('x')  # Lấy toạ độ X
            y = position.get('y')  # Lấy toạ độ Y
            # Tọa độ X và Y bắt buộc phải là các số nguyên nguyên bản
            if not _is_int(x) or not _is_int(y):
                fail(f"{prefix}.position", "phải chứa tọa độ nguyên x và y")  # Báo lỗi nếu toạ độ lẻ
            # Tọa độ này không được phép nằm ngoài phạm vi bao quanh của lưới bản đồ (width x height)
            if not (0 <= x < width and 0 <= y < height):
                fail(f"{prefix}.position",
                     f"({x}, {y}) nằm ngoài bản đồ {width}x{height}")  # Báo lỗi nếu thực thể rơi ra ngoài map
            # Đảm bảo định danh ID (nếu có) của từng thực thể là duy nhất, không trùng lặp nhau
            entity_id = entity.get('id')  # Lấy ID thực thể
            if entity_id:
                if entity_id in entity_ids:
                    fail(f"{prefix}.id", f"bị trùng giá trị '{entity_id}'")  # Ném lỗi nếu bị trùng ID thực thể
                entity_ids.add(entity_id)  # Lưu lại ID vào set để so khớp vòng lặp sau
            entity_types.append(entity_type)  # Thêm loại thực thể vào danh sách kiểm tra

        # Một màn chơi tiêu chuẩn bắt buộc phải có đúng duy nhất 1 chú chuột Jerry và 1 miếng phô mai (cheese)
        for required_type in ('jerry', 'cheese'):
            count = entity_types.count(required_type)  # Đếm tần suất xuất hiện của thực thể bắt buộc
            if count != 1:
                fail("entities", f"phải có đúng một entity '{required_type}', hiện có {count}")  # Báo lỗi nếu thiếu hoặc thừa

        # Xác thực thuộc tính phân vùng 'zones' (nếu có định nghĩa trên map)
        zones = data.get('zones', [])  # Lấy danh sách zones, mặc định là danh sách rỗng nếu không khai báo
        if not isinstance(zones, (list, dict)):
            fail("zones", "phải là mảng hoặc object")  # Báo lỗi nếu zones sai kiểu cấu trúc dữ liệu
        if isinstance(zones, list):
            for index, zone in enumerate(zones):
                if not isinstance(zone, dict):
                    fail(f"zones[{index}]", "phải là object")  # Báo lỗi nếu phần tử của zone không phải dict
                path_points = zone.get('path', [])  # Lấy mảng đường tuần tra path
                # Kiểm tra danh sách điểm trong thuộc tính tuần tra 'path'
                if path_points and not isinstance(path_points, list):
                    fail(f"zones[{index}].path", "phải là một mảng")  # Báo lỗi nếu path không phải list
                for point_index, point in enumerate(path_points):
                    # Mỗi điểm tọa độ trong path phải ở định dạng mảng [x, y] chứa hai số nguyên
                    if (not isinstance(point, list) or len(point) != 2
                            or not all(_is_int(value) for value in point)):
                        fail(f"zones[{index}].path[{point_index}]",
                             "phải có dạng [x, y] với tọa độ nguyên")  # Báo lỗi nếu toạ độ điểm sai quy chuẩn
                    x, y = point  # Giải nén tọa độ X, Y
                    # Điểm tuần tra này bắt buộc phải nằm bên trong phạm vi bản đồ
                    if not (0 <= x < width and 0 <= y < height):
                        fail(f"zones[{index}].path[{point_index}]",
                             f"({x}, {y}) nằm ngoài bản đồ {width}x{height}")  # Báo lỗi nếu điểm tuần tra nhảy ra ngoài map
                             
                area_points = zone.get('area', [])  # Lấy danh sách điểm diện tích vùng area
                # Kiểm tra danh sách điểm trong thuộc tính bao phủ 'area'
                if area_points and not isinstance(area_points, list):
                    fail(f"zones[{index}].area", "phải là một mảng")  # Báo lỗi nếu area không phải list
                for point_index, point in enumerate(area_points):
                    # Mỗi tọa độ ô đất trong area phải là một mảng [hàng, cột] gồm hai số nguyên
                    if (not isinstance(point, list) or len(point) != 2
                            or not all(_is_int(value) for value in point)):
                        fail(f"zones[{index}].area[{point_index}]",
                             "phải có dạng [row, column] với tọa độ nguyên")  # Báo lỗi nếu toạ độ diện tích sai quy chuẩn
                    row, column = point  # Giải nén chỉ số hàng và cột
                    # Điểm bao phủ này phải nằm gọn bên trong bản đồ
                    if not (0 <= row < height and 0 <= column < width):
                        fail(f"zones[{index}].area[{point_index}]",
                             f"({row}, {column}) nằm ngoài bản đồ {width}x{height}")  # Báo lỗi nếu điểm vùng rơi ra ngoài map

        # Xác thực các tham số môi trường 'environment_params'
        env_params = data.get('environment_params', {})  # Lấy env_params
        if not isinstance(env_params, dict):
            fail("environment_params", "phải là object")  # Báo lỗi nếu env_params không phải dict
        wind_chance = env_params.get('wind_chance')  # Lấy xác suất gió thổi
        # Tần suất xuất hiện gió thổi (nếu có) phải nằm trong khoảng xác suất hợp lệ là [0.0, 1.0]
        if wind_chance is not None:
            if (not isinstance(wind_chance, Real) or isinstance(wind_chance, bool)
                    or not 0.0 <= wind_chance <= 1.0):
                fail("environment_params.wind_chance", "phải nằm trong [0, 1]")  # Báo lỗi nếu xác suất sai giới hạn
        vision_radius = env_params.get('vision_radius')  # Lấy tầm nhìn tối đa của sương mù
        # Tầm nhìn tối đa (nếu có) của nhân vật phải là một số nguyên dương hoặc bằng 0
        if vision_radius is not None:
            if not _is_int(vision_radius) or vision_radius < 0:
                fail("environment_params.vision_radius", "phải là số nguyên không âm")  # Báo lỗi nếu tầm nhìn bị âm hoặc lẻ

    def get_entity_by_type(self, entity_type):
        """Lấy danh sách các đối tượng thực thể (Entity) được định nghĩa trên bản đồ dựa trên loại cụ thể (ví dụ: 'tom', 'cheese')"""
        return [e for e in self.entities if e.type == entity_type]  # Lọc qua danh sách entities và trả về các thực thể khớp loại


# ----- Đoạn mã kiểm thử chạy trực tiếp (Có thể xóa khi tích hợp vào game chính) -----
if __name__ == "__main__":
    import os  # Thư viện quản lý hệ thống tệp và hệ điều hành của Python
    
    # Lấy đường dẫn thử nghiệm tới file bản đồ của Level 1 dựa trên biến hệ thống
    map_path = MAP_LEVELS_DIR / "level_1.json"  # Tạo đối tượng đường dẫn đầy đủ tới level_1.json
    # Kiểm tra xem file bản đồ đó có thực sự tồn tại trong thư mục dự án hay không
    if os.path.exists(map_path):
        game_map = GameMap(map_path)  # Nạp bản đồ từ file
        print(f"Đã tải thành công bản đồ: {game_map.info['name']} ({game_map.width}x{game_map.height})")  # In thông tin bản đồ
        
        jerry = game_map.get_entity_by_type('jerry')[0]  # Tìm thực thể chuột Jerry đầu tiên trong danh sách
        cheese = game_map.get_entity_by_type('cheese')[0]  # Tìm miếng Phô mai đầu tiên trong danh sách
        
        print(f"Jerry bắt đầu tại tọa độ: ({jerry.x}, {jerry.y})")  # In tọa độ ban đầu của Jerry
        print(f"Mục tiêu Phô mai đặt tại tọa độ: ({cheese.x}, {cheese.y})")  # In tọa độ miếng phô mai
        
        # Kiểm tra xem đối tượng GameMap có cài đặt hàm lấy ô lân cận hay không để in ra thử nghiệm
        if hasattr(game_map, 'get_neighbors'):
            neighbors = game_map.get_neighbors(jerry.x, jerry.y)  # Lấy danh sách ô lân cận có thể đi được
            print(f"Các ô xung quanh Jerry có thể di chuyển từ điểm xuất phát: {neighbors}")  # In danh sách ô lân cận
    else:
        # Nếu chưa tạo file map tương ứng, thông báo đường dẫn để lập trình viên tạo hoặc di chuyển file tới đúng chỗ
        print(f"Chưa tìm thấy file bản đồ tại đường dẫn: {map_path}")  # In thông báo lỗi đường dẫn không tìm thấy file
