# 📘 TOM & JERRY: AI ESCAPE - MASTER DOCUMENTATION
*Tài liệu này là phiên bản tổng hợp toàn diện nhất, thay thế cho các file `SUMMARIZE.md`, `ARCHITECTURE.md` và `NEW_IMPLEMENTATION.md` cũ.*

---

## 1. TỔNG QUAN DỰ ÁN
**Tom & Jerry: AI Escape** là một dự án ứng dụng Trí tuệ Nhân tạo (AI) vào việc giải quyết bài toán tìm đường và tối ưu hóa thông qua các môi trường trò chơi đa dạng. 
Thay vì chỉ giải một bài toán Mê cung (Maze) đơn điệu, dự án chia làm **6 cấp độ (Levels)** đại diện cho **6 nhóm thuật toán AI** khác nhau trong giáo trình, mỗi cấp độ có một cơ chế vật lý (Physics) và luật chơi riêng biệt để phản ánh đúng bản chất của nhóm thuật toán đó.

---

## 2. KIẾN TRÚC HỆ THỐNG (DUAL-MODE ARCHITECTURE)
Hệ thống được thiết kế theo chuẩn **MVC (Model - View - Controller)** kết hợp với chiến lược **Kiến trúc Kép (Dual-Mode)** nhằm phục vụ cả hai mục đích: Trình diễn (Demo) và Làm báo cáo học thuật (Report).

### 2.1. Cấu trúc MVC Core
*   **Model (`GameState`, `GameEngine`):**
    *   `GameState`: Là một Data Class bất biến (frozen). Quản lý lưới bản đồ, tọa độ Jerry/Phô mai/Kẻ thù, trạng thái HP, và Mảng sương mù. Mọi thay đổi đều sinh ra một State mới.
    *   `GameEngine`: Quản lý luồng thời gian theo lượt (Turn-based). Vận hành logic chiến đấu, trừ máu, vật lý rơi tự do, và di chuyển tịnh tiến của màn hình.
*   **View (`Renderer`, `Visualizer`):**
    *   Vẽ giao diện Pixel Art, thanh máu, sương mù.
    *   Chịu trách nhiệm hiển thị animation loang màu khi AI duyệt đồ thị, hiển thị các thống kê (Stats Panel) theo thời gian thực.
*   **Controller (`AppController`, `AIEvaluator`):**
    *   Điều phối trạng thái menu.
    *   `AIEvaluator` nhận lệnh gọi AI, khởi chạy các Agent tương ứng với level, chấm điểm thuật toán và gửi dữ liệu cho View vẽ.

### 2.2. Chiến lược Dual-Mode
1.  **Campaign Mode (Chế độ Chơi/Demo):** Mở giao diện Pygame, đi qua 6 màn chơi với hiệu ứng vật lý, hoạt ảnh. Dành để show ứng dụng thực tế của AI.
2.  **Benchmark Mode (Chế độ Báo cáo):** Một script chạy ngầm `BenchmarkEvaluator` không cần UI. Nạp 1 bản đồ tiêu chuẩn, chạy thử 18 thuật toán và xuất ra file `report_data.csv` (chứa các cột: Tên thuật toán, Số ô duyệt, Thời gian chạy, Độ dài đường). Dữ liệu này dùng để vẽ biểu đồ so sánh cho **Chương 3 và Chương 4** trong file `report.docx`.

---

## 3. THIẾT KẾ 6 MÀN CHƠI VÀ CƠ CHẾ VẬT LÝ

| Level | Tên Màn Chơi | Nhóm Thuật Toán | Cơ Chế Vật Lý Đặc Biệt (Physics Mechanics) |
| :--- | :--- | :--- | :--- |
| **1** | Nhà Bếp | Uninformed Search | Grid tĩnh cơ bản. Tường và đường đi tiêu chuẩn. |
| **2** | Phòng Khách | Informed Search | Grid tĩnh. Thêm các ô có chi phí di chuyển (Cost) khác nhau (như thảm, vũng nước). |
| **3** | Ống Khói | Local Search | **Scrolling (Piano Tiles):** Màn hình liên tục trôi xuống sau mỗi lượt. Jerry bị ép phải liên tục tiến lên. Giải quyết bằng Local Search để tìm đường tối ưu cục bộ. |
| **4** | Nóc Nhà | Complex Environments | **Platformer Đa Tầng (Multi-tier Roof):** Có lực hấp dẫn (Gravity), hành động `JUMP`. Cố tình thiết kế KHÔNG CÓ vực thẳm chết người mà có các bức tường cao chặn lại. Điều này giúp thuật toán mù (No Observation) có thể đi lùi đập vào tường để định vị bản thân. Map phủ sương mù (Partially Observable). Gió thổi ngẫu nhiên (AND-OR Search). |
| **5** | Sân Vườn | CSP (Constraint) | **Stealth/Patrol:** Grid tĩnh nhưng có chó Spike đi tuần tra theo quỹ đạo. Jerry phải giải bài toán thỏa mãn ràng buộc thời gian thực để không bị bắt. |
| **6** | Nhà Kho | Adversarial Search | **Boss Fight:** Máy hút bụi di chuyển ngẫu nhiên và truy đuổi. Dùng Minimax / Expectimax để lên kế hoạch né tránh và dụ boss vào bẫy. |

---

## 4. CƠ CHẾ COMBAT VÀ TURN-BASED MỚI

Để phù hợp với các Level từ 4-6, hệ thống được nâng cấp luật chơi:
*   **Hệ thống Máu (HP):** Jerry và các Kẻ thù đều có thanh HP. Khởi điểm Jerry có 3 HP.
*   **Turn-based Flow:** Mỗi hành động của Jerry (hoặc AI Agent) tính là 1 Turn. Khi Jerry đi xong -> Kẻ thù tự động thực hiện nước đi -> GameEngine kiểm tra va chạm.
*   **Trừ máu & Trạng thái:** Nếu Jerry va chạm kẻ thù, HP giảm 1. Nếu hết HP, Jerry bị trạng thái `stunned` (Bất động) và hồi lại 1 HP sau vài lượt chờ.

---

## 5. HƯỚNG DẪN QUY TRÌNH PHÁT TRIỂN TIẾP THEO

Tập trung hoàn thiện hệ thống Core Engine trước khi lắp thuật toán.
1.  **Cập nhật `GameState` & `GameEngine`:** Thêm biến HP, enemies, logic trừ máu và luồng turn-based.
2.  **Cài đặt Physics Level 3 & 4:** Viết hàm tịnh tiến Y cho màn ống khói, và hàm Gravity/Jump cho màn nóc nhà.
3.  **Hoàn thiện UI:** Vẽ thanh HP, cập nhật góc nhìn Camera side-scrolling, làm mờ sương mù.
4.  **Làm BenchmarkEvaluator:** Khung xuất file CSV để team lấy số liệu viết báo cáo.
5.  **Cài đặt Thuật toán:** Bắt đầu cài đặt 4 thuật toán trọng tâm (`partial_observable`, `and_or`, `no_observation`, `backtracking`). Các thuật toán Minimax, AC-3 sẽ làm sau.
