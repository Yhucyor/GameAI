# Tài liệu Kiến trúc: Trái tim Vật lý `game_engine.py`

File `src/core/game_engine.py` (Động cơ Game) là bộ phận cốt lõi của toàn bộ dự án Tom & Jerry AI. Nếu `ai_evaluator` là "Ban giám khảo chấm điểm", thì `game_engine` chính là **"Thế giới thực tế"**, nơi quy định các định luật vật lý (trọng lực, va chạm, đi xuyên tường) và điều khiển trí thông minh của hệ thống quái vật.

## 🏗️ 1. Hệ thống Khởi tạo Thế giới (World Builder)

Khi một màn chơi (Level) bắt đầu, hàm `load_level()` đóng vai trò đọc file thiết kế (JSON) và xây dựng lại thế giới thực:

- **Thu thập Tọa độ (`_first_entity`, `_entity_pos`)**: Rà soát bản đồ để lưu tọa độ xuất phát của Jerry và Miếng Phô mai.
- **Xây Tường (`_visible_tiles`)**: Duyệt qua ma trận bản đồ. Những ô có thuộc tính `walkable == False` sẽ được đưa vào tập hợp `walls`. Đồng thời, lưu điểm trừ thể lực (cost) của từng ô vào mảng `costs`.
- **Sương mù chiến tranh (`_load_fog_cells`)**: Ở chế độ khuất tầm nhìn, quét các vùng đánh dấu `fog_of_war` và tạo ranh giới sương mù.
- **Đóng gói `GameState`**: Tổng hợp dữ liệu (Máu Jerry, danh sách quái vật, vị trí tường...) vào một đối tượng bất biến (immutable) `GameState`. Từ thời điểm này, mọi sự thay đổi trong game đều trả về một phiên bản `GameState` mới.

---

## 💓 2. Nhịp đập Trái tim (Hàm `step()`)

Hàm `step(action)` là cổng giao tiếp duy nhất giữa bên ngoài (Người chơi/AI) và Động cơ Game. Gọi hàm này 1 lần tương đương với thời gian trong game trôi qua 1 lượt (Turn). Trình tự 1 nhịp đập diễn ra nghiêm ngặt như sau:

1. **Kiểm tra Sinh-Tử**: Đã thắng (ăn phô mai) hoặc thua (hết máu) chưa? Nếu có, ngắt game.
2. **Kiểm tra Gió & Choáng (`_effective_action`)**: 
   - Nếu Jerry bị choáng (`jerry_stunned_turns > 0`), hành động bị ép thành `Action.STAY` và giảm 1 lượt bị choáng.
   - Nếu có cơ chế gió thổi (`wind_chance`), tung xúc xắc để xem thao tác của Jerry có bị trượt và ép thành đứng yên hay không.
3. **Di chuyển Jerry**: Kích hoạt Hệ thống Vật Lý (Grid hoặc Platformer) để dời vị trí của Jerry.
4. **Phạt Đạp Bẫy (`_apply_trap_damage`)**: Nếu vị trí mới có mức độ bùn lầy/bẫy gai quá nặng (`cost >= 3.0`), Jerry bị trừ 1 HP.
5. **Xét Va chạm Địch (`_handle_jerry_enemy_collision`)**: Nếu Jerry chạm trán quái vật, trừ 1 HP và bị choáng (stun) 2 lượt.
6. **Kẻ địch rượt theo (`_move_enemies`)**: Các quái vật (Tom, Spike, Boss) thực hiện nước đi của chúng.
7. **Trả kết quả**: Cập nhật lại vũ trụ (`Turn + 1`) và gửi trạng thái mới cho Giao diện vẽ lên màn hình.

---

## 🪐 3. Hệ thống Vật lý học (Physics Engine)

Engine này hỗ trợ cùng lúc 2 vũ trụ vật lý độc lập:

### Vũ trụ Top-down Grid (`_step_grid`)
- Dành cho game nhìn từ trên xuống (Pacman-style).
- Jerry tự do đi lên, xuống, trái, phải trên mặt phẳng ngang.
- Hàm chỉ đơn giản tính tọa độ mới và kiểm tra xem có bị vướng tường không. Trọng lực không tồn tại.

### Vũ trụ Platformer 2D (`_step_platformer`)
- Dành cho màn chơi nhảy nhót có trọng lực (Mario-style).
- Tọa độ Ngang (`horizontal`) và Dọc (`velocity_y`) được xử lý tách rời hoàn toàn.
- Khi bấm phím NHẢY (`Action.JUMP`), vận tốc rơi bị giật ngược lên (`velocity_y = -3`), khiến Jerry vọt lên.
- Mỗi lượt trôi qua, **Gia tốc Trọng Trường** kéo vận tốc này xuống (`velocity_y += 1`). Jerry sẽ bay chậm dần, dừng lại và rơi xuống đất.
- Các hàm phụ trợ `_apply_vertical_motion` tính toán chính xác từng pixel rơi để đảm bảo Jerry đáp đất an toàn mà không xuyên qua mặt sàn.

---

## ⚔️ 4. Trí tuệ Nhân tạo của Kẻ địch (Combat & AI)

Hệ thống quản lý các chướng ngại vật cản đường Jerry:

- **Kích thước Quái vật (`_enemy_footprint`)**: Nhóm quái vật khổng lồ `TWO_BY_TWO_TYPES` (Tom, Spike) chiếm đến 4 ô trên bản đồ (2x2). Hàm này tạo ra một "hitbox" 4 ô; Jerry chỉ cần quẹt mép vào 1 trong 4 ô này là sẽ lĩnh đòn.
- **Quy trình Di chuyển (`_move_enemies`)**:
   - Lọc bỏ quái đã chết (`hp <= 0`).
   - Yêu cầu các con quái tính toán bước đi tiếp theo.
   - Kẻ địch di chuyển xong, hệ thống kiểm tra va chạm lần 2 (Đề phòng quái nhào tới cắn Jerry).
- **Luật Di Chuyển (`_next_enemy_position`)**:
  - **Chó Spike (`spike`)**: Tuân thủ tuyệt đối lịch trình tuần tra (`spike_patrol_path`) được vẽ sẵn. Phép chia lấy dư được sử dụng để tạo vòng lặp tuần hoàn vô tận.
  - **Kẻ thù bám đuôi (`CHASER_TYPES`)**: Tom và Boss sẽ gọi module trí tuệ `BossLogic.move()` để đánh hơi và truy sát Jerry một cách thông minh.
