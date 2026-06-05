# Thiết Kế Nền Tảng Map và Loader cho Game AI 2D

Tài liệu này mô tả kiến trúc thiết kế JSON và module `map_loader.py` để hỗ trợ 6 màn chơi (6 nhóm thuật toán AI từ giáo trình Russell & Norvig 2016) bao gồm:
1. Tìm kiếm mù (BFS, DFS, UCS)
2. Tìm kiếm có thông tin (A*, Greedy)
3. Thỏa mãn ràng buộc (CSP)
4. Tìm kiếm đối kháng (Minimax, Alpha-Beta)
5. Tìm kiếm cục bộ (Local Search)
6. Học tăng cường / Quy hoạch động (MDP, RL)

## 1. Nguyên Tắc Thiết Kế Cốt Lõi

Sử dụng cấu trúc **Dữ liệu phân lớp (Layered Data)** tương tự chuẩn của phần mềm Tiled Map Editor nhưng được tinh chỉnh riêng. Hệ thống phân tách rõ ràng:
- **Metadata:** Thông tin chung về map, loại thuật toán.
- **Tilesets:** Bảng tra cứu ô địa hình và chi phí (cost) di chuyển.
- **Layers:** Lưới tọa độ 2D của địa hình.
- **Entities:** Các thực thể động (Jerry, Tom, Spike, Cánh cửa).
- **Zones & Params:** Các thông số đặc biệt cho AI (vùng giới hạn, phần thưởng MDP).

## 2. Cấu Trúc JSON Chuẩn

Dưới đây là ví dụ cấu trúc file `level_2.json` (Phòng Khách - Có thảm và sàn trơn, AI A*):

```json
{
  "map_info": {
    "id": "level_2",
    "name": "Phòng Khách",
    "width": 15,
    "height": 15,
    "ai_category": "informed_search",
    "description": "Sử dụng A* để tìm đường tối ưu qua thảm và sàn trơn"
  },
  "tilesets": {
    "0": {"name": "floor", "walkable": true, "cost": 1.0},
    "1": {"name": "wall", "walkable": false, "cost": -1},
    "2": {"name": "carpet", "walkable": true, "cost": 2.0},
    "3": {"name": "slippery_floor", "walkable": true, "cost": 0.5}
  },
  "layers": [
    {
      "name": "terrain",
      "type": "tilelayer",
      "data": [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 2, 2, 0, 3, 3, 0, 0, 0, 0, 0, 0, 1]
      ]
    }
  ],
  "entities": [
    {
      "id": "player_1",
      "type": "jerry",
      "position": {"x": 1, "y": 1}
    },
    {
      "id": "door_next",
      "type": "door",
      "position": {"x": 13, "y": 13},
      "properties": {
        "target_map": "level_3.json"
      }
    },
    {
      "id": "spike_1",
      "type": "obstacle_dynamic",
      "position": {"x": 7, "y": 7},
      "properties": {
        "noise_radius": 3
      }
    },
    {
      "id": "tom_1",
      "type": "enemy_adversarial",
      "position": {"x": 12, "y": 2}
    }
  ],
  "zones": [
    {
      "name": "hiding_spots",
      "type": "csp_locations",
      "positions": [{"x": 2, "y": 3}, {"x": 5, "y": 8}, {"x": 10, "y": 10}]
    }
  ],
  "environment_params": {
    "mdp_rewards": {
      "catch_jerry": 100,
      "step_penalty": -1
    }
  }
}
```

## 3. Cách Cấu Trúc Này Hỗ Trợ 6 Màn Chơi

* **Màn 1 & 2 (Search Mù & Heuristic):** Thuật toán sẽ dùng mảng `tilesets` để lấy `cost`. Ô sàn trơn có cost 0.5, thảm có cost 2.0.
* **Màn 3 (CSP):** Thuật toán sẽ đọc mảng `zones -> hiding_spots` để lấy tập domain (vị trí ẩn náu ứng viên).
* **Màn 4 & 5 (Adversarial / Local Search):** Các `entities` như Spike có `properties.noise_radius`. Hàm đánh giá Heuristic / Utility Function sẽ tự động lấy thông số này để áp dụng penalty nếu đi vào vùng ồn.
* **Màn 6 (MDP / RL):** Đối tượng `environment_params.mdp_rewards` chứa phần thưởng hoặc hình phạt theo từng bước đi để cập nhật Q-Table / Value Table.
* **Cơ chế Chuyển Màn:** Entity loại `door` có thuộc tính `target_map`. Khi tọa độ của Jerry trùng với cửa, game sẽ load file JSON của `target_map`.

## 4. Kiến trúc `map_loader.py`

Thiết kế các class để bọc (wrap) dữ liệu tĩnh, giúp AI dễ dàng truy vấn:

```python
import json

class Tile:
    def __init__(self, x, y, name, walkable, cost):
        self.x = x
        self.y = y
        self.name = name
        self.walkable = walkable
        self.cost = cost

class Entity:
    def __init__(self, data):
        self.type = data['type']
        self.x = data['position']['x']
        self.y = data['position']['y']
        self.properties = data.get('properties', {})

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
        """API cho các thuật toán Search"""
        neighbors = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                tile = self.grid[ny][nx]
                if tile.walkable:
                    neighbors.append(tile)
        return neighbors

    def get_entity(self, entity_type):
        return [e for e in self.entities if e.type == entity_type]
```

## Lời Khuyên Triển Khai
- **Khuyên dùng Tiled Map Editor (mapeditor.org)** để thiết kế map trực quan và xuất ra JSON, tránh phải gõ mảng số bằng tay.
- Tách biệt `GameMap` (chứa Static Data) và `GameState` (lưu tọa độ thay đổi theo thời gian thực) để tiết kiệm bộ nhớ khi chạy Minimax / MDP.
