# Jerry Standing Animation Fix

## Vấn đề (Problem)
Jerry chỉ hiển thị animation "Running" khi di chuyển, nhưng khi người dùng thả phím di chuyển, Jerry vẫn tiếp tục hiển thị animation "Running" thay vì chuyển về trạng thái "Standing".

## Nguyên nhân (Root Cause)
Trong file `src/core/app_controller.py`, hệ thống chỉ xử lý sự kiện `KEYDOWN` (khi phím được nhấn xuống). Khi người dùng thả phím, không có code nào gửi `Action.STAY` để cập nhật trạng thái của Jerry về đứng yên.

## Giải pháp (Solution)

### 1. Cập nhật `app_controller.py` (Dòng ~244-285)
**Thay đổi chính:**
- Thay vì chỉ xử lý sự kiện `KEYDOWN`, giờ sử dụng `pygame.key.get_pressed()` để liên tục kiểm tra trạng thái phím
- Khi không có phím di chuyển nào được nhấn, tự động gửi `Action.STAY` để cập nhật trạng thái
- Thêm `movement_cooldown = 200ms` để kiểm soát tốc độ di chuyển

**Code mới:**
```python
# Check for keyboard state continuously to detect when keys are released
if not self.engine.state.is_win() and not self.engine.state.is_lose() and transition_timer == 0:
    keys = pygame.key.get_pressed()
    action = Action.STAY  # Mặc định là STAY
    
    # Check movement keys in priority order
    if keys[pygame.K_UP]:
        action = Action.UP
    elif keys[pygame.K_DOWN]:
        action = Action.DOWN
    elif keys[pygame.K_LEFT]:
        action = Action.LEFT
    elif keys[pygame.K_RIGHT]:
        action = Action.RIGHT
    
    # Apply movement with cooldown
    if current_time - last_movement_time >= movement_cooldown:
        self.engine.step(action)
        last_movement_time = current_time
```

### 2. Cập nhật `renderer.py` (Dòng ~403-420)
**Thay đổi:**
- Làm rõ logic chọn sprite: khi `last_action == Action.STAY`, đặt `is_moving = False`
- Khi `is_moving = False`, sử dụng `jerry_standing_sprites`
- Khi `is_moving = True`, sử dụng `jerry_running_sprites`
- Loại bỏ code debug không cần thiết

## Kết quả (Result)
✅ Jerry hiển thị animation "Standing" khi game bắt đầu (chưa nhấn phím)
✅ Jerry hiển thị animation "Running" khi di chuyển (UP/DOWN/LEFT/RIGHT)
✅ Jerry **chuyển ngay về animation "Standing"** khi người dùng thả phím di chuyển
✅ Jerry đổi hướng (flip) khi di chuyển LEFT/RIGHT

## Cách test
1. Chạy game: `python src/main.py`
2. Chọn Play để vào level 1
3. **Trước khi nhấn phím**: Jerry hiển thị animation Standing (3 frames)
4. **Nhấn và giữ phím di chuyển (UP/DOWN/LEFT/RIGHT)**: Jerry hiển thị animation Running (5 frames)
5. **Thả phím**: Jerry chuyển ngay về animation Standing

## Files đã thay đổi
- `src/core/app_controller.py` - Thêm kiểm tra liên tục trạng thái phím
- `src/ui/renderer.py` - Làm rõ logic chọn sprite dựa trên `is_moving`

---
**Status:** ✅ HOÀN THÀNH (COMPLETED)
**Date:** 2026-06-25
