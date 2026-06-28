# 📚 Cẩm Nang Hướng Dẫn Viết Báo Cáo Chương 2: Chạy Tay Thuật Toán (Nhóm 1, 3, 5)

Tài liệu này cung cấp kế hoạch chi tiết, mô hình lưới 4x4 thu nhỏ và các bước chạy tay (dry-run) chi tiết cho các thuật toán đại diện của **Nhóm 1 (BFS)**, **Nhóm 3 (Simulated Annealing)**, và **Nhóm 5 (AC-3 CSP)**. Toàn bộ tài liệu được cập nhật dựa trên sơ đồ lưới 4x4 từ ảnh đính kèm của người dùng.

---

## 📅 I. Đề Cương Chi Tiết Chương 2 Trong Báo Cáo

Bố cục đề xuất cho Chương 2 trong báo cáo của bạn:

* **CHƯƠNG 2: CHẠY TAY THUẬT TOÁN TRÊN MÔ HÌNH THU NHỎ**
  * **2.1. Thiết Kế Mô Hình Lưới 4x4 Thu Nhỏ (Mini-grid)**
    * 2.1.1. Quy ước hệ tọa độ và loại ô (Sàn - cost 1, Thảm - cost 2, Tường - không thể đi qua).
    * 2.1.2. Vị trí ban đầu của Jerry, đích đến Phô mai và các chướng ngại vật tường chắn.
    * 2.1.3. Tập các hành động hợp lệ và hàm chuyển trạng thái.
  * **2.2. Nhóm 1: Thuật Toán Tìm Kiếm Theo Chiều Rộng (BFS)**
    * 2.2.1. Ý tưởng và cơ chế hoạt động của BFS trong bài toán.
    * 2.2.2. Chi tiết các bước chạy tay trên lưới 4x4 mới (Trace bảng Queue/Visited).
    * 2.2.3. Kết quả đường đi tìm được và nhận xét.
  * **2.3. Nhóm 3: Thuật Toán Mô Phỏng Luyện Kim (Simulated Annealing)**
    * 2.3.1. Thiết lập hàm Heuristic (Manhattan) và các tham số ($T_0$, $\alpha$, max_iterations).
    * 2.3.2. Quy trình chọn láng giềng và công thức xác suất nhận trạng thái tệ hơn.
    * 2.3.3. Chi tiết các bước chạy tay và quá trình thoát bẫy tối ưu cục bộ trên lưới mới.
  * **2.4. Nhóm 5: Thuật Toán Nhất Quán Cung AC-3 trong CSP**
    * 2.4.1. Khai báo bài toán dưới dạng CSP (Biến số thời gian, Miền giá trị tọa độ và Ràng buộc kề cạnh).
    * 2.4.2. Quá trình truyền lan nhất quán cung (AC-3 Propagation) thu hẹp miền giá trị.
    * 2.4.3. Đánh giá hiệu quả của AC-3 khi giải quyết trực tiếp bài toán không cần Backtracking.

---

## 🗺️ II. Thiết Kế Bản Đồ Lưới 4x4 Thu Nhỏ (Theo ảnh đính kèm)

Bản đồ $4 \times 4$ được mô phỏng lại chính xác theo yêu cầu từ ảnh chụp của bạn:

### 1. Sơ đồ lưới ASCII
```
      Cột 0      Cột 1      Cột 2      Cột 3
   +----------+----------+----------+----------+
Row 0 |  TƯỜNG   |   THẢM   |   THẢM   |  TƯỜNG   |
      |  (0,0)   |  (0,1)   |  (0,2)   |  (0,3)   |
   +----------+----------+----------+----------+
Row 1 |   SÀN    |   SÀN    |   SÀN    | Phô mai  |
      |  (1,0)   |  (1,1)   |  (1,2)   |  (1,3)   |
   +----------+----------+----------+----------+
Row 2 |  Jerry   |  TƯỜNG   |   THẢM   |  TƯỜNG   |
      |  (2,0)   |  (2,1)   |  (2,2)   |  (2,3)   |
   +----------+----------+----------+----------+
Row 3 |   SÀN    |   SÀN    |  TƯỜNG   |  TƯỜNG   |
      |  (3,0)   |  (3,1)   |  (3,2)   |  (3,3)   |
   +----------+----------+----------+----------+
```

### 2. Quy ước thông số hệ thống
* **Tọa độ**: Dạng `(row, col)` với `row` từ $0 \to 3$ và `col` từ $0 \to 3$.
* **Vị trí xuất phát của Jerry**: $S = (2, 0)$.
* **Vị trí đích (Phô mai)**: $G = (1, 3)$.
* **Tường chắn (Wall) - Không thể đi vào**: `(0,0)`, `(0,3)`, `(2,1)`, `(2,3)`, `(3,2)`, `(3,3)`.
* **Loại ô và chi phí di chuyển (Cost)**:
  * **SÀN**: Chi phí đi qua $c = 1.0$ (gồm các ô `(1,0)`, `(1,1)`, `(1,2)`, `(3,0)`, `(3,1)`).
  * **THẢM**: Chi phí đi qua $c = 2.0$ (gồm các ô `(0,1)`, `(0,2)`, `(2,2)`).
