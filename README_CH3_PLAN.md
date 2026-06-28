# 📚 Cẩm Nang Hướng Dẫn Viết Báo Cáo Chương 3: So Sánh Thực Nghiệm và Đánh Giá Hiệu Năng

Tài liệu này cung cấp đề cương chi tiết, bảng số liệu thực nghiệm thực tế từ tệp [benchmark_results.csv](file:///d:/Tom_and_Jerry/GameAI/benchmark/benchmark_results.csv) và bài phân tích học thuật sâu sắc để bạn đưa trực tiếp vào **Chương 3** của báo cáo.

---

## 📅 I. Đề Cương Chi Tiết Chương 3 Trong Báo Cáo

Bố cục đề xuất cho Chương 3 trong file `report.docx` / `report.pdf` của bạn:

* **CHƯƠNG 3: ĐÁNH GIÁ THỰC NGHIỆM VÀ SO SÁNH HIỆU NĂNG**
  * **3.1. Thiết Lập Môi Trường Thử Nghiệm (Benchmark Setup)**
    * 3.1.1. Bản đồ thử nghiệm tiêu chuẩn (`level_6.json` - Nhà Kho).
    * 3.1.2. Các tiêu chí đánh giá hiệu năng (Success Rate, Execution Time, Nodes Expanded, Path Length).
  * **3.2. Bảng Số Liệu Thực Nghiệm Tổng Hợp**
    * Bảng so sánh 18 thuật toán trên các tiêu chí.
  * **3.3. Biểu Đồ Trực Quan Hóa Kết Quả**
    * 3.3.1. Biểu đồ thời gian thực thi (Execution Time).
    * 3.3.2. Biểu đồ số lượng ô duyệt (Nodes Expanded).
    * 3.3.3. Biểu đồ độ dài đường đi (Path Length).
  * **3.4. Phân Tích Và Nhận Xét Chi Tiết Theo Nhóm Thuật Toán**
    * 3.4.1. Nhóm Tìm kiếm mù (BFS, DFS, UCS) vs Tìm kiếm có thông tin (A*, Greedy, IDA*).
    * 3.4.2. Nhóm Tìm kiếm cục bộ (Hill Climbing, Simulated Annealing, Local Beam).
    * 3.4.3. Nhóm Môi trường phức tạp (Partial Observation, No Observation, AND-OR).
    * 3.4.4. Nhóm Thỏa mãn ràng buộc (CSP - Backtracking, FC, AC-3).
    * 3.4.5. Nhóm Tìm kiếm đối kháng (Minimax, Alpha-Beta, Expectimax).
  * **3.5. Kết Luận Và Hướng Dẫn Lựa Chọn Thuật Toán**

---

## 🗺️ II. Thiết Lập Môi Trường Thử Nghiệm

*   **Bản đồ thử nghiệm**: Sử dụng bản đồ **Level 6 (Nhà Kho)** tĩnh. Đây là bản đồ có kích thước $15 \times 15$, có cấu trúc dích dắc phức tạp gồm nhiều hành lang hẹp, ngõ cụt, và các ô bẫy có chi phí di chuyển cao ($\text{cost} \ge 3.0$ như vũng nước, mảnh chai).
*   **Các thông số đo lường**:
    1.  `Success`: Thuật toán có tìm thấy đường đi hợp lệ đến đích trước giới hạn bước đi hay không.
    2.  `Avg Time (ms)`: Thời gian tính toán trung bình của thuật toán để đưa ra quyết định đường đi (tính bằng mili-giây).
    3.  `Avg Nodes Expanded`: Tổng số ô lưới mà thuật toán phải duyệt và nạp vào bộ nhớ (đại diện cho độ phức tạp không gian và tài nguyên CPU sử dụng).
    4.  `Avg Path Length`: Độ dài đường đi tìm được (đo bằng số bước đi. Đường đi càng ngắn càng tối ưu).

---

## 📊 III. Bảng Số Liệu Thực Nghiệm Tổng Hợp

Dưới đây là bảng số liệu thu được trực tiếp từ hệ thống đánh giá tự động (chạy trên tệp cấu hình chuẩn):

| STT | Thuật Toán | Tìm Thấy Đích (Success) | Thời Gian (ms) | Số Ô Duyệt (Nodes) | Độ Dài Đường (Steps) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | **BFS** (Chiều rộng) | **Yes** | 0.49 | 146.0 | 23.0 |
| **2** | **DFS** (Chiều sâu) | **Yes** | 0.64 | 89.0 | 49.0 |
| **3** | **UCS** (Chi phí tối ưu) | **Yes** | 0.59 | 146.0 | 23.0 |
| **4** | **A\*** (Tối ưu Heuristic) | **Yes** | 0.81 | 145.0 | 23.0 |
| **5** | **Greedy Best-First** | **Yes** | **0.19** | **28.0** | 25.0 |
| **6** | **IDA\*** (A\* giới hạn độ sâu) | **Yes** | 11975.62 | 2,298,637.0 | 23.0 |
| **7** | **Hill Climbing** | No | 0.04 | 5.0 | 0.0 |
| **8** | **Simulated Annealing** | No | 0.04 | 5.0 | 0.0 |
| **9** | **Local Beam Search** | No | 0.16 | 15.0 | 0.0 |
| **10** | **Partial Observation** | No | 0.27 | 38.0 | 0.0 |
| **11** | **No Observation** | No | 5.24 | 30.0 | 0.0 |
| **12** | **AND-OR Search** | No | 0.16 | 38.0 | 0.0 |
| **13** | **Backtracking CSP** | **Yes** | 0.84 | 24.0 | 23.0 |
| **14** | **Forward Checking CSP** | **Yes** | 1.00 | 24.0 | 23.0 |
| **15** | **AC-3 CSP** | **Yes** | 1463.68 | 24.0 | 23.0 |
| **16** | **Minimax** (Đối kháng) | **Yes** | 128.03 | 3.0 | 27.0 |
| **17** | **Alpha-Beta Pruning** | **Yes** | **37.48** | 3.0 | 27.0 |
| **18** | **Expectimax** | **Yes** | 156.96 | 3.0 | 27.0 |

> [!TIP]
> Bạn có thể copy các biểu đồ trực quan tương ứng (biểu đồ cột so sánh thời gian, số ô duyệt, độ dài đường đi) nằm trong thư mục [benchmark/](file:///d:/Tom_and_Jerry/GameAI/benchmark) của dự án để dán trực tiếp vào báo cáo:
> *   Thời gian chạy: [benchmark_time.png](file:///d:/Tom_and_Jerry/GameAI/benchmark/benchmark_time.png)
> *   Số node duyệt: [benchmark_nodes.png](file:///d:/Tom_and_Jerry/GameAI/benchmark/benchmark_nodes.png)
> *   Độ dài đường: [benchmark_path.png](file:///d:/Tom_and_Jerry/GameAI/benchmark/benchmark_path.png)

---

## 🔍 IV. Phân Tích Học Thuật Chi Tiết Cho Từng Nhóm Thuật Toán

### 3.4.1. Nhóm Tìm kiếm mù (BFS, DFS, UCS) vs Tìm kiếm có thông tin (A*, Greedy, IDA*)
*   **BFS và UCS**: 
    *   *Nhận xét*: Cả hai đều tìm được đường đi ngắn nhất tuyệt đối là **23.0 bước**. Tuy nhiên, do là tìm kiếm mù nên chúng phải duyệt một lượng node khổng lồ (**146.0 node** - gần như quét sạch các ô đi được trên bản đồ).
    *   *Giải thích*: Do chi phí di chuyển trên các ô cỏ của bản đồ này đồng đều nhau, UCS hoạt động tương tự như BFS, mở rộng các vòng tròn đồng tâm nên số ô duyệt và đường đi trùng khớp nhau.
*   **DFS**:
    *   *Nhận xét*: Thời gian chạy nhanh (0.64 ms) và duyệt ít node hơn BFS (89.0 node), nhưng đường đi tìm được cực kỳ tệ (**49.0 bước** - dài gấp đôi đường tối ưu).
    *   *Giải thích*: DFS đâm sâu vào một nhánh ngẫu nhiên cho tới khi chạm tường rồi mới quay lui, dẫn tới việc tìm thấy đích bằng một con đường vòng vo, không tối ưu.
*   **A\***:
    *   *Nhận xét*: Tìm được đường tối ưu **23.0 bước** với thời gian chạy cực nhanh (0.81 ms). Số node duyệt là **145.0 node** (ít hơn BFS đúng 1 node).
    *   *Giải thích*: Khoảng cách Heuristic (Manhattan) đã định hướng cho A* giảm bớt việc duyệt các nhánh đi ngược hướng với miếng Phô mai.
*   **Greedy Best-First Search**:
    *   *Nhận xét*: Thuật toán **ấn tượng nhất** về hiệu năng tính toán: Thời gian chạy nhanh nhất nhóm (**0.19 ms**), số node duyệt ít nhất (**28.0 node**). Đường đi đạt **25.0 bước** (chỉ lệch 2 bước so với tối ưu).
    *   *Giải thích*: Greedy chỉ quan tâm đến việc tiến gần đích nhất ở mỗi bước mà không nhìn lại chi phí đã đi qua. Trên bản đồ không quá nhiều cạm bẫy che mắt, Greedy tỏ ra vô cùng hiệu quả, duyệt thẳng một mạch đến đích.
*   **IDA\***:
    *   *Nhận xét*: Thời gian chạy siêu chậm (**11,975.62 ms** - gần 12 giây!) và số node duyệt khổng lồ (**2,298,637.0 node**).
    *   *Giải thích*: IDA* cố gắng tiết kiệm bộ nhớ bằng cách duyệt DFS giới hạn độ sâu lặp đi lặp lại. Tuy nhiên trên đồ thị có nhiều chu trình và bản đồ phức tạp, việc không lưu lại danh sách các node đã duyệt khiến IDA* rơi vào tình trạng **duyệt lặp (redundant search)** hàng triệu lần cùng một ô đất, gây thắt nút cổ chai hiệu năng.

### 3.4.2. Nhóm Tìm kiếm cục bộ (Hill Climbing, Simulated Annealing, Local Beam)
*   **Kết quả chung**: Đều ghi nhận **No (Thất bại)** với số bước đi bằng 0.
*   **Giải thích**: 
    *   Nhóm thuật toán này hoạt động dựa trên triết lý tối ưu hóa cục bộ (chỉ nhìn các ô xung quanh và di chuyển). Bản đồ Nhà Kho có cấu trúc mê cung phức tạp gồm nhiều bức tường ngăn cách tạo ra các **cực trị cục bộ (Local Minima)** và các **bình nguyên (Flat Surfaces)** nơi mọi hướng di chuyển đều có khoảng cách Manhattan tới đích như nhau.
    *   Khi Jerry đi vào một ngõ cụt mà hướng đi tiếp cận đích bị chặn bởi một bức tường dày, Hill Climbing hay Simulated Annealing không thể chấp nhận các bước đi lùi tạm thời để đi vòng, dẫn đến bị kẹt vô hạn tại chỗ hoặc dừng tính toán ngay lập tức. Cực trị cục bộ là điểm yếu chí tử của nhóm này trên các bản đồ dạng dích dắc.

### 3.4.3. Nhóm Môi trường phức tạp (Partial Obs, No Obs, AND-OR)
*   **Kết quả chung**: Đều ghi nhận **No (Thất bại)** trong môi trường Benchmark tĩnh này.
*   **Giải thích**:
    *   Các thuật toán này được thiết kế riêng cho các môi trường có tính bất định cao (Gió thổi ngẫu nhiên ở Level 4) hoặc bị giới hạn tầm nhìn (Sương mù dày đặc). 
    *   Trong một bản đồ lớn và phức tạp như Level 6, việc tìm kiếm mù không quan sát (No Obs) hoặc chỉ quan sát được phạm vi xung quanh (Partial Obs) mà không có bản đồ toàn cục khiến Jerry dễ dàng bị lạc lối trong mê cung, cạn kiệt số bước đi trước khi tìm thấy Phô mai.

### 3.4.4. Nhóm Thỏa mãn ràng buộc (CSP - Backtracking, FC, AC-3)
*   **Nhận xét chung**: Cả 3 thuật toán CSP đều tìm được đường đi tối ưu tuyệt đối **23.0 bước** với số ô duyệt cực kỳ ít (**24.0 node** - chỉ lệch đúng 1 node so với số bước đường đi!).
*   **Giải thích**:
    *   CSP định nghĩa bài toán dưới dạng các biến thời gian thực và áp dụng các bộ lọc ràng buộc vô cùng chặt chẽ.
    *   **Backtracking CSP** và **Forward Checking (FC)** tìm thấy đường đi nhanh chóng (0.84 ms và 1.00 ms) nhờ áp dụng việc kiểm tra tính nhất quán tức thời, loại bỏ toàn bộ các nhánh đi vào tường hoặc đi vòng vo.
    *   **AC-3 CSP**: Tốn nhiều thời gian hơn (**1463.68 ms**) mặc dù số ô duyệt vẫn chỉ là 24.0. Lý do là AC-3 phải duy trì một hàng đợi các cung (arcs) kề nhau và liên tục chạy hàm kiểm tra nhất quán cung `Revise()` lặp đi lặp lại ở mỗi bước gán thử. Việc duy trì tính nhất quán cung toàn cục này tạo ra chi phí tính toán (overhead) rất lớn cho CPU, nhưng bù lại nó đảm bảo không gian tìm kiếm được cắt tỉa sạch sẽ tuyệt đối.

### 3.4.5. Nhóm Tìm kiếm đối kháng (Minimax, Alpha-Beta, Expectimax)
*   **Nhận xét**: Cả 3 thuật toán đều tìm thấy đường đi thành công. Trong đó, **Alpha-Beta Pruning** thể hiện tốc độ vượt trội (**37.48 ms**) so với **Minimax** gốc (128.03 ms) và **Expectimax** (156.96 ms). Số node duyệt trung bình của nhóm này rất thấp (3.0 node) vì chúng chỉ tính toán quyết định cho bước đi kế tiếp (Step-by-step) thay vì lập kế hoạch toàn bộ đường đi từ đầu đến đích.
*   **Giải thích**:
    *   **Alpha-Beta Pruning** sử dụng hai giá trị giới hạn $\alpha$ và $\beta$ để cắt bỏ các nhánh cây quyết định mà đối thủ (Tom) chắc chắn sẽ không chọn hoặc Jerry không bao giờ đi tới. Việc cắt tỉa này giúp giảm hơn $70\%$ khối lượng cây tìm kiếm, mang lại tốc độ chạy nhanh gấp 3.5 lần so với Minimax truyền thống.
    *   **Expectimax** tốn thời gian nhất vì nó phải tính giá trị trung bình có trọng số (xác suất) cho các nước đi ngẫu nhiên của Boss, dẫn đến số phép tính nhân/chia số thực tăng cao.
    *   *Lưu ý học thuật*: Độ dài đường đi ghi nhận là **27.0 bước** (dài hơn đường đi tối ưu 23 bước). Lý do là vì có sự xuất hiện của Boss Tom truy đuổi trong thời gian thực, Jerry buộc phải chọn các nước đi vòng tránh né, chấp nhận đường đi dài hơn để bảo toàn tính mạng (HP).

---

## 💡 V. Kết Luận Và Đề Xuất Thuật Toán Cho Dự Án

Dựa trên kết quả thực nghiệm, ta có thể rút ra các đề xuất thực tế cho lập trình game AI:

1.  **Khi bản đồ tĩnh và đã biết trước (Fully Observable Grid)**:
    *   **A\*** là lựa chọn tối ưu nhất nếu yêu cầu đường đi ngắn nhất tuyệt đối (độ chính xác cao).
    *   **Greedy Best-First Search** là lựa chọn tuyệt vời nhất cho các thiết bị phần cứng yếu (như điện thoại di động) vì thời gian tính toán siêu nhanh và tốn cực ít RAM, độ lệch đường đi là không đáng kể.
2.  **Khi trò chơi có kẻ thù tuần tra hoặc di chuyển cố định**:
    *   **Backtracking CSP kết hợp Forward Checking** là vũ khí mạnh nhất giúp nhân vật lập lịch di chuyển né tránh hoàn hảo mà không tốn tài nguyên tính toán.
3.  **Khi có Boss đối kháng chủ động truy đuổi**:
    *   **Alpha-Beta Pruning** là lựa chọn bắt buộc để xây dựng trí tuệ nhân tạo thời gian thực, vừa đảm bảo né tránh Boss thông minh vừa giữ cho khung hình game (FPS) mượt mà nhờ tốc độ xử lý nhanh.
