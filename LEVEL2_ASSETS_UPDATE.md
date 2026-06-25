# Cập Nhật Assets cho Level 2 - Phòng Khách 🛋️

## Tổng Quan
Đã tích hợp thành công các asset living room từ archive vào Level 2 (Phòng Khách Tinh Tế).

## Các Asset Mới

### 1. 🗄️ Cabinet (Tủ)
- **File**: `assets/tiles/cabinet_tile.png`
- **Nguồn**: `assets/archive/legacy_items_code/Cabinet.png`
- **Vị trí trên map**: 
  - (1, 3) và (1, 13) - Hai tủ đối xứng ở phía trên
  - (2, 3) - Tủ trên cùng bên trái
- **Thuộc tính**: 
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)

### 2. 🛋️ Sofa (Ghế Sofa)
- **File**: `assets/tiles/sofa_tile.png`
- **Nguồn**: `assets/archive/legacy_items_code/Sofa.png`
- **Vị trí trên map**:
  - Hàng 4-6, cột 3: Bộ sofa bên trái
  - Hàng 4-6, cột 11: Bộ sofa bên phải
  - Hàng 8-9, cột 5-9: Bộ sofa lớn ở giữa phòng
- **Thuộc tính**:
  - Walkable: ❌ (không thể đi qua)
  - Cost: -1 (chướng ngại vật)

### 3. 🟥 Rug (Thảm)
- **File**: `assets/tiles/rug_tile.png`
- **Nguồn**: `assets/archive/legacy_items_code/Rug.png`
- **Vị trí trên map**:
  - Hàng 4-6, cột 5-9: Thảm trung tâm lớn
  - Hàng 5-6, cột 12: Thảm nhỏ bên cạnh piano
  - Hàng 13-14, cột 10-12: Thảm ở góc dưới
- **Thuộc tính**:
  - Walkable: ✅ (có thể đi qua)
  - Cost: 2.0 (di chuyển chậm hơn)
  - **Gameplay**: Jerry đi trên thảm sẽ tốn nhiều turn hơn

## Thay Đổi Technical

### 1. Map Configuration (`src/maps/levels/level_2.json`)
```json
"tilesets": {
  "2": {"name": "cabinet", "walkable": false, "cost": -1},
  "3": {"name": "sofa", "walkable": false, "cost": -1},
  "4": {"name": "rug", "walkable": true, "cost": 2.0}
}
```

### 2. Renderer Updates (`src/ui/renderer.py`)

#### Cập nhật `_draw_wall_tile()`:
- Thêm logic render đặc biệt cho cabinet và sofa ở level 2
- Cabinet được vẽ tại vị trí (1, 3) và (1, 13)
- Sofa được vẽ tại nhiều vị trí tạo bộ ghế ngồi

#### Cập nhật `draw_walkable_tile()`:
- Ưu tiên sử dụng `rug_tile.png` cho level 2 khi cost = 2.0
- Fallback sang `red_carpet_tile.png` nếu không tìm thấy rug

## Layout Phòng Khách

```
┌─────────────────────────────────────────────┐
│  [Tường]                          [Tường]   │
│  Cabinet      🔥Fireplace🔥    🪜  Cabinet  │
│               🔥Fireplace🔥                 │
│  🌿                                         │
│         Sofa    🟥🟥🟥🟥🟥    Sofa    🎹     │
│         Sofa    🟥🟥🟥🟥🟥    Sofa    🎹     │
│         Sofa    🟥🟥🟥🟥🟥    Sofa    🎹     │
│                                       🎹     │
│                Sofa Sofa Sofa               │
│                Sofa Sofa Sofa          🌿   │
│                                        🌿   │
│  🐭                                         │
│         🌿🌿              🌿🌿        🚪     │
│         🌿🌿              🌿🌿  🟥🟥🟥       │
│         [Tường]  🪟🪟🪟  [Tường] 🟥🟥🟥      │
└─────────────────────────────────────────────┘
```

## Thống Kê Tile Usage

| Tile Type | Số Lượng | Phần Trăm |
|-----------|----------|-----------|
| Sàn gạch  | 98       | 43.6%     |
| Tường     | 55       | 24.4%     |
| **Rug (NEW)** | **23** | **10.2%** |
| **Sofa (NEW)** | **16** | **7.1%** |
| Cây cảnh  | 11       | 4.9%      |
| Lò sưởi   | 10       | 4.4%      |
| Piano     | 4        | 1.8%      |
| **Cabinet (NEW)** | **3** | **1.3%** |
| Cửa sổ    | 3        | 1.3%      |
| Cầu thang | 2        | 0.9%      |

## Testing

### Chạy Test
```bash
python test_level2_assets.py
```

### Visualize Map
```bash
python visualize_level2.py
```

### Load Game với Level 2
```bash
python main.py
# Chọn Level 2 từ menu
```

## Gameplay Impact

1. **Strategic Movement**: 
   - Thảm (rug) tạo các khu vực di chuyển chậm (cost 2.0)
   - Jerry phải cân nhắc giữa đường tắt qua thảm vs đường vòng

2. **Obstacles**:
   - Cabinet và sofa tạo chướng ngại vật phức tạp hơn
   - Yêu cầu thuật toán tìm đường thông minh hơn

3. **Visual Appeal**:
   - Map trở nên sống động và chân thực hơn với assets thực tế
   - Dễ nhận diện các khu vực chức năng (góc ngồi, khu vực trung tâm)

## Files Changed

### Modified Files:
- ✏️ `src/maps/levels/level_2.json` - Cập nhật tilesets
- ✏️ `src/ui/renderer.py` - Thêm logic render cho living room assets

### New Files:
- ➕ `assets/tiles/cabinet_tile.png` - Cabinet sprite
- ➕ `assets/tiles/sofa_tile.png` - Sofa sprite  
- ➕ `assets/tiles/rug_tile.png` - Rug sprite
- ➕ `test_level2_assets.py` - Test script
- ➕ `visualize_level2.py` - Visualization script

## Kết Luận

✅ Đã tích hợp thành công các asset living room vào Level 2!
✅ Map giữ nguyên gameplay nhưng trực quan hơn
✅ Tất cả test đều pass
✅ Không có breaking changes

---
**Date**: 2026-06-25
**Author**: Kiro AI Assistant