* **Hành động hợp lệ**: $\{\text{UP, DOWN, LEFT, RIGHT}\}$. Không đi chéo, không đi xuyên tường.

---

## 🏃 III. Chi Tiết Các Bước Chạy Tay Thuật Toán

### 1. Nhóm 1: Tìm kiếm theo chiều rộng (BFS - Breadth-First Search)
* **Mục tiêu**: Tìm đường đi ngắn nhất (số bước ít nhất) từ `(2, 0)` tới `(1, 3)`.
* **Cấu trúc dữ liệu**:
  * `frontier`: Hàng đợi FIFO (First-In, First-Out) chứa các đường đi dưới dạng danh sách ô.
  * `visited`: Tập hợp lưu các ô đã được đẩy vào hàng đợi (tránh lặp trạng thái).

#### Bảng Trace chi tiết từng bước:

| Bước | Đường đi đang xét (`path`) | Ô hiện tại (`current`) | Hàng đợi (`frontier` sau khi cập nhật) | Tập đã duyệt (`visited`) |
| :--- | :--- | :--- | :--- | :--- |
| **0** | (Khởi tạo) | - | `[ [(2,0)] ]` | `{(2,0)}` |
| **1** | `[(2,0)]` | `(2,0)` | `[ [(2,0), (1,0)], [(2,0), (3,0)] ]` | `{(2,0), (1,0), (3,0)}` |
| **2** | `[(2,0), (1,0)]` | `(1,0)` | `[ [(2,0), (3,0)], [(2,0), (1,0), (1,1)] ]` | `{(2,0), (1,0), (3,0), (1,1)}` |
| **3** | `[(2,0), (3,0)]` | `(3,0)` | `[ [(2,0), (1,0), (1,1)], [(2,0), (3,0), (3,1)] ]` | `{(2,0), (1,0), (3,0), (1,1), (3,1)}` |
| **4** | `[(2,0), (1,0), (1,1)]` | `(1,1)` | `[ [(2,0), (3,0), (3,1)], [(2,0), (1,0), (1,1), (0,1)], [(2,0), (1,0), (1,1), (1,2)] ]` | `{(2,0), (1,0), (3,0), (1,1), (3,1), (0,1), (1,2)}` |
| **5** | `[(2,0), (3,0), (3,1)]` | `(3,1)` | `[ [(2,0), (1,0), (1,1), (0,1)], [(2,0), (1,0), (1,1), (1,2)] ]` | (Không có láng giềng mới chưa duyệt) |
| **6** | `[(2,0), (1,0), (1,1), (0,1)]` | `(0,1)` | `[ [(2,0), (1,0), (1,1), (1,2)], [(2,0), (1,0), (1,1), (0,1), (0,2)] ]` | `{(2,0), (1,0), (3,0), (1,1), (3,1), (0,1), (1,2), (0,2)}` |
| **7** | `[(2,0), (1,0), (1,1), (1,2)]` | `(1,2)` | `[ [(2,0), (1,0), (1,1), (0,1), (0,2)], [(2,0), (1,0), (1,1), (1,2), (2,2)], [(2,0), (1,0), (1,1), (1,2), (1,3)] ]` | `{(2,0), (1,0), (3,0), (1,1), (3,1), (0,1), (1,2), (0,2), (2,2), (1,3)}` |
| **8** | `[(2,0), (1,0), (1,1), (0,1), (0,2)]` | `(0,2)` | `[ [(2,0), (1,0), (1,1), (1,2), (2,2)], [(2,0), (1,0), (1,1), (1,2), (1,3)] ]` | (Không sinh thêm láng giềng mới) |
| **9** | `[(2,0), (1,0), (1,1), (1,2), (2,2)]` | `(2,2)` | `[ [(2,0), (1,0), (1,1), (1,2), (1,3)] ]` | (Không sinh thêm láng giềng mới) |
| **10**| `[(2,0), (1,0), (1,1), (1,2), (1,3)]` | `(1,3)` | `(1,3) == Goal`. Thuật toán dừng và trả về đường đi. |

* **Đường đi ngắn nhất BFS tìm được**: `(2,0) -> (1,0) -> (1,1) -> (1,2) -> (1,3)` (Chiều dài đường đi = 4 bước).

---

### 2. Nhóm 3: Mô phỏng luyện kim (Simulated Annealing - SA)

Để mô phỏng đúng phong cách của **Level 3 (Ống Khói)**, ta thiết kế riêng một bản đồ lưới $4 \times 4$ dạng ống khói đứng với các bục bậc thang, lửa và bẫy có chi phí cao (không thể đi qua):

#### Thiết kế bản đồ 4x4 kiểu Ống Khói:
```
      Cột 0      Cột 1      Cột 2      Cột 3
   +----------+----------+----------+----------+
Row 0 |  TƯỜNG   |   NỀN    | Phô mai  |  TƯỜNG   |
      |  (0,0)   |  (0,1)   |  (0,2)   |  (0,3)   |
   +----------+----------+----------+----------+
Row 1 |  TƯỜNG   |   LỬA    | BẬC_THANG|   NỀN    |
      |  (1,0)   |  (1,1)   |  (1,2)   |  (1,3)   |
   +----------+----------+----------+----------+
Row 2 |  TƯỜNG   |   NỀN    |   NỀN    |  TƯỜNG   |
      |  (2,0)   |  (2,1)   |  (2,2)   |  (2,3)   |
   +----------+----------+----------+----------+
Row 3 |  TƯỜNG   |  Jerry   |   BẪY    |  TƯỜNG   |
      |  (3,0)   |  (3,1)   |  (3,2)   |  (3,3)   |
   +----------+----------+----------+----------+
```

