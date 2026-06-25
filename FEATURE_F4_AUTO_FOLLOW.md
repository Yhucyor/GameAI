# Chức năng F4 - Tự động đi theo đường AI

## Tổng quan
Đã thêm chức năng F4 cho phép nhân vật Jerry tự động di chuyển theo đường đi đã được thuật toán AI tìm ra (từ F3).

## Cách sử dụng

### Bước 1: Tìm đường bằng AI (F3)
1. Vào một màn chơi bất kỳ
2. Nhấn phím **F3** để chạy thuật toán AI tìm đường
3. Hệ thống sẽ hiển thị animation tìm kiếm và đường đi tối ưu

### Bước 2: Bật chế độ tự động (F4)
1. Sau khi F3 đã tìm xong đường, nhấn phím **F4**
2. Jerry sẽ tự động di chuyển theo đường đi đã tìm
3. Trên bảng điều khiển sẽ hiển thị `[AUTO: ON]` để biết đang ở chế độ tự động

### Bước 3: Tắt chế độ tự động (F4 lại)
- Nhấn **F4** lần nữa để tắt chế độ tự động và quay về điều khiển thủ công

## Các tính năng chính

### 1. Điều khiển tự động thông minh
- Jerry sẽ tự động di chuyển từng bước theo đường đã tìm
- Ưu tiên di chuyển theo hàng (row) trước, sau đó mới đến cột (column)
- Tốc độ di chuyển có cooldown 200ms giống với điều khiển thủ công

### 2. Hiển thị trạng thái
- **Bảng điều khiển bên trái**: Hiển thị `[AUTO: ON]` khi đang ở chế độ tự động
- **Console**: In ra thông báo khi bật/tắt chế độ tự động

### 3. Kết thúc tự động
- Khi Jerry đi đến cuối đường, chế độ tự động sẽ tự động tắt
- Hiển thị thông báo "Đã hoàn thành đường đi!"

### 4. Xử lý lỗi
- Nếu chưa nhấn F3 để tìm đường mà nhấn F4, sẽ hiển thị thông báo:
  ```
  [F4] Chưa có đường đi! Hãy nhấn F3 trước để tìm đường.
  ```

## Thay đổi kỹ thuật

### 1. File `src/core/app_controller.py`
- **Thêm biến lưu trữ**:
  - `self.ai_path`: Lưu đường đi tìm được từ AI
  - `self.auto_follow_enabled`: Trạng thái bật/tắt chế độ tự động
  - `self.auto_follow_index`: Vị trí hiện tại trong đường đi

- **Thêm xử lý F4**:
  - Bật/tắt chế độ tự động
  - Kiểm tra có đường đi hay không

- **Logic di chuyển tự động**:
  - Tính toán action dựa trên vị trí hiện tại và vị trí tiếp theo trong path
  - Tự động tắt khi hoàn thành

### 2. File `src/ui/renderer.py`
- **Thêm biến trạng thái**: `self.auto_mode_status`
- **Thêm phương thức**: `set_auto_mode_status(status: str)`
- **Cập nhật hướng dẫn**: Thêm "F4 - Tu dong di" vào danh sách phím

### 3. Hiển thị trực quan
- Trạng thái `[AUTO: ON]` hiển thị màu vàng (255, 215, 0) ở bảng điều khiển AI

## Ví dụ sử dụng

```
1. Người chơi vào Level 1
2. Nhấn F3 → AI tìm đường bằng BFS
3. Nhấn F4 → Jerry tự động di chuyển
4. Quan sát Jerry đi theo đường tối ưu
5. Nhấn F4 lại nếu muốn điều khiển thủ công
```

## Lưu ý

### Tương thích với các level
- Hoạt động với tất cả các level (1-6)
- Với Level 4 (platformer), có thể cần điều chỉnh thêm để hỗ trợ các action JUMP

### Giới hạn hiện tại
- Chỉ hỗ trợ di chuyển 4 hướng cơ bản (UP, DOWN, LEFT, RIGHT)
- Chưa hỗ trợ các action đặc biệt như JUMP_LEFT, JUMP_RIGHT cho Level 4

### Cải tiến trong tương lai
- Thêm tùy chọn tốc độ di chuyển tự động
- Hỗ trợ tạm dừng giữa chừng
- Hiển thị progress bar cho đường đi
- Hỗ trợ đầy đủ các action cho Level 4

## Kích thước màn hình

### Cập nhật kích thước cố định
- Kích thước cửa sổ game: **800x600** (giống với launcher)
- Bảng trái: 250 pixels
- Cell size tự động: 31 pixels (cho grid 15x15)
- Đảm bảo trải nghiệm nhất quán giữa launcher và game

## Demo và Test
Để test chức năng:
```bash
python src/main.py
```
1. Chọn level bất kỳ từ menu
2. Nhấn F3 để tìm đường
3. Nhấn F4 để bật tự động
4. Quan sát Jerry di chuyển

---
**Ngày cập nhật**: 2026-06-25  
**Phiên bản**: 1.0
