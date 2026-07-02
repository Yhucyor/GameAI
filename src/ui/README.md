# README - Phân Hệ Giao Diện (UI)

Thư mục `ui` chứa toàn bộ các file chịu trách nhiệm xử lý đồ họa, âm thanh và hiển thị thông tin ra màn hình cho người chơi. Bằng cách sử dụng thư viện `pygame`, đây chính là phần "nhìn" và "nghe" của tựa game Tom & Jerry AI.

## 📂 Danh sách các file và Chức năng

1. **`renderer.py` (Trái tim đồ họa của Game)**
   - **Chức năng:** Là file lớn nhất và quan trọng nhất, chịu trách nhiệm vẽ toàn bộ không gian trò chơi (bản đồ, tường, Tom, Jerry, Phô mai, đường đi của AI). Nó xử lý việc tính toán kích thước ô (cell), tải hình ảnh đồ họa (assets) từ ổ cứng, và làm mới màn hình sau mỗi khung hình (frame).
   
2. **`visualizer.py` (Chuyên gia Diễn hoạt AI)**
   - **Chức năng:** Được tách biệt khỏi `renderer` chung, file này chuyên lo việc tạo hiệu ứng "quay chậm" (animation) khi thuật toán AI đang dò đường. Nhờ nó mà bạn thấy được sự lan tỏa của các ô màu xanh trên bản đồ (khi AI đang quét) và vẽ biểu đồ/thống kê thông tin của thuật toán (như thời gian chạy, số node đã mở rộng) lên bảng thông tin.

3. **`menu_renderer.py` (Giao diện Menu ngoài Game)**
   - **Chức năng:** Quản lý việc vẽ các màn hình tĩnh trước khi vào game thực tế, như Màn hình chính (Main Menu), Màn hình chọn Màn chơi (Map Select). Nó định nghĩa các font chữ, vẽ nút bấm và hình nền.

4. **`sound_manager.py` (Quản lý Âm thanh)**
   - **Chức năng:** Áp dụng mẫu thiết kế Singleton (chỉ khởi tạo 1 lần duy nhất) để quản lý nhạc nền (BGM) và hiệu ứng âm thanh (SFX - tiếng bước chân, tiếng ăn phô mai, tiếng báo lỗi). Đảm bảo game không bị lỗi (crash) kể cả khi máy tính của bạn bị thiếu driver âm thanh.

---

## 🎓 Lộ trình học tập & Khám phá code UI (Dành cho bạn)

Nếu bạn muốn học cách code giao diện game bằng `pygame` thông qua dự án này, hãy mở và đọc code theo thứ tự từ dễ đến khó như sau:

### 📍 Bước 1: Hiểu cách phát ra âm thanh (`sound_manager.py`)
- **Tại sao học trước?** Đây là file ngắn nhất, logic độc lập nhất và ít phụ thuộc vào các file khác.
- **Nhiệm vụ của bạn:**
  1. Mở file và tìm hiểu mẫu thiết kế **Singleton** (hàm `get_instance`). Tại sao quản lý âm thanh lại cần Singleton? *(Gợi ý: để không bị phát đè nhiều bài nhạc cùng lúc ở các màn hình khác nhau).*
  2. Xem cách nó dùng khối `try...except` ở hàm `__init__` để bảo vệ game khỏi lỗi crash phần cứng âm thanh.
  3. Tìm hiểu cách nó dùng bộ từ điển (dictionary) `self.sfx` để tải và lưu trữ âm thanh vào RAM.

### 📍 Bước 2: Hiểu cách vẽ các giao diện tĩnh (`menu_renderer.py`)
- **Tại sao học thứ 2?** Nó giúp bạn làm quen với các khái niệm sơ đẳng nhất của `pygame` mà không bị rối bởi logic game.
- **Nhiệm vụ của bạn:**
  1. Tìm hiểu cách nó nạp font chữ để viết chữ lên màn hình (`pygame.font.SysFont`).
  2. Xem cách nó tạo ra hình nền dự phòng (`fallback_bg`) bằng code để tô màu khi không tìm thấy file ảnh nền thực tế (hàm `_load_assets`).

### 📍 Bước 3: Đào sâu vào Cốt lõi Đồ họa của Game (`renderer.py`)
- **Tại sao học thứ 3?** Đây là kỹ năng cốt lõi để làm game 2D dạng lưới (Tile-based game).
- **Nhiệm vụ của bạn:**
  1. Đọc hàm `__init__` để hiểu cách tính toán kích thước ô vuông (`cell_size`) toán học sao cho bản đồ luôn tự co giãn (scale) vừa khít với không gian cửa sổ 800x600.
  2. Đọc các hàm `load_level_assets`, `load_tile_grid_from_map` để hiểu cách game biến ma trận các con số (0 là đường, 1 là tường...) thành hình ảnh Tường, Nền cỏ thực tế.
  3. Đọc hàm `draw_entities` để xem cách hình ảnh Tom và Jerry được chèn lên đúng tọa độ pixel của chúng.

### 📍 Bước 4: Tạo hiệu ứng & Animation cao cấp (`visualizer.py`)
- **Tại sao học cuối cùng?** Đây là phần nâng cao nhất, kết hợp giữa đồ họa và logic mô phỏng thuật toán AI.
- **Nhiệm vụ của bạn:**
  1. Xem hàm `animate_search`. Hãy để ý cách nó dùng một bộ đếm `current_idx` kết hợp với mảng `visited_log` để làm chậm quá trình của thuật toán, tạo ra cảm giác lan tỏa từ từ trên màn hình.
  2. Hiểu cách nó dùng vòng lặp `while is_running:` bên trong hàm để "chiếm quyền" điều khiển màn hình, ép người dùng phải xem xong hoạt ảnh AI dò đường rồi mới trả lại quyền điều khiển cho game chính tiếp tục vòng lặp.