* **Vị trí xuất phát**: Jerry tại `(3,1)`.
* **Vị trí đích**: Phô mai tại `(0,2)`.
* **Tường chắn gạch (Wall)**: Các ô tường xung quanh: `(0,0)`, `(0,3)`, `(1,0)`, `(2,0)`, `(2,3)`, `(3,0)`, `(3,3)`.
* **Ô Lửa / Bẫy (không thể đi qua do chi phí c = 5.0 >= 3.0)**: Ô `(1,1)` và ô `(3,2)`.
* **Ô đi qua được (cost = 1.0)**: Nền `(0,1)`, `(2,1)`, `(2,2)`, `(1,3)`, Bậc thang `(1,2)`, và ô đích Phô mai `(0,2)`.

* **Hàm Heuristic**: Khoảng cách Manhattan từ ô $(r, c)$ tới đích $(0,2)$:
  $$h(r, c) = |r - 0| + |c - 2| = r + |c - 2|$$

* **Tham số thiết lập**:
  * Nhiệt độ ban đầu: $T_0 = 1000.0$
  * Nhiệt độ dừng (giá trị nhỏ nhất): $T_{\min} = 400.0$
  * Hệ số làm nguội: $\alpha = 0.95$ (Công thức cập nhật: $T_{k+1} = \alpha \times T_k$)
  * Số bước tối đa: $max\_iterations = 7$.

* **Mục tiêu**: Tìm đường đi từ vị trí của Jerry `(3, 1)` đến vị trí của miếng Phô mai `(0, 2)`.
* **Cấu trúc dữ liệu và tham số**:
  * `current`: Vị trí hiện tại của Jerry.
  * `temperature` ($T$): Nhiệt độ hiện tại dùng để tính toán xác suất chấp nhận nước đi tệ hơn.
  * `path`: Danh sách (List) lưu trữ các ô trên đường đi.
  * `visited_log` (Tập đã duyệt): Danh sách lưu các ô mà thuật toán đã duyệt qua để vẽ visited cells trên UI.

#### Bảng Trace chi tiết từng bước:

