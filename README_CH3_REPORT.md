# CHƯƠNG 3: KẾT QUẢ BENCHMARK VÀ ĐÁNH GIÁ CÁC THUẬT TOÁN AI

Báo cáo này trình bày số liệu thống kê chi tiết và đánh giá phân tích hiệu năng của 3 nhóm thuật toán Trí tuệ Nhân tạo (AI) được áp dụng trong trò chơi Tom & Jerry. Mỗi nhóm thuật toán được thử nghiệm nghiệm thu trên một bản đồ (Map) đặc thù nhằm phô diễn rõ nhất đặc điểm và sức mạnh của chúng.

---

## 1. Kết Quả Thống Kê Tổng Hợp

Bảng số liệu dưới đây được trích xuất trực tiếp từ hệ thống Benchmark nội bộ của Game.

| Map | Nhóm Thuật Toán | Thuật Toán | Trạng Thái | Thời gian (ms) | Số Node Đã Duyệt | Độ Dài Đường Đi | Chi Phí (Cost) |
|:---:|:---|:---|:---:|---:|---:|---:|---:|
| **1** | Nhóm 1 (Uninformed Search) | **BFS** | ✅ Thành công | 0.22 | 111 | 24 | 24 |
| **1** | Nhóm 1 (Uninformed Search) | **DFS** | ✅ Thành công | 0.61 | 68 | 48 | 48 |
| **1** | Nhóm 1 (Uninformed Search) | **UCS** | ✅ Thành công | 1.09 | 111 | 24 | 24 |
| **3** | Nhóm 3 (Local Search) | **Hill Climbing** | ❌ Thất bại | 0.04 | 4 | - | - |
| **3** | Nhóm 3 (Local Search) | **Simulated Annealing** | ❌ Thất bại | 0.04 | 4 | - | - |
| **3** | Nhóm 3 (Local Search) | **Local Beam Search** | ❌ Thất bại | 0.22 | 14 | - | - |
| **5** | Nhóm 5 (CSP) | **Backtracking** | ✅ Thành công | 0.36 | 16 | 15 | 14 |
| **5** | Nhóm 5 (CSP) | **Forward Checking** | ✅ Thành công | 1.11 | 16 | 15 | 13 |
| **5** | Nhóm 5 (CSP) | **AC-3** | ✅ Thành công | 313.12 | 16 | 15 | 13 |

---

## 2. Đánh Giá Chi Tiết Từng Nhóm

### 2.1. Nhóm 1: Uninformed Search (Thử nghiệm trên Map 1)
Map 1 là một môi trường cơ bản với chi phí các ô di chuyển bằng nhau (đồng giá). 

* **BFS (Breadth-First Search):** Đạt kết quả **tốt nhất**. BFS tìm ra được đường đi ngắn nhất (Path = 24) với thời gian cực kỳ nhanh (0.22ms) do khả năng lan truyền đều đặn theo chiều rộng.
* **DFS (Depth-First Search):** Tiết kiệm được không gian bộ nhớ khi số lượng Node phải duyệt ít hơn (68 nodes so với 111 nodes của BFS). Tuy nhiên, vì đi sâu theo một nhánh mà không kiểm tra tính tối ưu, con đường DFS tìm ra bị vòng vèo, dẫn đến độ dài đường đi gấp đôi (Path = 48).
* **UCS (Uniform Cost Search):** Do tất cả các bước đi đều có chi phí giống hệt nhau trên Map 1, bản chất của UCS lúc này thoái hóa thành BFS. Kết quả về Node và Path hoàn toàn giống BFS, nhưng thời gian thực thi chậm hơn (1.09ms) do tốn chi phí để duy trì cấu trúc dữ liệu Hàng đợi Ưu tiên (Priority Queue).

### 2.2. Nhóm 3: Local Search (Thử nghiệm trên Map 3)
Map 3 được thiết kế dưới dạng mê cung (maze) với nhiều đường cụt và vật cản phức tạp.

