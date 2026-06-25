# Cập Nhật Assets cho Level 1 - Nhà Bếp 🍽️

## Tổng Quan
Đã tích hợp thành công các asset kitchen từ thư mục `assets/maps/Chicken_Room` vào Level 1 (Nhà Bếp).

## Các Asset Mới

### 1. 🍽️ Dining Table (Bàn Ăn)
- **File**: `assets/tiles/dining_table_tile.png`
- **Nguồn**: `assets/maps/Chicken_Room/DiningTable.png`
- **Vị trí trên map**: 
  - Hàng 1-3: Dining tables ở khu vực trên
  - Hàng 5: Một table gần island sink
  - Hàng 13: Một dãy 4 tables ở khu vực dưới
- **Thuộc tính**: 
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)
  - **Tile ID**: 2

### 2. 🗄️ Kitchen Cabinet (Tủ Bếp)
- **File**: `assets/tiles/kitchen_cabinet_tile.png`
- **Nguồn**: `assets/maps/Chicken_Room/Cabinet.png`
- **Vị trí trên map**:
  - (1, 7): Cabinet ở phía trên
  - (3, 13): Cabinet ở góc trên-phải
  - (12, 7-8): Hai cabinets ở khu vực dưới
- **Thuộc tính**:
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)
  - **Tile ID**: 3

### 3. 🌿 Fern Plant (Cây Dương Xỉ)
- **File**: `assets/tiles/fern_plant_tile.png`
- **Nguồn**: `assets/maps/Chicken_Room/FernPlant.png`
- **Vị trí trên map**:
  - (8, 5): Một cây plant trang trí
- **Thuộc tính**:
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)
  - **Tile ID**: 4

### 4. 🔥 Stove (Bếp Lửa)
- **File**: `assets/tiles/stove_tile.png`
- **Nguồn**: `assets/maps/Chicken_Room/FullStove.png`
- **Vị trí trên map**:
  - (6, 8-9): Hai ô stove liên tiếp
- **Thuộc tính**:
  - Walkable: ✅ (có thể đi qua nhưng nguy hiểm!)
  - Cost: 3.0 (rất tốn kém - có thể bị burn)
  - **Gameplay**: Jerry có thể đi qua nhưng sẽ tốn rất nhiều cost
  - **Tile ID**: 5

### 5. 🚰 Island Sink (Bồn Rửa Trung Tâm)
- **File**: `assets/tiles/island_sink_tile.png`
- **Nguồn**: `assets/maps/Chicken_Room/IslandSink.png`
- **Vị trí trên map**:
  - (5, 5-6): Island sink ở giữa nhà bếp
- **Thuộc tính**:
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)
  - **Tile ID**: 6

### 6. 📺 Appliances (Thiết Bị Điện)
- **File**: `assets/tiles/appliances_tile.png`
- **Nguồn**: `assets/maps/Chicken_Room/Appliances.png`
- **Vị trí trên map**:
  - (9, 4-5): Appliances ở khu vực giữa
- **Thuộc tính**:
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)
  - **Tile ID**: 7

## Thay Đổi Technical

### 1. Map Configuration (`src/maps/levels/level_1.json`)
```json
"tilesets": {
  "0": {"name": "sàn_caro", "walkable": true, "cost": 1.0},
  "1": {"name": "tường", "walkable": false, "cost": -1},
  "2": {"name": "dining_table", "walkable": false, "cost": -1},
  "3": {"name": "kitchen_cabinet", "walkable": false, "cost": -1},
  "4": {"name": "fern_plant", "walkable": false, "cost": -1},
  "5": {"name": "stove", "walkable": true, "cost": 3.0},
  "6": {"name": "island_sink", "walkable": false, "cost": -1},
  "7": {"name": "appliances", "walkable": false, "cost": -1}
}
```

### 2. Renderer Updates (`src/ui/renderer.py`)

#### Thêm `tile_grid` attribute:
- Lưu mapping từ (row, col) → tile_name
- Được load từ map JSON file

#### Thêm `load_tile_grid_from_map()` method:
```python
def load_tile_grid_from_map(self, map_file_path):
    """Load tile grid mapping từ map JSON file."""
```

#### Cập nhật `_draw_wall_tile()`:
- Kiểm tra tile_grid để lấy tile name
- Render sprite tương ứng nếu có trong level_tile_imgs

#### Cập nhật `draw_walkable_tile()`:
- Thêm logic render stove cho level 1 (cost 3.0)