| Vòng lặp ($k$) | Trạng thái ($S$) | Nhiệt độ ($T$) | Láng giềng hợp lệ (`neighbors`) | Láng giềng chọn ($S'$) | Heuristic $h(S)$ | Heuristic $h(S')$ | $\Delta E = h(S') - h(S)$ | Xác suất $P$ | Số ngẫu nhiên $r$ | Quyết định | Lịch sử đường đi (`path`) |
| :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Khởi tạo** | `(3,1)` | 1000.00 | - | - | 4 | - | - | - | - | Khởi tạo | `[(3,1)]` |
| **Vòng 1** | `(3,1)` | 1000.00 | `[(2,1)]` | `(2,1)` | 4 | 3 | -1 | 1.0 (Luôn nhận) | - | **Chấp nhận** | `[(3,1), (2,1)]` |
| **Vòng 2** | `(2,1)` | 950.00 | `[(2,2), (3,1)]` | `(2,2)` | 3 | 2 | -1 | 1.0 (Luôn nhận) | - | **Chấp nhận** | `[(3,1), (2,1), (2,2)]` |
| **Vòng 3** | `(2,2)` | 902.50 | `[(1,2), (2,1)]` | `(2,1)` | 2 | 3 | +1 | $e^{-1/902.50} \approx 0.999$ | 0.9995 | **Từ chối (nước tệ)** | `[(3,1), (2,1), (2,2)]` |
| **Vòng 4** | `(2,2)` | 857.38 | `[(1,2), (2,1)]` | `(2,1)` | 2 | 3 | +1 | $e^{-1/857.38} \approx 0.999$ | 0.50 | **Chấp nhận (nước tệ)** | `[(3,1), (2,1), (2,2), (2,1)]` |
| **Vòng 5** | `(2,1)` | 814.51 | `[(2,2), (3,1)]` | `(2,2)` | 3 | 2 | -1 | 1.0 (Luôn nhận) | - | **Chấp nhận** | `[(3,1), (2,1), (2,2), (2,1), (2,2)]` |
| **Vòng 6** | `(2,2)` | 773.78 | `[(1,2), (2,1)]` | `(1,2)` | 2 | 1 | -1 | 1.0 (Luôn nhận) | - | **Chấp nhận** | `[(3,1), (2,1), (2,2), (2,1), (2,2), (1,2)]` |
| **Vòng 7** | `(1,2)` | 735.09 | `[(0,2), (1,3), (2,2)]` | `(0,2)` | 1 | 0 | -1 | 1.0 (Luôn nhận) | - | **Đạt đích** | `[(3,1), (2,1), (2,2), (2,1), (2,2), (1,2), (0,2)]` |

* **Nhận xét**:
  * Tại **Vòng 3**, tác nhân ở `(2,2)` ngẫu nhiên đi ngược lại ô `(2,1)`. Vì nhiệt độ nóng, xác suất chấp nhận di chuyển tệ này là $P \approx 99.9\%$. Tuy nhiên, số ngẫu nhiên sinh ra là $r = 0.9995 \ge P$, do đó di chuyển tệ này **bị từ chối**, tác nhân đứng yên tại `(2,2)`.
  * Tại **Vòng 4**, tác nhân tiếp tục ngẫu nhiên chọn lại ô tệ `(2,1)`. Với xác suất $P \approx 99.9\%$ và số ngẫu nhiên sinh ra là $r = 0.50 < P$, di chuyển tệ lần này **được chấp nhận**, tác nhân lùi về `(2,1)`.
  * Sau Vòng 7, nhiệt độ giảm xuống còn $698.34$ (vẫn lớn hơn $T_{\min} = 400.0$), đồng thời tác nhân đã đạt tới đích `(0,2)` (Phô mai) nên thuật toán kết thúc thành công.

#### Minh họa cơ chế chấp nhận / từ chối nước đi tệ (Metropolis Criterion):

Để làm rõ cách Jerry đưa ra quyết định khi ngẫu nhiên chọn phải một ô lân cận "xấu" hơn (tức có khoảng cách đến Phô mai xa hơn ô đang đứng), ta xét 2 trường hợp cụ thể:

##### 🔴 Trường hợp A: Từ chối nước đi tệ (Vòng 3)
* **Nguyên nhân**: Jerry đang đứng tại ô `(2,2)` ($h=2$). Cửa ngẫu nhiên mở hướng đi lùi về ô `(2,1)` ($h=3$).
* **Tính toán toán học**:
  * Độ lệch năng lượng: $\Delta E = h(2,1) - h(2,2) = 3 - 2 = 1 > 0$ (nước đi tệ).
  * Nhiệt độ hiện tại: $T = 902.50$.
  * Xác suất chấp nhận:
    $$P = e^{-\frac{\Delta E}{T}} = e^{-\frac{1}{902.50}} \approx 0.9989 \ (\approx 99.89\%)$$
  * **Quyết định**: Số ngẫu nhiên máy sinh ra là $r = 0.9995$. Vì $r \ge P$ ($0.9995 \ge 0.9989$), Jerry **từ chối** nước đi lùi này và tiếp tục ở lại ô `(2,2)`.

##### 🟢 Trường hợp B: Chấp nhận nước đi tệ (Vòng 4)
* **Nguyên nhân**: Jerry vẫn ở ô `(2,2)` ($h=2$). Vòng lặp mới lại ngẫu nhiên chọn đi lùi về ô `(2,1)` ($h=3$).
* **Tính toán toán học**:
  * Độ lệch năng lượng: $\Delta E = h(2,1) - h(2,2) = 3 - 2 = 1 > 0$ (nước đi tệ).
  * Nhiệt độ hiện tại đã nguội bớt: $T = 857.38$.
  * Xác suất chấp nhận:
    $$P = e^{-\frac{\Delta E}{T}} = e^{-\frac{1}{857.38}} \approx 0.9988 \ (\approx 99.88\%)$$
  * **Quyết định**: Số ngẫu nhiên máy sinh ra lần này là $r = 0.50$. Vì $r < P$ ($0.50 < 0.9988$), Jerry **chấp nhận** di chuyển tệ và lùi về ô `(2,1)`.

#### Chi tiết diễn giải từng bước chạy:

* **Khởi tạo**:
  * Vị trí hiện tại: `(3,1)`. Heuristic: $h(3,1) = 3 + |1-2| = 4$.
  * Nhiệt độ ban đầu: $T_0 = 1000.0$.
  * Lịch sử đường đi: `[(3,1)]`.

* **Bước 1 (từ (3,1))**:
  * Láng giềng hợp lệ duy nhất: `{(2,1)}` (ô `(3,2)` là bẫy có cost 5.0 không thể đi vào).
  * Tính $h(2,1) = 2 + |1-2| = 3$.
  * $\Delta E = h(2,1) - h(3,1) = 3 - 4 = -1 < 0$.
  * **Quyết định**: Chấp nhận di chuyển. Vị trí hiện tại cập nhật thành `(2,1)`.
  * Nhiệt độ mới: $T_1 = 1000.0 \times 0.95 = 950.0$.

* **Bước 2 (từ (2,1))**:
  * Láng giềng hợp lệ: `{(3,1), (2,2)}` (ô `(1,1)` phía trên là lửa có cost 5.0 nên không thể đi qua).
  * Tính $h(3,1) = 4$; $h(2,2) = 2$.
  * Giả sử hệ thống chọn ngẫu nhiên ô `(2,2)`.
  * $\Delta E = h(2,2) - h(2,1) = 2 - 3 = -1 < 0$.
  * **Quyết định**: Chấp nhận di chuyển. Vị trí hiện tại cập nhật thành `(2,2)`.
  * Nhiệt độ mới: $T_2 = 950.0 \times 0.95 = 902.5$.

* **Bước 3 (từ (2,2))**:
  * Láng giềng hợp lệ: `{(2,1), (1,2)}`.
  * Tính $h(2,1) = 3$, $h(1,2) = 1$.
  * Giả sử hệ thống chọn ngẫu nhiên ô `(2,1)` (ô cũ có Heuristic tệ hơn).
  * $\Delta E = h(2,1) - h(2,2) = 3 - 2 = 1 > 0$.
  * Xác suất chấp nhận: $P = e^{-1 / 902.50} \approx 0.999$.
  * Giả sử số ngẫu nhiên sinh ra là $r = 0.9995$. Vì $r \ge P$ ($0.9995 \ge 0.999$), **từ chối di chuyển tệ này**.
  * **Quyết định**: Không di chuyển. Vị trí hiện tại vẫn giữ nguyên tại `(2,2)`.
  * Nhiệt độ mới: $T_3 = 902.50 \times 0.95 = 857.38$.

* **Bước 4 (từ (2,2))**:
  * Láng giềng hợp lệ: `{(2,1), (1,2)}`.
  * Tính $h(2,1) = 3$, $h(1,2) = 1$.
  * Giả sử hệ thống chọn ngẫu nhiên ô `(2,1)`.
  * $\Delta E = h(2,1) - h(2,2) = 3 - 2 = 1 > 0$.
  * Xác suất chấp nhận: $P = e^{-1 / 857.38} \approx 0.999$.
  * Giả sử số ngẫu nhiên sinh ra là $r = 0.50$. Vì $r < P$ ($0.50 < 0.999$), **chấp nhận di chuyển tệ này**.
  * **Quyết định**: Chấp nhận di chuyển. Vị trí hiện tại cập nhật thành `(2,1)`.
  * Nhiệt độ mới: $T_4 = 857.38 \times 0.95 = 814.51$.

* **Bước 5 (từ (2,1))**:
  * Láng giềng hợp lệ: `{(3,1), (2,2)}`.
  * Giả sử chọn `(2,2)`.
  * $\Delta E = h(2,2) - h(2,1) = 2 - 3 = -1 < 0$.
  * **Quyết định**: Chấp nhận di chuyển. Vị trí hiện tại cập nhật thành `(2,2)`.
  * Nhiệt độ mới: $T_5 = 814.51 \times 0.95 = 773.78$.

* **Bước 6 (từ (2,2))**:
  * Láng giềng hợp lệ: `{(2,1), (1,2)}`.
  * Giả sử chọn `(1,2)` (ô Bậc thang).
  * Tính $h(1,2) = 1 + |2-2| = 1$.
  * $\Delta E = h(1,2) - h(2,2) = 1 - 2 = -1 < 0$.
  * **Quyết định**: Chấp nhận di chuyển. Vị trí hiện tại cập nhật thành `(1,2)`.
  * Nhiệt độ mới: $T_6 = 773.78 \times 0.95 = 735.09$.

* **Bước 7 (từ (1,2))**:
  * Láng giềng hợp lệ: `{(2,2), (1,3), (0,2)}` (ô `(1,1)` là lửa, ô `(1,3)` là nền).
  * Tính $h(0,2) = 0$ (Đích Phô mai).
  * Giả sử chọn `(0,2)`.
  * $\Delta E = h(0,2) - h(1,2) = 0 - 1 = -1 < 0$.
  * **Quyết định**: Chấp nhận di chuyển. Trạng thái hiện tại: `(0,2)` (Đích). Thuật toán kết thúc thành công (nhiệt độ giảm xuống $698.34 > T_{\min} = 400.0$).

---

### 3. Nhóm 5: Thỏa mãn ràng buộc (AC-3 CSP)

Để mô phỏng đầy đủ tính chất của **Level 5 (Sân Vườn)**, ta thiết kế riêng một bản đồ lưới $4 \times 4$ bao gồm các chướng ngại vật sân vườn (Tường rào), chú chó Spike tuần tra liên tục, và nhiệm vụ của Jerry là phải lập lịch di chuyển an toàn đến đích mà không bị Spike bắt được.

#### Thiết kế bản đồ 4x4 kiểu Sân Vườn:
```
      Cột 0      Cột 1      Cột 2      Cột 3
   +----------+----------+----------+----------+
Row 0 |  TƯỜNG   |    CỎ    |    CỎ    |  TƯỜNG   |
      |  (0,0)   |  (0,1)   |  (0,2)   |  (0,3)   |
   +----------+----------+----------+----------+
Row 1 |  TƯỜNG   |  Spike-1 |    CỎ    | Phô mai  |
      |  (1,0)   |  (1,1)   |  (1,2)   |  (1,3)   |
   +----------+----------+----------+----------+
Row 2 |  Jerry   |  Spike-0 |    CỎ    |  TƯỜNG   |
      |  (2,0)   |  (2,1)   |  (2,2)   |  (2,3)   |
   +----------+----------+----------+----------+
Row 3 |  TƯỜNG   |    CỎ    |  Spike-3 |  TƯỜNG   |
      |  (3,0)   |  (3,1)   |  (3,2)   |  (3,3)   |
   +----------+----------+----------+----------+
```

* **Vị trí xuất phát của Jerry**: `(2,0)` tại thời điểm $t = 0$.
* **Vị trí đích (Phô mai)**: `(1,3)` tại thời điểm $t = 4$ (Đường đi gồm $N = 4$ bước).
* **Tường rào (Wall)**: `(0,0)`, `(0,3)`, `(1,0)`, `(2,3)`, `(3,0)`, `(3,3)` (cấm đi vào).
* **Đường đi cỏ (Grass)**: Các ô đi được bình thường.
* **Lộ trình tuần tra của chó Spike**: Di chuyển tuần tra theo chu kỳ:
  $$\text{Lộ trình} = [(2,1), (1,1), (2,1), (3,2)]$$
  * Tại $t=0$: Spike đứng ở `(2,1)`
  * Tại $t=1$: Spike đứng ở `(1,1)`
  * Tại $t=2$: Spike đứng ở `(2,1)`
  * Tại $t=3$: Spike đứng ở `(3,2)`
  * Tại $t=4$: Spike quay lại `(2,1)`

#### Thiết lập bài toán CSP:
* **Các biến**: $\{X_0, X_1, X_2, X_3, X_4\}$ đại diện cho tọa độ của Jerry tại các thời điểm $t = 0, 1, 2, 3, 4$.
* **Hệ thống ràng buộc (Constraints)**:
  1. **Ràng buộc kề cạnh**: $X_{t+1} \in \text{Neighbors}(X_t) \cup \{X_t\}$ (Kiểm tra trong hàm `_satisfies_constraint` của AC-3 và `_is_consistent` của Backtracking).
  2. **Ràng buộc tránh né Spike**: $X_t \neq \text{spike\_pos}(t)$ (Kiểm tra trong `_init_domains` và `_is_consistent`).
  3. **Ràng buộc cắt tỉa Heuristic (Manhattan)**: $manhattan(X_t, (1,3)) \le 4 - t$ (Kiểm tra trong `_is_consistent`).

### Quá trình giải quyết bài toán theo đúng mã nguồn thực tế:

#### Bảng Trace chi tiết trạng thái Miền giá trị (Domains):

| Bước chạy | Lịch gán hiện tại (`assignment`) | Miền $D_0$ | Miền $D_1$ | Miền $D_2$ | Miền $D_3$ | Miền $D_4$ | Quyết định / Nhận xét |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **1. Khởi tạo** | `{}` | `{(2,0)}` | `{(0,1), (0,2), (1,2), (1,3), (2,0), (2,1), (2,2), (3,1), (3,2)}` | `{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,2), (3,1), (3,2)}` | `{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,1), (2,2), (3,1)}` | `{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,2), (3,1), (3,2)}` | Loại bỏ ô Spike tại mỗi thời điểm tương ứng |
| **2. AC-3 lần 1** | `{}` | `{(2,0)}` | `{(2,0), (2,1)}` | `{(2,0), (1,1), (3,1), (2,2)}` | `{(0,1), (1,1), (1,2), (2,0), (2,1), (2,2), (3,1)}` | `{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,2), (3,1), (3,2)}` | Lọc các ô không thỏa mãn tính kề cạnh |
| **3. Gán $X_1$** | `X0:(2,0), X1:(2,1)` | `{(2,0)}` | `{(2,1)}` | `{(1,1), (2,2)}` | `{(1,2)}` | `{(1,3)}` | Gán $X_1 = (2,1)$ (thỏa mãn $Manhattan \le 3$), AC-3 tự động co cụm các miền sau |
| **4. Gán $X_2$** | `... X1:(2,1), X2:(2,2)` | `{(2,0)}` | `{(2,1)}` | `{(2,2)}` | `{(1,2)}` | `{(1,3)}` | Gán $X_2 = (2,2)$ (thỏa mãn $Manhattan \le 2$), AC-3 giữ nguyên các miền sau |
| **5. Gán $X_3$** | `... X2:(2,2), X3:(1,2)` | `{(2,0)}` | `{(2,1)}` | `{(2,2)}` | `{(1,2)}` | `{(1,3)}` | Gán $X_3 = (1,2)$ (thỏa mãn $Manhattan \le 1$) |
| **6. Gán $X_4$** | `... X3:(1,2), X4:(1,3)` | `{(2,0)}` | `{(2,1)}` | `{(2,2)}` | `{(1,2)}` | `{(1,3)}` | Gán $X_4 = (1,3)$ (Đích), đạt điều kiện dừng, trả về đường đi. |

#### Bước 1: Khởi tạo miền giá trị ban đầu (`_init_domains`)
Code khởi tạo miền giá trị cho các ngày từ $t=0$ đến $t=4$ bằng cách lấy tất cả các ô cỏ không phải tường và loại trừ vị trí của Spike tại thời điểm tương ứng:
* $D_0 = \{(2,0)\}$ (Khóa cứng vị trí xuất phát)
* $D_1 = \{(0,1), (0,2), (1,2), (1,3), (2,0), (2,1), (2,2), (3,1), (3,2)\}$ (Loại bỏ ô Spike tại $t=1$ là `(1,1)`)
* $D_2 = \{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,2), (3,1), (3,2)\}$ (Loại bỏ ô Spike tại $t=2$ là `(2,1)`)
* $D_3 = \{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,1), (2,2), (3,1)\}$ (Loại bỏ ô Spike tại $t=3$ là `(3,2)`)
* $D_4 = \{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,2), (3,1), (3,2)\}$ (Loại bỏ ô Spike tại $t=4$ là `(2,1)`)

