# AI Algorithms Benchmark

Thư mục này chứa kết quả Benchmark (đánh giá hiệu năng) của toàn bộ 10 thuật toán tìm kiếm đang có trong dự án **GameAI**.

## Quy trình Đánh giá
- **Map sử dụng**: `level_1.json` (15x15 Bếp Lửa). 
- Môi trường tĩnh, có vật cản và bẫy (cost >= 3.0). Các thuật toán sẽ tự động né bẫy nhờ `get_neighbors()`.
- **Thông số đo lường**:
  - `Success Rate`: Tỷ lệ tìm thấy đường đi tới mục tiêu.
  - `Execution Time`: Tốc độ chạy (mili-giây).
  - `Nodes Expanded`: Tổng số ô đã đưa vào bộ nhớ để duyệt (đánh giá độ cồng kềnh).
  - `Path Length`: Chiều dài của đường đi tìm được (đánh giá độ tối ưu).

## Kết Quả Thô
Xem chi tiết file: [benchmark_results.csv](benchmark_results.csv)

## Biểu Đồ
*Lưu ý: Biểu đồ nền trắng để dễ dàng copy vào báo cáo.*

### 1. Thời Gian Thực Thi
![Execution Time](benchmark_time.png)

### 2. Số Node Đã Duyệt
![Nodes Expanded](benchmark_nodes.png)

### 3. Độ Dài Đường Đi
![Path Length](benchmark_path.png)

## Nhận Xét
- **A\*** và **IDA\*** thể hiện ưu điểm vượt trội: Vừa tìm được đường đi ngắn nhất (24 bước), vừa tối ưu được bộ nhớ nhờ Heuristic.
- **Greedy** duyệt ít Node nhất và nhanh nhất, nhưng đường đi bị dài hơn mức cần thiết (suboptimal).
- **IDS** tìm được đường đi tối ưu nhưng tốc độ rất chậm do phải duyệt lại liên tục.
- **Hill Climbing** và **Simulated Annealing** bị kẹt ở "Local Minima" do gặp tường, chứng tỏ các thuật toán Local Search cơ bản không phù hợp cho dạng bản đồ dích dắc.
