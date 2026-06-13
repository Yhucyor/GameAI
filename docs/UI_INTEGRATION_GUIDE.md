# HƯỚNG DẪN TÍCH HỢP UI (HUD OVERLAY) CHO CORE GAME

Tài liệu này dành cho thành viên chịu trách nhiệm thiết kế giao diện (UI) và Overlay để hiển thị thông tin màn chơi, Máu (HP), Điểm số ở cạnh trên của cửa sổ game.

## 1. Cấu trúc Cửa Sổ (Window Layout)
Theo thiết kế mới, màn hình sẽ được chia làm 2 phần (từ trên xuống):
- **Phần 1 (Top HUD/Overlay):** Hình chữ nhật nằm sát trên cùng, chiếm toàn bộ chiều dài cửa sổ. Chiều rộng (height) khoảng `60px` -> `80px` (đủ để hiển thị Thanh Máu, Số Lượt, Số Mạng, Điểm số).
- **Phần 2 (Game Grid):** Ma trận ô vuông chứa bản đồ Game.

**👉 Việc cần làm cho UI Designer:**
Trong file `src/ui/renderer.py`, tại hàm `__init__`, bạn cần sửa đổi chiều cao tổng của màn hình:
```python
# Cấu hình chiều cao HUD
self.hud_height = 80 
window_width = self.grid_size * self.cell_size
window_height = self.grid_size * self.cell_size + self.hud_height # Thêm khoảng không cho HUD

self.screen = pygame.display.set_mode((window_width, window_height))
```
Và trong hàm `draw_state`, khi vẽ các ô Grid, bạn cần **cộng thêm `self.hud_height` vào trục Y** để đẩy toàn bộ bản đồ dịch xuống dưới.

## 2. Cách Đọc Dữ Liệu Từ Core (GameState)
Engine (do Thành viên 1 thiết kế) đã chuẩn bị sẵn toàn bộ dữ liệu ở trong biến `state` (đối tượng `GameState`). Bạn chỉ cần truy cập vào chúng để vẽ:

### A. Thông tin của Jerry
- `state.jerry_hp`: Số lượng máu hiện tại của Jerry (kiểu `int`).
- `state.jerry_max_hp`: Máu tối đa của Jerry (hiện tại là 3).
- *Ví dụ hiển thị:* Vẽ hình 3 trái tim, số lượng trái tim đỏ bằng với `jerry_hp`, trái tim xám nếu bị mất máu.

### B. Thông tin trạng thái bất động (Stun)
- `state.jerry_stunned_turns`: Số lượt Jerry đang bị bất động. Nếu giá trị `> 0`, Jerry đang bị choáng.
- *Ví dụ hiển thị:* Hiện chữ "STUNNED" chớp nháy đỏ trên màn hình hoặc đổi màu thanh máu.

### C. Thông tin Màn Chơi (Level Data)
- `state.turn`: Số lượt (nước đi) đã diễn ra. Có thể dùng để hiển thị "Time Elapsed".
- `state.score`: Điểm số (nếu có nhặt vật phẩm).

### D. Thông tin Boss / Kẻ thù (Cho màn 6)
- `state.enemies`: Là một tuple chứa danh sách kẻ thù theo dạng `(id, type, (row, col), hp)`.
- *Ví dụ hiển thị Boss HP:*
```python
for (eid, etype, epos, ehp) in state.enemies:
    if etype == 'vacuum_boss':
        # Vẽ một thanh máu dài khổng lồ ở chính giữa HUD cho con Boss
        draw_boss_hp_bar(ehp, max_boss_hp=10)
```

## 3. Code Snippet Mẫu cho HUD
Bạn có thể tạo một phương thức riêng `draw_hud(self, state)` trong `Renderer` và gọi nó ở cuối hàm `draw_state`:

```python
def draw_hud(self, state):
    # Vẽ nền hình chữ nhật ở trên cùng
    hud_rect = pygame.Rect(0, 0, self.grid_size * self.cell_size, self.hud_height)
    pygame.draw.rect(self.screen, (20, 20, 25), hud_rect)
    pygame.draw.line(self.screen, (100, 100, 100), (0, self.hud_height), (hud_rect.width, self.hud_height), 2)
    
    # Text
    font = pygame.font.SysFont("Courier New", 20, bold=True)
    
    # Máu
    hp_text = font.render(f"HP: {state.jerry_hp}/{state.jerry_max_hp}", True, (255, 60, 60))
    self.screen.blit(hp_text, (20, 20))
    
    # Lượt (Time)
    turn_text = font.render(f"Turn: {state.turn}", True, (200, 200, 200))
    self.screen.blit(turn_text, (200, 20))
    
    # Báo hiệu Choáng
    if state.jerry_stunned_turns > 0:
        stun_text = font.render(f"STUNNED!", True, (255, 255, 0))
        self.screen.blit(stun_text, (350, 20))
```

## Tóm Lược
- Core hoạt động hoàn toàn độc lập với giao diện. 
- Core tự xử lý trừ máu, hồi máu và bất động.
- Trách nhiệm của Overlay UI chỉ là đọc các thuộc tính `jerry_hp`, `jerry_max_hp`, `jerry_stunned_turns`, và `enemies` trong `GameState` để hiển thị sao cho sinh động.