---

#### Bước 2: Chạy truyền lan nhất quán cung ban đầu (`_ac3` lần 1)
Trước khi tìm kiếm Backtracking, code gọi `_ac3` để lọc sơ bộ các ô không thỏa mãn tính kề cạnh giữa các ngày kế tiếp:
* **Lọc cung $(X_1, X_0)$**: Các ô trong $D_1$ phải kề/trùng với $D_0 = \{(2,0)\}$.
  * Trên lưới chỉ có `(2,0)` và `(2,1)` kề với `(2,0)`.
  * $\implies D_1 = \{(2,0), (2,1)\}$.
* **Lọc cung $(X_2, X_1)$**: Các ô trong $D_2$ phải kề/trùng với ít nhất một ô của $D_1 = \{(2,0), (2,1)\}$.
  * $\implies D_2 = \{(2,0), (1,1), (3,1), (2,2)\}$ (Các ô khác bị xóa).
* **Lọc cung $(X_3, X_2)$**: Các ô trong $D_3$ phải kề/trùng với ít nhất một ô của $D_2$.
  * $\implies D_3 = \{(0,1), (1,1), (1,2), (2,0), (2,1), (2,2), (3,1)\}$.
* **Lọc cung $(X_4, X_3)$**: Các ô trong $D_4$ phải kề/trùng với ít nhất một ô của $D_3$.
  * $\implies D_4$ giữ lại hầu hết các ô.

