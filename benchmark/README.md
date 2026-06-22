# AI Algorithms Benchmark

Thư mục này chứa kết quả Benchmark (đánh giá hiệu năng) của toàn bộ 19 thuật toán tìm kiếm đang có trong dự án **GameAI**.

## Quy trình Đánh giá
- **Map sử dụng**: `level_6.json` (Nhà Kho). Đây là map phức tạp với cả không gian rộng, bẫy, và Boss đối kháng (Tom).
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
- **A\*** và **IDA\*** thể hiện ưu điểm vượt trội: Vừa tìm được đường đi ngắn nhất, vừa tối ưu được bộ nhớ nhờ Heuristic.
- **Greedy** duyệt ít Node nhất và nhanh nhất, nhưng đường đi bị dài hơn mức cần thiết (suboptimal).
- **IDS** tìm được đường đi tối ưu nhưng tốc độ rất chậm do phải duyệt lại liên tục.
- **Hill Climbing** và **Simulated Annealing** bị kẹt ở "Local Minima" do gặp tường, chứng tỏ các thuật toán Local Search cơ bản không phù hợp cho dạng bản đồ dích dắc.
- **AND-OR Search** giải quyết tốt môi trường không xác định.
- **Backtracking CSP, Forward Checking, AC-3** tìm được đường đi rất hiệu quả nhờ áp dụng kỹ thuật cắt tỉa (pruning) và đảm bảo an toàn với bẫy và lính gác.
- **Minimax, Alpha-Beta Pruning, Expectimax**: Mặc dù tỷ lệ Success Rate ghi nhận 100% nhưng thực tế đường đi của các thuật toán này đều dừng ở mức **50 bước** (chưa chạm tới đích). Lý do là đây là các thuật toán đối kháng tính toán từng bước (Step-by-step), và giới hạn mô phỏng (simulation loop) của Benchmark `benchmark_runner.py` đang chặn ở mức `max_steps = 50`. Các thuật toán này có xu hướng đi vòng vèo để né tránh sự truy đuổi của Boss Tom nên cần số bước nhiều hơn 50 để có thể tới đích một cách an toàn.