* **Kết quả chung:** Toàn bộ thuật toán Nhóm 3 (Hill Climbing, Simulated Annealing, Local Beam Search) đều **thất bại** trong việc tìm pho mát.
* **Nguyên nhân:** Các thuật toán tìm kiếm cục bộ (Local Search) thường hoạt động dựa trên việc chọn trạng thái "tốt hơn" ở ngay cạnh vị trí hiện tại dựa vào hàm Heuristic (ước lượng khoảng cách). Tuy nhiên, Map 3 chứa các "bẫy cực tiểu địa phương" (Local Optima). Khi Jerry đi vào một ngõ cụt, khoảng cách Heuristic bị tắc nghẽn và không thể tối ưu hơn nữa. Do các thuật toán này thiếu cơ chế bộ nhớ hoặc tính năng quay lui toàn cục (Backtracking), chúng chỉ mở được rất ít Node (4-14 nodes) rồi bị mắc kẹt vĩnh viễn ở ngõ cụt đó.

### 2.3. Nhóm 5: Constraint Satisfaction Problem - CSP (Thử nghiệm trên Map 5)
Map 5 yêu cầu xử lý logic ràng buộc mạnh mẽ và loại bỏ các con đường chết hoặc có bẫy nguy hiểm. Các thuật toán CSP đã chứng minh được sự thông minh của mình khi cả 3 thuật toán đều thành công và mở rộng **rất ít Node (chỉ 16 nodes)**, chứng tỏ các ràng buộc đã giúp lọc nhánh đi sai ngay từ đầu.

* **Backtracking CSP:** 
  * Hoạt động theo cơ chế thử - sai và quay lui lập tức.
  * Cực kỳ hiệu quả về mặt thời gian (chỉ 0.36ms).
  * Tuy nhiên, đường đi của nó có chi phí tổng là 14 (chưa phải là con đường an toàn/tối ưu nhất).

* **Forward Checking (Backtracking với Forward Checking):** 
  * Bổ sung thêm bước dự đoán và cắt tỉa miền giá trị (Domain) của các trạng thái tương lai.
  * Tốc độ chậm hơn một chút (1.11ms).
  * Tuy nhiên, nhờ việc "nhìn xa" hơn, nó tìm ra một con đường an toàn và tối ưu hơn (Chi phí Cost giảm xuống còn 13).

* **AC-3 (Backtracking kết hợp AC-3):**
  * Ép buộc tính nhất quán cung (Arc-Consistency) qua lại giữa toàn bộ các Node để đảm bảo không có rủi ro nào bị bỏ sót.
  * Thời gian thực thi rất chậm, tốn đến 313.12ms do chi phí kiểm tra cung lặp đi lặp lại rất nặng nề.
  * Bù lại, đường đi trả về mang lại độ tin cậy tuyệt đối với chi phí tối ưu (Cost = 13). Sự đánh đổi lớn nhất ở đây chính là Tốc độ để lấy Chất lượng và Sự an toàn tối đa.

---

## 3. Tổng Kết

Dựa vào các số liệu Benchmark:
1. **Tìm kiếm đường đi tối ưu thông thường:** `BFS` là sự lựa chọn số một.
2. **Tiết kiệm bộ nhớ trong không gian lớn:** `DFS` là ứng cử viên tốt nhưng phải hy sinh độ dài đường đi.
3. **Môi trường dạng Mê cung (Maze):** Tránh sử dụng `Local Search` (Hill Climbing/Annealing) vì nguy cơ mắc kẹt cực cao.
4. **Môi trường có quá nhiều rủi ro/bẫy:** `CSP` xử lý cực kỳ triệt để. Nếu cần tốc độ hãy dùng `Backtracking`, nếu cần an toàn tuyệt đối hãy kết hợp với `Forward Checking` hoặc `AC-3`.