Kết quả miền giá trị sau khi AC-3 lần 1 chạy xong (Trả về `True`):
* $D_0 = \{(2,0)\}$
* $D_1 = \{(2,0), (2,1)\}$
* $D_2 = \{(2,0), (1,1), (3,1), (2,2)\}$
* $D_3 = \{(0,1), (1,1), (1,2), (2,0), (2,1), (2,2), (3,1)\}$
* $D_4 = \{(0,1), (0,2), (1,1), (1,2), (1,3), (2,0), (2,2), (3,1), (3,2)\}$

---

#### Bước 3: Tìm kiếm quay lui kết hợp duy trì nhất quán cung (`_backtrack_mac`)
Bắt đầu với `assignment = {0: (2,0)}` (Jerry ở $X_0 = (2,0)$).

##### 📍 Lượt 1: Xét biến tiếp theo $X_1$
1. **Sắp xếp thứ tự miền**: Sắp xếp $D_1 = \{(2,0), (2,1)\}$ theo Heuristic. Ô `(2,1)` có khoảng cách Manhattan tới đích ngắn hơn nên được xếp trước: `[(2,1), (2,0)]`.
2. **Thử gán $X_1 = (2,1)$**:
   * Kiểm tra `_is_consistent(1, (2,1), assignment)`:
     * Kề với vị trí trước đó `(2,0)` -> Đạt.
     * Tránh né Spike tại $t=1$ (`(1,1)`) -> Đạt.
     * Cắt tỉa Heuristic: $manhattan((2,1), (1,3)) = 3 \le 4 - 1 = 3$ -> Đạt!
     * $\implies$ Ô `(2,1)` hoàn toàn nhất quán.
