# Phân tích mô hình tác nhân PEAS (Tom & Jerry: AI Escape)

Tài liệu này phân tích tác nhân thông minh (Intelligent Agent) trong dự án **Tom & Jerry: AI Escape** dưới mô hình **PEAS** (Performance, Environment, Actuators, Sensors) và các đặc tính của môi trường.

---

## 1. Mô tả Tác nhân (Agent)
Trong dự án này, **Chuột Jerry** chính là tác nhân thông minh (Agent) cần tìm đường thoát thân. Mục tiêu của Jerry là tìm được con đường tối ưu để di chuyển đến vị trí của **Pho mát (Cheese)** trong một mê cung có chướng ngại vật (Tường) và có thể có sự xuất hiện của **Mèo Tom**.

---

## 2. Mô hình PEAS của Tác nhân

| Thành phần | Chi tiết phân tích trong dự án |
| :--- | :--- |
| **Performance**<br>*(Tiêu chí đánh giá)* | - **Đạt mục tiêu (Win):** Jerry di chuyển thành công đến vị trí của miếng Pho mát (`cheese_pos`).<br>- **Tối ưu hóa chi phí (Path Cost):** Tìm ra đường đi ngắn nhất (ít số bước đi nhất) hoặc có tổng chi phí di chuyển nhỏ nhất (khi các ô có chi phí khác nhau `costs` ở Chặng 2).<br>- **Hiệu năng tìm kiếm (Search Cost):** Số lượng ô mà thuật toán cần duyệt qua (`visited_log`) trước khi tìm thấy đường đi là ít nhất (tiết kiệm tài nguyên tính toán).<br>- **Độ an toàn (Lose Prevention):** Tránh việc di chuyển vào các ô tường (`walls`) hoặc vị trí của Mèo Tom (`tom_pos`).<br>- **Thời gian phản hồi:** Thời gian tính toán đường đi của thuật toán phải tối ưu (tính bằng mili-giây). |
| **Environment**<br>*(Môi trường hoạt động)* | - Bản đồ dạng **Lưới hai chiều (2D Grid)** có kích thước $N \times N$ (định nghĩa bởi `grid_size`).<br>- Môi trường chứa các ô trống, các bức tường chắn cố định (`walls`), vị trí xuất phát của tác nhân (`jerry_pos`), vị trí đích đến (`cheese_pos`), và vị trí mèo (`tom_pos`).<br>- Chi phí đi qua mỗi ô có thể là đồng nhất (= 1.0) hoặc khác nhau tùy theo cấu hình bản đồ (`costs`). |
| **Actuators**<br>*(Bộ phận thực thi / Hành động)* | - **Hành động di chuyển:** Di chuyển sang 4 ô kề cạnh (Lên, Xuống, Trái, Phải) hoặc Đứng yên thông qua các lệnh tương ứng trong lớp `Action` (`UP`, `DOWN`, `LEFT`, `RIGHT`, `STAY`).<br>- **Hệ thống điều khiển:** Động cơ game (Game Engine) cập nhật tọa độ mới của Jerry trên lưới dựa trên hành động được chọn. |
| **Sensors**<br>*(Bộ cảm biến / Thông tin nhận vào)* | - Tác nhân cảm nhận thế giới thông qua đối tượng **`GameState`**:<br>&nbsp;&nbsp;+ Vị trí hiện tại của mình: `jerry_pos`.<br>&nbsp;&nbsp;+ Vị trí đích đến: `cheese_pos`.<br>&nbsp;&nbsp;+ Vị trí của Mèo Tom: `tom_pos`.<br>&nbsp;&nbsp;+ Danh sách tọa độ các bức tường: `walls`.<br>&nbsp;&nbsp;+ Chi phí của từng ô: `costs`.<br>&nbsp;&nbsp;+ Kích thước ma trận: `grid_size`.<br>- **Cảm biến cục bộ:** Phương thức `get_neighbors(pos)` hoạt động như một cảm biến kiểm tra các ô xung quanh xem ô nào trống và hợp lệ để di chuyển. |

---

## 3. Đặc tính của Môi trường (Environment Characteristics)

Môi trường của dự án **Tom & Jerry: AI Escape** có các đặc tính cụ thể sau:

*   **Fully Observable (Quan sát được toàn phần):** 
    Tác nhân Jerry có thể truy cập đầy đủ thông tin về trạng thái của toàn bộ bản đồ từ `GameState` tại mỗi bước (biết vị trí của mình, pho mát, tất cả các bức tường và mèo Tom). Không có vùng thông tin nào bị che khuất.
*   **Deterministic (Xác định):** 
    Mỗi hành động di chuyển của Jerry (ví dụ: `Action.UP`) luôn dẫn đến một kết quả chắc chắn và duy nhất (Jerry dịch chuyển lên ô phía trên) mà không có yếu tố ngẫu nhiên hay bất ngờ xảy ra (không có xác suất trượt chân hay rẽ sai hướng).
*   **Static (Tĩnh):** 
    Trong quá trình Jerry thực hiện thuật toán tìm kiếm đường đi (offline planning), toàn bộ môi trường (vị trí của pho mát, các bức tường, và mèo Tom) hoàn toàn đứng yên, không thay đổi. Môi trường chỉ thay đổi khi Jerry thực sự thực hiện bước đi tiếp theo.
*   **Discrete (Rời rạc):** 
    Các vị trí trên bản đồ được biểu diễn dưới dạng tọa độ lưới số nguyên rời rạc $(row, col)$. Thời gian trò chơi cũng trôi qua theo từng lượt đi rời rạc (mỗi lượt Jerry thực hiện đúng 1 hành động). Các hành động và trạng thái cũng là một tập hợp hữu hạn, rời rạc.
*   **Single-agent (Đơn tác nhân):** 
    Trong giai đoạn lập đường đi của tác nhân Jerry bằng các thuật toán tìm kiếm (như BFS, DFS, UCS, A*, Local Search, v.v.), Jerry là tác nhân duy nhất hoạt động và đưa ra quyết định để tối ưu hóa mục tiêu của mình. Mèo Tom trong chặng này đóng vai trò như một chướng ngại vật tĩnh trên lưới chứ không chủ động di chuyển hay cạnh tranh trực tiếp trong thời gian thực.
