# 🗺️ Lộ Trình Học & Luồng Hoạt Động (GameAI Project)

Tài liệu này cung cấp một lộ trình học tập từng bước giúp bạn khám phá mã nguồn của dự án Tom & Jerry AI mà không bị ngợp. Đồng thời, nó giải thích luồng dữ liệu (Data Flow) khi một thuật toán được chạy để bạn biết các file giao tiếp với nhau như thế nào.

---

## 🛤️ PHẦN 1: LỘ TRÌNH ĐỌC HIỂU CODE (Từ Dễ Đến Khó)

Hãy mở các file theo đúng thứ tự dưới đây để học từ nền tảng lên đỉnh cao:

### 🟢 Giai đoạn 1: Những viên gạch cơ bản (Nền tảng)
Đừng đọc code thuật toán ngay! Hãy hiểu cách thế giới game được định nghĩa:
1. **`src/core/action.py`**: Bắt đầu bằng file dễ nhất. Xem định nghĩa 5 nút bấm cơ bản (Lên, Xuống, Trái, Phải, Đứng yên).
2. **`src/core/environment.py`**: Đọc để hiểu cách tọa độ thay đổi khi di chuyển, mô hình "trơn trượt" (wind model) và cách hệ thống tính toán "tầm nhìn" (viên kim cương).
3. **`src/core/game_state.py`**: Đây là bức ảnh chụp "hiện trường". Đọc để biết game lưu vị trí Jerry, máu (HP), tọa độ Phô mai, mảng Tường... như thế nào. (Lưu ý: GameState là bất biến, không bao giờ sửa trực tiếp).

### 🟡 Giai đoạn 2: Bộ máy Thế giới (Vật lý & Kẻ địch)
4. **`src/core/boss_logic.py`**: Xem cách Boss (hoặc Tom) truy tìm vết chân của Jerry để rượt theo.
5. **`src/core/game_engine.py`**: (Đã có file GAME_ENGINE.md giải thích). Đọc để hiểu trái tim của game: Quản lý trọng lực, kiểm tra va chạm, trừ máu khi đạp bẫy gai.

### 🟠 Giai đoạn 3: Hệ thống Tổ chức & Chấm điểm
6. **`src/core/ai_evaluator.py`**: Đọc để hiểu cách hệ thống "Nhốt" AI của bạn vào đấu trường, bấm giờ đo tốc độ suy nghĩ, lấy mảng đường đi và chấm điểm (thành công/thất bại).
7. **`src/core/app_controller.py`**: Đọc lướt qua. Đây là cầu nối trung gian, nhận tín hiệu khi bạn click chuột trên Giao diện Đồ họa (UI) và ra lệnh cho `ai_evaluator` làm việc.

### 🔴 Giai đoạn 4: Viết Thuật Toán (Thực Hành)
8. Thư mục **`src/agents/algorithms/`**: Nơi này chứa các nhóm thuật toán (Uninformed Search, Informed Search, Adversarial Search...). Đây là sân chơi của bạn. Hãy mở các file như `bfs_agent.py`, `a_star_agent.py` để học cách lấy `GameState` và trả về một đường đi hoàn chỉnh.

---

## 🔄 PHẦN 2: LUỒNG HOẠT ĐỘNG (Data Flow)

Để hiểu các file này "nói chuyện" với nhau như thế nào, hãy xem kịch bản sau: **"Điều gì xảy ra khi bạn bấm nút [PLAY] thuật toán A* trên màn hình?"**

1. **Người dùng (UI):** Bạn click nút PLAY trên màn hình.
2. **👉 `app_controller.py`**: Nhận được sự kiện click. Nó lấy tên thuật toán (VD: `"a_star"`) và trạng thái bản đồ hiện tại (`GameState`).
3. **👉 `ai_evaluator.py` (Hàm `run`)**: Controller ném thông tin cho Evaluator. Evaluator khởi tạo một bộ đếm giờ (Timer) và tải code của thuật toán `A*` lên.
4. **👉 `a_star_agent.py` (Code AI của bạn)**: Thuật toán A* nhận được `GameState`. Nó bắt đầu suy nghĩ.
   - Nó dùng `environment.py` để lấy các đỉnh kề (các ô xung quanh).
   - Nó đánh giá chi phí (cost) để tìm đường tối ưu nhất.
   - Nó lập ra một mảng lộ trình (Ví dụ: `[Lên, Lên, Trái, Lên]`).
5. **👉 `ai_evaluator.py`**: Lấy được kết quả mảng lộ trình từ A*. Nó dừng đồng hồ bấm giờ, gộp Thời gian + Số bước đi + Trạng thái chiến thắng vào một tấm bằng khen mang tên `SearchResult`.
6. **👉 `app_controller.py`**: Nhận lại tấm bằng khen. Nó ra lệnh cho Giao diện UI: *"Hê, AI vẽ xong đường rồi, hiển thị nó lên màn hình đi!"*.
7. **Người dùng (UI):** Bạn thấy các ô gạch màu Xanh (đường đi) và Vàng (số ô đã quét) hiện lên thật đẹp mắt.

*(Lưu ý: Xuyên suốt luồng này, `game_engine.py` đóng vai trò là thư viện tra cứu vật lý cho AI, đảm bảo AI không lập ra một lộ trình đâm xuyên qua tường).*