### 3. App Controller Updates (`src/core/app_controller.py`)
- Gọi `renderer.load_tile_grid_from_map(map_path)` sau khi load level assets

## Layout Nhà Bếp

```
┌─────────────────────────────────────────────┐
│  [Tường bao quanh toàn bộ]                  │
│  🍽️🍽️      🗄️ │              🧀             │
│                │              🚪             │
│  🍽️            │              🗄️             │
│         │ │                │                │
│         │ 🚰🚰🍽️            │                │
│                     🔥🔥    │                │
│      │                │ │  │ │              │
│      │    🌿                                │
│      │ 📺📺                                  │
│      │ │ │        │ │ │    │               │
│                              │              │
│  │              🗄️🗄️          │             │
│  🐭      🍽️🍽️🍽️🍽️                           │
│  [Tường]              [Tường]               │
└─────────────────────────────────────────────┘
```

## Thống Kê Tile Usage

| Tile Type | Số Lượng | Phần Trăm |
|-----------|----------|-----------|
| Sàn caro  | 123      | 54.7%     |
| Tường     | 83       | 36.9%     |
| **Dining Table (NEW)** | **8** | **3.6%** |
| **Kitchen Cabinet (NEW)** | **4** | **1.8%** |
| **Island Sink (NEW)** | **2** | **0.9%** |
| **Stove (NEW)** | **2** | **0.9%** |
| **Appliances (NEW)** | **2** | **0.9%** |
| **Fern Plant (NEW)** | **1** | **0.4%** |

## Testing

### Chạy Test
```bash
python test_level1_kitchen.py
```

### Visualize Map
```bash
python visualize_level1.py
```

### Load Game với Level 1
```bash
python main.py
# Chọn Level 1 từ menu
```

## Gameplay Impact

1. **Dangerous Stove**: 
   - Stove có cost 3.0 - rất nguy hiểm!
   - Jerry có thể đi qua nhưng AI sẽ tránh trừ khi không còn cách nào khác
   - Tạo strategic choice: risk vs safety

2. **Kitchen Layout**:
   - Dining tables, cabinets, và island sink tạo obstacles phức tạp
   - Yêu cầu thuật toán BFS/DFS/UCS thông minh hơn
   - Map trở nên realistic như một nhà bếp thật

3. **Visual Appeal**:
   - Map sinh động với các thiết bị bếp thực tế
   - Dễ nhận diện các khu vực chức năng (bếp nấu, bàn ăn, tủ đồ)
   - Appliances và decorations tạo không khí sống động

## Files Changed

### Modified Files:
- ✏️ `src/maps/levels/level_1.json` - Cập nhật tilesets và map data
- ✏️ `src/ui/renderer.py` - Thêm tile_grid và logic render
- ✏️ `src/core/app_controller.py` - Gọi load_tile_grid_from_map

### New Files:
- ➕ `assets/tiles/dining_table_tile.png` - Dining table sprite
- ➕ `assets/tiles/kitchen_cabinet_tile.png` - Kitchen cabinet sprite  
- ➕ `assets/tiles/fern_plant_tile.png` - Fern plant sprite
- ➕ `assets/tiles/stove_tile.png` - Stove sprite
- ➕ `assets/tiles/island_sink_tile.png` - Island sink sprite
- ➕ `assets/tiles/appliances_tile.png` - Appliances sprite
- ➕ `test_level1_kitchen.py` - Test script
- ➕ `visualize_level1.py` - Visualization script

## So Sánh Before/After

### Before (Generic Names):
- bàn_bếp (generic table)
- tủ_bếp (generic cabinet)
- ghế (chair)
- bếp_lửa (generic stove)

### After (Specific Kitchen Assets):
- 🍽️ dining_table (real dining table sprite)
- 🗄️ kitchen_cabinet (real kitchen cabinet sprite)
- 🌿 fern_plant (decorative plant)
- 🔥 stove (full stove with visual)
- 🚰 island_sink (modern island sink)
- 📺 appliances (kitchen appliances)

## Kết Luận

✅ Đã tích hợp thành công 6 assets kitchen từ Chicken_Room!
✅ Map Level 1 giờ trông như một nhà bếp thật sự
✅ Tất cả test đều pass
✅ Gameplay mechanics được cải thiện với stove danger
✅ Visual quality tăng lên đáng kể

---
**Date**: 2026-06-25
**Author**: Kiro AI Assistant
