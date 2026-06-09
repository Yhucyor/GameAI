# Tổng quan dự án: Tom & Jerry - AI Escape

## 1. Giới thiệu dự án
**Tom & Jerry: AI Escape** là một dự án trò chơi mô phỏng ứng dụng Trí tuệ Nhân tạo (AI) trong việc giải quyết bài toán tìm đường (Pathfinding). Game được phát triển bằng Python (sử dụng thư viện `pygame-ce`), kết hợp giữa trải nghiệm điều khiển thủ công và việc quan sát trực quan cách các Agent (tác tử AI) suy nghĩ để tìm ra đường đi tối ưu nhất cho Jerry trốn thoát khỏi Tom và ăn được Phô Mai.

## 2. Tiến độ hiện tại (Những gì đã hoàn thành)
- **Kiến trúc hệ thống (Core Engine):** Đã xây dựng hoàn chỉnh Game Engine, hệ thống quản lý trạng thái trò chơi (`GameState`), vòng lặp game ổn định, và cơ chế load bản đồ linh hoạt từ các file JSON.
- **Hệ thống Giao diện (UI/UX):** 
  - Đã thiết kế hoàn thiện giao diện Main Menu mang phong cách hiện đại "Synthwave / Cyberpunk" với sàn lưới 3D chuyển động, các nút bấm hình bình hành nghiêng phong cách Esports và hệ màu Neon bắt mắt.
  - Tích hợp thành công hệ thống hiệu ứng âm thanh (âm thanh quét AI, nhạc thắng/thua).
  - Hoàn thiện Overlay Panel hiển thị chi tiết các thông số theo thời gian thực (tên thuật toán đang chạy, số ô đã quét, độ dài đường đi, trạng thái hoạt động) trong chế độ AI.
- **Hệ thống cấu trúc File:** Đã cấu trúc lại dự án chuẩn chỉnh. Thư mục `maps` đã được chuyển vào trong `src/` để đồng bộ code. 
- **Tích hợp Thuật toán AI:** Hệ thống đã được lập trình sẵn và tích hợp thành công 6 thuật toán tìm kiếm AI vào các Agent cụ thể.

## 3. Các màn chơi (Maps) đã xây dựng
Dự án hiện có **3 màn chơi chính**, được chia thành các mức độ phức tạp và áp dụng các nhóm thuật toán phân tích khác nhau:
- **Level 1 (Bản đồ: Nhà Bếp):** Mức độ Thấp. Trọng tâm sử dụng các thuật toán Tìm kiếm mù. (File: `src/maps/level_1.json`)
- **Level 2 (Bản đồ: Phòng Khách):** Mức độ Vừa. Trọng tâm sử dụng các thuật toán Tìm kiếm mù. (File: `src/maps/level_2.json`)
- **Level 3 (Bản đồ: Ống Khói / Mái Nhà):** Mức độ Cao. Bản đồ phức tạp hơn, có thể có cổng dịch chuyển. Trọng tâm sử dụng các thuật toán Tìm kiếm cục bộ (Local Search). (File: `src/maps/level_3.json`)

## 4. Logic Trò chơi & Cách chơi
### Mục tiêu:
Người chơi (hoặc Agent) điều khiển Jerry tìm đường đi tới vị trí của Miếng Phô Mai (hoặc Cánh Cửa thoát hiểm) một cách an toàn mà không đi xuyên qua tường và cố gắng thoát khỏi mọi rủi ro.

### Điều khiển & Luồng Game:
1. **Khởi động:** Game mặc định luôn bắt đầu ở chế độ **Chơi thủ công (Manual)** sau khi người chơi chọn Map và nhấn nút "BẮT ĐẦU CHƠI" từ Menu chính.
2. **Chơi thủ công:** 
   - Người chơi tự giải đố bằng cách sử dụng các **Phím Mũi Tên (Up, Down, Left, Right)** để di chuyển Jerry trên lưới đồ họa.
   - Nhấn **ESC** để bỏ cuộc và quay lại Menu chính bất kỳ lúc nào.
3. **Kích hoạt Agent AI (Trợ giúp tối ưu):**
   - Nếu bị bí đường hoặc muốn xem AI xử lý, người chơi có thể nhấn phím **F3** bất cứ lúc nào trong ván chơi.
   - Khi đó, chế độ chơi thủ công sẽ dừng lại, Jerry sẽ nhường quyền kiểm soát toàn bộ cho Trí tuệ Nhân tạo.

## 5. Agent trong game suy nghĩ như thế nào?
Cơ chế hoạt động của các AI Agent được lập trình để tự động hóa và chọn lọc rất thông minh:

1. **Phân loại Nhóm thuật toán theo Level:** 
   - Với Level 1 và 2, Agent hiểu rằng bài toán thuộc dạng không gian trạng thái cơ bản, nên sẽ chuẩn bị các thuật toán **Tìm kiếm mù (Blind Search)**: `BFS` (Breadth-First Search), `DFS` (Depth-First Search), `UCS` (Uniform Cost Search).
   - Với Level 3, do không gian phức tạp hơn, Agent sẽ chuẩn bị các thuật toán tối ưu **Tìm kiếm cục bộ (Local Search)**: `Hill Climbing`, `Simulated Annealing`, `Local Beam Search`.

2. **Quá trình Đánh giá nội bộ (Tự suy nghĩ):** 
   - Ngay khi người chơi nhấn `F3`, Agent KHÔNG nhắm mắt chạy đại một thuật toán mặc định.
   - Thay vào đó, nó sẽ chạy mô phỏng ngầm (chạy nháp không hiển thị) **tất cả 3 thuật toán** tương ứng của màn chơi đó để tìm giải pháp từ vị trí hiện tại của Jerry.
   - Sau đó, Agent sẽ đem kết quả ra so sánh. Nó sẽ chấm điểm dựa trên khả năng tìm tới đích và **độ dài đường đi (đường nào ngắn nhất sẽ thắng)**.

3. **Mô phỏng Trực quan (Visualization cho người xem):**
   - Sau khi quyết định được **thuật toán tối ưu nhất**, màn hình game sẽ bắt đầu minh họa lại quá trình suy nghĩ của thuật toán đó.
   - Các ô đồ thị xám sẽ lan rộng ra (thể hiện vùng không gian mà thuật toán vừa quét), kèm theo hiệu ứng âm thanh sonar.
   - Bạn có thể dùng phím `Up/Down` để tăng giảm tốc độ suy nghĩ, hoặc phím `Space` để xem luôn kết quả.
   - Cuối cùng, đường đi xuất sắc nhất sẽ được tô sáng bằng dải màu Neon, và Jerry sẽ dựa vào đó để trốn thoát thành công!