3. **Cập nhật miền và truyền lan**:
   * Gán `assignment[1] = (2,1)`.
   * Khóa cứng miền mới: $new\_domains[1] = \{(2,1)\}$.
   * Gọi `_ac3` truyền lan hiệu ứng từ biến $X_1$ sang các biến còn lại:
     * Lọc $D_2$ theo $new\_domains[1] = \{(2,1)\}$: $D_2$ chỉ còn kề với `(2,1)` $\implies D_2 = \{(1,1), (2,2)\}$.
     * Lọc $D_3$ theo $D_2$: $D_3$ chỉ còn kề với `(1,1)` hoặc `(2,2)` $\implies D_3 = \{(1,2)\}$.
     * Lọc $D_4$ theo $D_3 = \{(1,2)\}$: $D_4$ chỉ còn kề với `(1,2)` $\implies D_4 = \{(1,3)\}$ (Đích Phô mai).
     * `_ac3` trả về `True` (không có miền nào bị rỗng).

##### 📍 Lượt 2: Xét biến tiếp theo $X_2$ (Miền hiện tại $D_2 = \{(1,1), (2,2)\}$)
1. **Sắp xếp thứ tự miền**: Sắp xếp miền $D_2 = \{(1,1), (2,2)\}$ theo Heuristic. Ô `(2,2)` có khoảng cách Manhattan tới đích ngắn hơn nên được xếp trước: `[(2,2), (1,1)]`.
2. **Thử gán $X_2 = (2,2)$**:
   * Kiểm tra `_is_consistent(2, (2,2), assignment)`:
     * Kề với vị trí trước đó $X_1 = (2,1)$ -> Đạt.
     * Tránh né Spike tại $t=2$ (Spike đứng ở `(2,1)`) -> Đạt (vì `(2,2) != (2,1)`).
     * Cắt tỉa Heuristic: $manhattan((2,2), (1,3)) = 2 \le 4 - 2 = 2$ -> Đạt!
     * $\implies$ Ô `(2,2)` hoàn toàn nhất quán.
