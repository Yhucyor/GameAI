# Tổng Quan Dự Án: Tom & Jerry - AI Escape

## 1. Giới Thiệu Dự Án
**Tom & Jerry: AI Escape** là một dự án trò chơi mô phỏng ứng dụng Trí tuệ Nhân tạo (AI) trong việc giải quyết bài toán tìm đường (Pathfinding). Game được phát triển bằng Python (sử dụng thư viện `pygame-ce`), kết hợp giữa trải nghiệm điều khiển thủ công và việc quan sát trực quan cách các Agent (tác tử AI) suy nghĩ để tìm ra đường đi tối ưu nhất cho Jerry trốn thoát khỏi Tom và ăn được Phô Mai.

## 2. Kiến Trúc Hệ Thống (Mới Nhất)
Dự án đã được tái cấu trúc hoàn toàn theo **chuẩn thiết kế MVC (Model - View - Controller)** kết hợp **Strategy Pattern**, đảm bảo Code Base cực kỳ sạch sẽ, dễ bảo trì và dễ chấm điểm:
- **Model (`GameEngine`, `GameState`):** Quản lý trạng thái, tọa độ, bản đồ và logic thắng/thua độc lập hoàn toàn với giao diện.
- **View (`MenuRenderer`, `Renderer`, `Visualizer`):** Đảm nhận vẽ giao diện Pixel Art, loang màu thuật toán và chạy vòng lặp animation để hiển thị thống kê (Stats Panel) mà không xử lý logic AI.
- **Controller (`AppController`):** Nhận lệnh từ người chơi, quản lý State Machine (`MAIN_MENU`, `MAP_SELECT`, `PLAYING`) và điều phối dữ liệu giữa Model và View.
- **Logic AI (`AIEvaluator`, `agents/`):** Tách biệt các thuật toán thành module độc lập (`BFSAgent`, `DFSAgent`...). `AIEvaluator` chịu trách nhiệm chấm điểm ngầm để tìm ra thuật toán tốt nhất.

## 3. Tiến Độ Hiện Tại & Thiết Kế Giao Diện
- **Thiết kế UI/UX:** Chuyển đổi thành công sang phong cách **Pixel Art** hoài cổ. Game sử dụng hệ thống Background tĩnh linh hoạt (có thể load từ `Assets/main_menu_bg.png` v.v., hoặc tự động fallback về nền cỏ xanh `GrassField.png` nếu thiếu ảnh).
- **Âm thanh (Audio):** Tích hợp hoàn chỉnh qua `SoundManager` (Singleton), cung cấp âm thanh lướt phím, âm thanh quét ô (Sonar) khi AI dò đường, và âm vang báo thắng/thua.
- **Thống Kê (Overlay Panel):** Hiển thị trực tiếp thông số (Tốc độ, Tên thuật toán, Số ô quét, Độ dài đường) trên màn hình khi AI hoạt động.

## 4. Các Màn Chơi (Maps) Hiện Tại
Hệ thống sử dụng ma trận JSON để load Map (đặt tại `src/maps/`).
- **Level 1 (Bản đồ: Nhà Bếp):** Mức độ Thấp. Trọng tâm sử dụng các thuật toán Tìm kiếm mù. 
- **Level 2 (Bản đồ: Phòng Khách):** Mức độ Vừa. Trọng tâm sử dụng các thuật toán Tìm kiếm mù. 
- **Level 3 (Bản đồ: Ống Khói / Mái Nhà):** Mức độ Cao. Phức tạp hơn, có thể có chi phí di chuyển hoặc cổng dịch chuyển. Trọng tâm sử dụng các thuật toán Tìm kiếm cục bộ (Local Search). 
- *(Các Level 4, 5, 6 đang hiển thị dạng "Locked" trên Menu chờ mở rộng).*

## 5. Logic Trò Chơi & Cách Chơi
### Mục Tiêu:
Người chơi (hoặc Agent) điều khiển Jerry tìm đường đi tới vị trí của Miếng Phô Mai (hoặc Cánh Cửa thoát hiểm) một cách an toàn mà không đi xuyên qua tường và cố gắng thoát khỏi mọi rủi ro.

### Điều Khiển & Luồng Game:
1. **Khởi động:** Game hiển thị Main Menu -> Chọn Map -> Bắt đầu chơi. Mặc định vào ván sẽ là chế độ **Chơi thủ công (Manual)**.
2. **Chơi thủ công:** 
   - Sử dụng các **Phím Mũi Tên (Up, Down, Left, Right)** để di chuyển Jerry trên lưới.
   - Nhấn **ESC** để bỏ cuộc và quay lại Menu chính bất kỳ lúc nào.
3. **Kích hoạt Agent AI (Trợ giúp tối ưu):**
   - Nếu bị bí đường hoặc muốn xem AI xử lý, nhấn phím **F3** bất cứ lúc nào trong ván chơi.
   - Chế độ thủ công dừng lại, AI sẽ tiếp quản và giải quyết bài toán.

## 6. Agent Trong Game Suy Nghĩ Như Thế Nào?
Cơ chế hoạt động của AI Agent được tự động hóa cực kỳ tinh vi thông qua `AIEvaluator`:

1. **Phân Loại Thuật Toán Theo Level:** 
   - Ván 1 và 2: Chuẩn bị thuật toán **Tìm kiếm mù (Blind Search)**: `BFS`, `DFS`, `UCS`.
   - Ván 3: Chuẩn bị thuật toán **Tìm kiếm cục bộ (Local Search)**: `Hill Climbing`, `Simulated Annealing`, `Local Beam Search`.

2. **Quá Trình Đánh Giá Ngầm (Tự Suy Nghĩ):** 
   - Khi bấm `F3`, Agent KHÔNG mù quáng chạy một thuật toán mặc định.
   - Nó gọi `AIEvaluator` chạy mô phỏng ngầm (không hiển thị) **tất cả 3 thuật toán** tương ứng trong RAM.
   - Nó chấm điểm kết quả dựa trên **sự thành công** (ăn được phô mai không) và **độ dài đường đi** (càng ngắn càng tốt).

3. **Mô Phỏng Trực Quan (Visualization):**
   - Sau khi quyết định thuật toán đỉnh nhất, `Visualizer` sẽ đảm nhận vẽ lại quá trình tư duy của AI.
   - Các ô đồ thị xám lan rộng (thể hiện vùng đã quét), kèm hiệu ứng âm thanh sonar nhịp nhàng.
   - Dùng phím **LÊN / XUỐNG** để tăng giảm tốc độ quét đồ họa, hoặc phím **SPACE** để xuất kết quả luôn.
   - Đường đi cuối cùng được vẽ tô sáng nổi bật, Jerry thoát thân thành công, và game phát nhạc chiến thắng!
