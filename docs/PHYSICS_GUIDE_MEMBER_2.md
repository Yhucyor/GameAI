# HƯỚNG DẪN TÍCH HỢP VẬT LÝ VÀ CƠ CHẾ ĐẶC BIỆT (DÀNH CHO THÀNH VIÊN 2)

Tài liệu này là cẩm nang kỹ thuật hướng dẫn bạn (Thành viên 2) cách can thiệp vào Core Engine (đã được Thành viên 1 xây dựng rất vững chắc) để lập trình **2 cơ chế Vật lý cực khó** cho Level 3 và Level 4.

Kiến trúc hiện tại tuân thủ nghiêm ngặt **Tính bất biến (Immutable)** của `GameState`. Vì vậy, nguyên tắc sống còn là: **Tuyệt đối không sửa trực tiếp biến trong `state`, mà phải dùng hàm để sinh ra một `GameState` mới!**

---

## NHIỆM VỤ 1: CƠ CHẾ TRÔI MÀN HÌNH (LEVEL 3 - PIANO TILES)
**Mục tiêu:** Màn hình tự động cuộn (trượt) xuống dưới theo thời gian. Nếu Jerry không chịu đi lên hoặc bị tường đẩy tụt xuống đáy màn hình (row >= grid_size), Jerry sẽ chết.

**Cách thực hiện trong `src/core/game_engine.py`:**

1. **Nhận diện Level 3:** Tại đầu hàm `step(self, action)`, hãy kiểm tra xem bản đồ hiện tại có phải là màn 3 không:
```python
is_level_3 = "level_3" in self.current_map_file
```

2. **Logic Tịnh tiến (Scrolling):** 
Vào cuối Giai đoạn 3 (sau khi Kẻ thù đã đi xong), nếu là Level 3, bạn thực hiện "dịch chuyển toàn bộ vũ trụ" xuống 1 hàng (`row + 1`). Thay vì di chuyển tường (rất nặng), ta dịch chuyển Jerry và Phô mai lên trên (`row - 1`) thì hiệu ứng tương đương. Tuy nhiên, cách dễ hiểu nhất là dịch chuyển mọi thực thể:
```python
if is_level_3:
    # 1. Dịch chuyển tường
    new_walls = frozenset((r+1, c) for (r, c) in state.walls if r+1 < state.grid_size)
    
    # 2. Dịch chuyển Jerry
    jr, jc = state.jerry_pos
    new_jerry_pos = (jr+1, jc)
    
    # KHI JERRY BỊ CUỘN RƠI KHỎI MÀN HÌNH -> THUA TRỰC TIẾP (Game Over)
    if new_jerry_pos[0] >= state.grid_size:
        state = state.apply_jerry_state(new_jerry_pos, hp_change=-999) # Trừ sạch máu
    else:
        state = replace(state, walls=new_walls, jerry_pos=new_jerry_pos)
```

---

## NHIỆM VỤ 2: TRỌNG LỰC & NHẢY (LEVEL 4 - MARIO PLATFORMER)
**Mục tiêu:** Jerry bị hút xuống dưới đất liên tục (Gravity). Cần thêm lệnh `JUMP` để nhảy lên nền tảng cao hơn.

**Cách thực hiện:**

### Bước 2.1: Mở rộng Action Space
Vào file `src/core/action.py`, thêm hành động JUMP:
```python
from enum import Enum

class Action(Enum):
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4
    STAY = 5
    JUMP = 6  # <-- THÊM DÒNG NÀY
```

### Bước 2.2: Sửa `GameState` để lưu Vận tốc rơi
Vào `src/core/game_state.py`, thêm 1 trường mới để lưu lực nhảy:
```python
@dataclass(frozen=True)
class GameState:
    # ... (giữ nguyên các dòng cũ)
    jerry_velocity_y: int = 0  # <--- THÊM DÒNG NÀY (Vận tốc trục dọc)
```

### Bước 2.3: Bổ sung Trọng Lực (Gravity) vào Engine
Vào `src/core/game_engine.py`, trong Giai đoạn 1 (Jerry's Turn), viết đè logic như sau:

```python
is_level_4 = "level_4" in self.current_map_file
jr, jc = state.jerry_pos
vy = getattr(state, 'jerry_velocity_y', 0)

if is_level_4:
    # 1. Bẻ cong Action Space
    if action == Action.JUMP:
        # Chỉ được nhảy nếu ngay dưới chân (jr+1, jc) là tường (đứng trên đất)
        if (jr+1, jc) in state.walls:
            vy = -3  # Lực nảy lên 3 ô
            action = Action.STAY # Hủy action để không vướng logic di chuyển cũ

    # 2. Xử lý Trọng lực & Vận tốc
    vy += 1 # Gia tốc trọng trường (mỗi turn kéo xuống 1)
    
    # 3. Tính toán vị trí mới theo vy
    nr = jr
    for _ in range(abs(vy)):
        step = 1 if vy > 0 else -1
        if (nr + step, jc) not in state.walls and 0 <= (nr + step) < state.grid_size:
            nr += step
        else:
            vy = 0 # Đập đầu vào trần hoặc chạm đất -> Vận tốc về 0
            break
            
    # Chồng tiếp di chuyển Trái/Phải của người chơi
    if action == Action.LEFT and (nr, jc-1) not in state.walls:
        jc -= 1
    elif action == Action.RIGHT and (nr, jc+1) not in state.walls:
        jc += 1

    # Thay thế lệnh di chuyển cơ bản của Engine
    jerry_pos = (nr, jc)
    # Nhớ lưu trạng thái velocity_y vào GameState
    state = replace(state, jerry_pos=jerry_pos, jerry_velocity_y=vy)
```

## TỔNG KẾT
Làm hệ thống vật lý trong mô hình Turn-based Grid là rất đặc thù. Thành viên 2 cần chú ý ranh giới va chạm (Collision) của tường. Đặc biệt ở màn 4, logic `JUMP` sẽ khiến **Không gian trạng thái (State Space) phình to gấp nhiều lần**, tạo ra thử thách khổng lồ cho nhóm thuật toán ở Nhóm 4 (Tức là thuật toán AND-OR Search sẽ phải tính toán cực kỳ phức tạp để leo được lên bục). Chúc bạn may mắn!
