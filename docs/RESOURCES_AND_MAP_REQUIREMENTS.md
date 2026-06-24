# TÀI NGUYÊN & THIẾT KẾ BẢN ĐỒ (RESOURCES & MAP DESIGN REQUIREMENTS)
*Tài liệu này tổng hợp và thay thế cho 3 file cũ: `ASSESTS_REQUIREMENTS.md`, `MAP_DESIGN_REQUIREMENTS.md`, và `SOUND_RESOURCES.md`. Nội dung đã được cập nhật để khớp hoàn toàn với kiến trúc Dual-Mode và 6 Levels mới.*

---

## 1. KIẾN TRÚC BẢN ĐỒ (MAP DESIGN & JSON STRUCTURE)

Hệ thống Map Loader sử dụng định dạng JSON, được thiết kế tĩnh để tách biệt hoàn toàn với `GameState`. Dưới đây là cách điều chỉnh map JSON để phục vụ cho 6 màn chơi với cơ chế vật lý đặc thù.

### 1.1. Cấu trúc JSON Cốt Lõi
Mọi file `level_*.json` (từ 1 đến 6) đều phải có chung format cơ bản:
*   `map_info`: Tên, kích thước, và loại thuật toán (ví dụ: `local_search`, `csp`).
*   `tilesets`: Bảng tra cứu ô địa hình và chi phí (VD: sàn nhà `cost=1`, thảm `cost=2`, tường `cost=-1`).
*   `layers`: Chứa mảng 2D (grid) đại diện cho địa hình.
*   `entities`: Khai báo vị trí bắt đầu của các thực thể (`jerry`, `tom`, `spike`, `vacuum_boss`, `cheese`, `door`).
*   `zones` & `environment_params`: Dùng để khai báo vùng đặc biệt (vùng sương mù, đường đi tuần tra của Spike, v.v).

### 1.2. Biến thể Map cho 6 Level
*   **Level 1 & 2 (Top-down tĩnh):** Map ma trận chuẩn. `tilesets` định nghĩa các bề mặt có `cost` khác nhau để test BFS và A*.
*   **Level 3 (Ống khói - Piano Tiles):** Bản thân file JSON cấu trúc là một grid dài theo chiều dọc (ví dụ: `width=10`, `height=30`). Thuộc tính `environment_params` sẽ chứa biến `"scrolling_speed": 1`, báo cho `GameEngine` biết sau mỗi turn phải tịnh tiến view xuống dưới.
*   **Level 4 (Nóc nhà - Platformer Đa Tầng):** File JSON cấu trúc ngang. `environment_params` chứa biến `"gravity": true` và `"wind_chance": 0.3`. Đặc biệt KHÔNG CÓ vực thẳm Game Over (để hỗ trợ thuật toán No Observation đi dò dẫm đập tường tìm tọa độ). Các entity có thể định nghĩa thêm loại `jump_pad`. Mảng `zones` sẽ khoanh vùng các khu vực có `"fog_of_war"` để che khuất tầm nhìn (Partial Observable).
*   **Level 5 (Sân vườn - CSP):** Trong `zones`, cần định nghĩa một mảng `"spike_patrol_path": [(x1,y1), (x2,y2)...]` để làm Constraint cho thuật toán.
*   **Level 6 (Nhà kho - Adversarial):** Entity `vacuum_boss` xuất hiện. Map là đấu trường mở có các chướng ngại vật rải rác.

---

## 2. YÊU CẦU VỀ HÌNH ẢNH (ASSETS & SPRITES)

Tất cả ảnh tĩnh/sprite đặt trong `assets/`. Hệ thống Engine sử dụng Pygame sẽ tự động scale kích thước cho phù hợp với Grid, tuy nhiên hãy duy trì chuẩn Pixel Art.

### 2.1. Ảnh Nền & Menu (Backgrounds)
*Bắt buộc phải scale lên độ phân giải chuẩn của cửa sổ (ví dụ: `800x600` px) bằng thuật toán Nearest Neighbor để giữ độ sắc nét của Pixel Art.*
*   `main_menu_bg.png`: Hình nền tĩnh cho Menu chính.
*   `map_select_bg.png`: Hình nền cho menu chọn màn.
*   `map_preview_1.png` đến `map_preview_6.png`: Ảnh thumbnail thu nhỏ (khuyên dùng `180x90` px) đại diện cho 6 Level.

### 2.2. Sprites & Entities
Bao gồm các file ảnh động (hoặc tĩnh) nằm trong thư mục con tương ứng, có nền trong suốt (`.png`):
*   `assets/characters/jerry/`: Chứa các trạng thái (Standing, Running, Hurt, Stunned). Cần thêm sprite Jerry đang JUMP cho Level 4.
*   `assets/characters/tom/`, `assets/characters/spike/`, `assets/characters/vacuum/`: Các sprite tương tự. Có thể thêm ảnh Boss bốc khói/hư hỏng.
*   **Quy chuẩn đặt tên:** `[TênNhânVật]_[TrạngThái]_[KhungHình].png` (VD: `Jerry_Jump_1.png`).

### 2.3. Lớp Phủ Hệ Thống (UI Overlays)
*   **Fog of War:** Một file `.png` bán trong suốt màu xám đen, hoặc được code vẽ bằng Pygame Surface để tạo sương mù cho Level 4.
*   **HP Bar:** Biểu tượng trái tim đỏ (Jerry) và khiên/giáp (Boss) dạng Pixel Art.

---

## 3. YÊU CẦU VỀ ÂM THANH (SOUNDS & BGM)

Tất cả âm thanh đặt trong `assets/sounds/`.
*Lưu ý: Hiệu ứng ngắn (SFX) bắt buộc dùng định dạng `.wav` để tránh delay. Nhạc nền (BGM) dùng `.mp3` hoặc `.ogg` để giảm dung lượng.*

### 3.1. Hiệu ứng (SFX) - Định dạng `.wav`
*   `scan.wav`: Tiếng bíp (sonar) nhịp độ cao, phát khi AI đang quét mở rộng Node.
*   `success.wav`: Tiếng reo hò/Chime khi qua màn.
*   `fail.wav`: Tiếng buồn bã (Sad trombone) khi thua hoặc không tìm ra đường.
*   **Bổ sung cho Combat/Physics:** 
    *   `hit.wav`: Tiếng va chạm, kêu "ouch" khi bị trừ máu.
    *   `jump.wav`: Tiếng búng nhảy (Mario style) cho Level 4.
    *   `enemy_alert.wav`: Tiếng chó sủa hoặc mèo kêu khi phát hiện Jerry.

### 3.2. Nhạc nền (BGM) - Định dạng `.mp3`
*   `bgm_menu.mp3`: Nhạc chờ chậm rãi, bí ẩn ở Main Menu.
*   `bgm_chase.mp3`: Nhạc dồn dập, hài hước (style Tom & Jerry) dùng khi chơi.
*   *Gợi ý nguồn tải nhạc miễn phí:* Incompetech Royalty-Free Music, Pixabay Music (tìm từ khóa: retro 8-bit, cartoon chase). Tiếng SFX có thể tải từ bộ Kenney Digital Audio.