3. **Cập nhật miền và truyền lan**:
   * Gán `assignment[2] = (2,2)`.
   * Khóa cứng miền mới: $new\_domains[2] = \{(2,2)\}$.
   * Gọi `_ac3` truyền lan hiệu ứng từ biến $X_2$ sang các biến chưa gán còn lại:
     * Lọc $D_3 = \{(1,2)\}$ theo $new\_domains[2] = \{(2,2)\}$: Ô `(1,2)` kề với `(2,2)` $\implies D_3$ giữ nguyên `{(1,2)}`.
     * Lọc $D_4 = \{(1,3)\}$ theo $D_3 = \{(1,2)\}$: Ô `(1,3)` kề với `(1,2)` $\implies D_4$ giữ nguyên `{(1,3)}`.
     * `_ac3` trả về `True` (không có miền nào bị rỗng).

##### 📍 Lượt 3: Xét biến tiếp theo $X_3$ (Miền hiện tại $D_3 = \{(1,2)\}$)
1. **Sắp xếp thứ tự miền**: Chỉ có một lựa chọn `[(1,2)]`.
2. **Thử gán $X_3 = (1,2)$**:
   * Kiểm tra `_is_consistent(3, (1,2), assignment)`:
     * Kề với vị trí trước đó $X_2 = (2,2)$ -> Đạt.
     * Tránh né Spike tại $t=3$ (Spike đứng ở `(3,2)`) -> Đạt (vì `(1,2) != (3,2)`).
     * Cắt tỉa Heuristic: $manhattan((1,2), (1,3)) = 1 \le 4 - 3 = 1$ -> Đạt!
     * $\implies$ Ô `(1,2)` hoàn toàn nhất quán.
3. **Cập nhật miền và truyền lan**:
   * Gán `assignment[3] = (1,2)`.
   * Khóa cứng miền mới: $new\_domains[3] = \{(1,2)\}$.
   * Gọi `_ac3` truyền lan hiệu ứng từ biến $X_3$ sang các biến chưa gán còn lại:
     * Lọc $D_4 = \{(1,3)\}$ theo $new\_domains[3] = \{(1,2)\}$: Ô `(1,3)` kề với `(1,2)` $\implies D_4$ giữ nguyên `{(1,3)}`.
     * `_ac3` trả về `True` (không bị rỗng).

##### 📍 Lượt 4: Xét biến tiếp theo $X_4$ (Miền hiện tại $D_4 = \{(1,3)\}$)
1. **Sắp xếp thứ tự miền**: Chỉ có một lựa chọn `[(1,3)]`.
2. **Thử gán $X_4 = (1,3)$**:
   * Kiểm tra `_is_consistent(4, (1,3), assignment)`:
     * Kề với vị trí trước đó $X_3 = (1,2)$ -> Đạt.
     * Tránh né Spike tại $t=4$ (Spike tuần tra về `(2,1)`) -> Đạt (vì `(1,3) != (2,1)`).
     * Cắt tỉa Heuristic: $manhattan((1,3), (1,3)) = 0 \le 4 - 4 = 0$ -> Đạt!
     * $\implies$ Ô `(1,3)` hoàn toàn nhất quán.
3. **Kiểm tra điều kiện dừng**:
   * Gán `assignment[4] = (1,3)`.
   * Chiều dài assignment đã đạt $5$ (từ $t=0$ đến $t=4$).
   * Vị trí cuối cùng $X_4 = (1,3)$ trùng khớp với Phô mai (`cheese_pos`).
   * Thuật toán kết thúc thành công và trả về đường đi tìm được:
     $$(2,0) \to (2,1) \to (2,2) \to (1,2) \to (1,3)$$

#### 📈 Nhận xét về sự phối hợp giữa AC-3 và Backtracking trong code:
Mã nguồn thực tế khởi tạo miền giá trị rất rộng. Nhưng nhờ sự phối hợp nhịp nhàng:
1. **AC-3 lọc sớm** trước khi tìm kiếm để loại bỏ các ô xa lạ.
2. **Backtracking gán thử** kết hợp kiểm tra Heuristic chặt chẽ trong `_is_consistent`.
3. **MAC (Duy trì nhất quán cung)** chạy `_ac3` ngay sau mỗi bước gán thử để lan truyền hiệu ứng và lập tức ép các miền giá trị sau đó tự động co cụm về duy nhất 1 ô.
Nhờ vậy, thuật toán chạy cực kỳ nhanh và tìm được đường đi tối ưu tuyệt đối mà không gặp phải bất kỳ bước thử sai nào ở các nhánh dưới.

---
*Bản cập nhật này giúp bài báo cáo của bạn đồng nhất, trực quan và thể hiện rõ nét lý thuyết các thuật toán AI.*

