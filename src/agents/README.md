# 🧭 LỘ TRÌNH HỌC THUẬT TOÁN TRONG THƯ MỤC AGENTS

Chào mừng bạn đến với hệ thống AI của tựa game **Tom & Jerry AI Escape**. Thư mục [agents](file:///d:/Tom_and_Jerry/GameAI/src/agents) chứa toàn bộ các thuật toán tìm đường và trí tuệ nhân tạo (AI) giúp chú chuột Jerry tìm phô mai và né tránh mèo Tom hoặc chó Spike qua **6 Màn chơi (Level)** với mức độ phức tạp tăng dần.

Để học và hiểu sâu nhất cấu trúc cũng như logic của các thuật toán trong thư mục này, bạn nên học theo **lộ trình 3 giai đoạn** dưới đây:

---

## 📅 GIAI ĐOẠN 1: NỀN TẢNG & ĐỊNH NGHĨA CHUNG (Core & Utilities)
Trước khi đi vào các thuật toán cụ thể, bạn cần hiểu cách các thuật toán giao tiếp với Game Engine và cách đóng gói kết quả tìm kiếm.

1. **[base_agent.py](file:///d:/Tom_and_Jerry/GameAI/src/agents/base_agent.py)** 🌟 *Học đầu tiên*
   * **Nội dung:** Định nghĩa lớp trừu tượng `BaseAgent`. 
   * **Tại sao cần học:** Mọi tác nhân AI (Agent) trong game đều phải kế thừa từ lớp này và hiện thực hóa hàm `get_action(state)` để trả về hành động tiếp theo của Jerry.

2. **[search_result.py](file:///d:/Tom_and_Jerry/GameAI/src/agents/search_result.py)**
   * **Nội dung:** Lớp dữ liệu `SearchResult` lưu trữ thông tin kết quả của thuật toán (đường đi `path`, danh sách ô đã duyệt `visited`, chi phí `path_cost`, thời gian tính toán `elapsed_ms`...).
   * **Tại sao cần học:** Giúp bạn hiểu cấu trúc đầu ra đồng bộ của mọi thuật toán tìm kiếm trước khi chúng được đưa đến giao diện vẽ đồ họa (Visualizer).

3. **[search_utils.py](file:///d:/Tom_and_Jerry/GameAI/src/agents/search_utils.py)**
   * **Nội dung:** Các hàm toán học bổ trợ như tính khoảng cách Manhattan (`manhattan`), chuyển đổi tọa độ điểm kế tiếp sang hướng di chuyển tương ứng (`pos_to_action`), và định nghĩa các hành động cơ bản.

4. **[registry.py](file:///d:/Tom_and_Jerry/GameAI/src/agents/registry.py)**
   * **Nội dung:** Bộ đăng ký thuật toán trung tâm. Bản đồ hóa các chuỗi tên thuật toán (ví dụ: `"bfs"`, `"astar"`) tương ứng với các Agent class và liên kết chúng vào các Level từ 1 đến 6.

---

## 📅 GIAI ĐOẠN 2: 6 NHÓM THUẬT TOÁN AI THEO CẤP ĐỘ (Algorithms Group)
Sau khi đã nắm vững nền tảng ở Giai đoạn 1, bạn hãy nghiên cứu các nhóm thuật toán trong thư mục [algorithms](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms) theo thứ tự từ dễ đến khó tương ứng với 6 cấp độ màn chơi:

### 🟩 Nhóm 1: Uninformed Search (Tìm kiếm mù - Level 1 - Nhà Bếp)
*Thư mục:* [group_1_uninformed_search](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms/group_1_uninformed_search)
* **Khái niệm:** Các thuật toán tìm kiếm không biết trước khoảng cách tới đích, chỉ duyệt cây trạng thái một cách hệ thống.
* **Thứ tự học:**
  1. `bfs_agent.py` (Breadth-First Search): Tìm kiếm theo chiều rộng bằng cấu trúc Queue. Đảm bảo tìm ra đường đi ngắn nhất (ít số bước nhất) trên lưới có trọng số bằng nhau.
  2. `dfs_agent.py` (Depth-First Search): Tìm kiếm theo chiều sâu bằng Stack/Đệ quy. Duyệt nhanh hết một nhánh trước khi quay lui.
  3. `ucs_agent.py` (Uniform Cost Search / Dijkstra): Tìm đường tối ưu dựa trên tổng chi phí tích lũy (như né tránh ô bếp lò có cost cao).

### 🟨 Nhóm 2: Informed Search (Tìm kiếm có thông tin - Level 2 - Phòng Khách)
*Thư mục:* [group_2_informed_search](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms/group_2_informed_search)
* **Khái niệm:** Thuật toán sử dụng hàm ước lượng (Heuristic - Manhattan) để định hướng tìm kiếm tiến gần về phía miếng phô mai.
* **Thứ tự học:**
  1. `greedy_agent.py` (Greedy Best-First Search): Ưu tiên duyệt ô có khoảng cách Heuristic ngắn nhất tới đích. Chạy rất nhanh nhưng không đảm bảo đường đi tối ưu.
  2. `a_star_agent.py` (A* Search): Kết hợp chi phí thực tế $g(n)$ và ước lượng Heuristic $h(n)$ ($f(n) = g(n) + h(n)$). Tìm đường đi tối ưu hiệu quả nhất.
  3. `idastar_agent.py` (Iterative Deepening A*): Phiên bản tiết kiệm bộ nhớ của A* bằng cách kết hợp duyệt theo chiều sâu lặp với giới hạn chi phí $f$.

### 🟧 Nhóm 3: Local Search (Tìm kiếm cục bộ - Level 3 - Ống Khói)
*Thư mục:* [group_3_local_search](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms/group_3_local_search)
* **Khái niệm:** Sử dụng khi bộ nhớ hạn chế, chỉ quan tâm đến trạng thái hiện tại và các trạng thái lân cận thay vì lưu toàn bộ cây tìm kiếm.
* **Thứ tự học:**
  1. `simple_hill_climbing_agent.py` (Leo đồi): Di chuyển sang ô lân cận tốt hơn ô hiện tại. Dễ bị kẹt ở cực trị cục bộ (Local Maxima).
  2. `simulated_annealing_agent.py` (Mô phỏng luyện kim): Chấp nhận các bước đi tệ hơn với một xác suất giảm dần theo "nhiệt độ" để thoát khỏi cực trị cục bộ.
  3. `local_beam_search_agent.py` (Tìm kiếm chùm tia): Theo dõi và phát triển đồng thời $k$ trạng thái tốt nhất thay vì chỉ 1 trạng thái như leo đồi.

### 🟦 Nhóm 4: Complex Environments (Môi trường phức tạp - Level 4 - Nóc Nhà)
*Thư mục:* [group_4_complex_environments](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms/group_4_complex_environments)
* **Khái niệm:** Giải quyết các bài toán trong môi trường không chắc chắn (gió thổi gây trượt ngã ngẫu nhiên) hoặc thiếu thông tin cảm biến (sương mù che tầm nhìn).
* **Thứ tự học:**
  1. `no_observation_agent.py` (Sensorless Search): Tìm đường khi Jerry bị mù hoàn toàn (không thấy ô xung quanh). Thuật toán tìm kiếm trên không gian tập trạng thái tin tưởng (Belief States).
  2. `partial_observable_agent.py` (Quan sát một phần): Jerry chỉ nhìn thấy trong bán kính 2 ô. Cập nhật liên tục trạng thái tin tưởng sau mỗi bước đi.
  3. `and_or_search_graph_agent.py` (Tìm kiếm AND-OR): Xây dựng cây quyết định đối phó với sự không chắc chắn (nút OR đại diện cho nước đi của Jerry, nút AND đại diện cho các khả năng gió thổi trượt sang các ô lân cận).

### 🟪 Nhóm 5: Constraint Satisfaction Problems (Bài toán thỏa mãn ràng buộc CSP - Level 5 - Sân Vườn)
*Thư mục:* [group_5_csp](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms/group_5_csp)
* **Khái niệm:** Lập kế hoạch di chuyển cho Jerry sao cho không bao giờ đụng độ chó Spike trên đường tuần tra (Spike Patrol Path).
* **Thứ tự học:**
  1. `base.py` (CSP Base): Định nghĩa biến số (Variables là các lượt đi), miền giá trị (Domains là các ô tọa độ kề cận), và ràng buộc (Constraints là không trùng tọa độ với vị trí của Spike tại lượt tương ứng).
  2. `backtracking_csp_agent.py` (Quay lui): Tìm kiếm phân bổ giá trị cho các biến bằng thuật toán DFS kết hợp kiểm tra ràng buộc.
  3. `forward_checking_csp_agent.py` (Kiểm tra phía trước): Sau khi gán giá trị cho một biến, lọc bỏ ngay các giá trị không hợp lệ ở các lượt tiếp theo để giảm không gian tìm kiếm.
  4. `ac3_csp_agent.py` (AC-3 Algorithm): Sử dụng tính nhất quán của cung (Arc Consistency) để tối ưu hóa miền giá trị trước và trong khi tìm kiếm.

### 🟥 Nhóm 6: Adversarial Search (Tìm kiếm đối kháng - Level 6 - Nhà Kho)
*Thư mục:* [group_6_adversarial_search](file:///d:/Tom_and_Jerry/GameAI/src/agents/algorithms/group_6_adversarial_search)
* **Khái niệm:** Tìm đường đi tối ưu khi có sự hiện diện của đối thủ thông minh (Mèo Tom di chuyển rượt đuổi có chủ đích).
* **Thứ tự học:**
  1. `base.py` (Adversarial Base): Định nghĩa hàm lượng giá khoảng cách (Evaluation Function) để đánh giá độ an toàn của một trạng thái game.
  2. `minimax_agent.py` (Minimax): Giả định Jerry muốn tối đa hóa điểm số (Max), còn mèo Tom muốn tối thiểu hóa điểm số của Jerry (Min).
  3. `alpha_beta_agent.py` (Cắt tỉa Alpha-Beta): Cải tiến Minimax bằng cách bỏ qua các nhánh chắc chắn không ảnh hưởng đến quyết định cuối cùng, giúp tăng tốc độ tính toán đáng kể.
  4. `expectimax_agent.py` (Expectimax): Dùng khi mèo Tom không di chuyển tối ưu tuyệt đối mà có các bước đi ngẫu nhiên (sử dụng tính toán giá trị kỳ vọng Expectation).

---

## 📅 GIAI ĐOẠN 3: ĐỐI CHIẾU THỰC TẾ TRONG GAME (Application)
Sau khi đọc hiểu các file thuật toán, bạn hãy mở file [ai_evaluator.py](file:///d:/Tom_and_Jerry/GameAI/src/core/ai_evaluator.py) nằm trong thư mục `src/core/`.

* **[ai_evaluator.py](file:///d:/Tom_and_Jerry/GameAI/src/core/ai_evaluator.py):** Đây là nơi Game Controller gọi trực tiếp để bắt đầu chạy thuật toán tìm đường được chọn, tính thời gian thực thi, và trả danh sách các bước đi (`SearchResult`) về cho giao diện biểu diễn chuyển động hoạt hình.

Chúc bạn học tập hiệu quả và làm chủ được các kiến thức AI thú vị trong dự án này! 🐁🧀🐈
