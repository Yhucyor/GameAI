# 📚 PROJECT OVERVIEW – GameAI (Jerry vs Tom)

## 🎮 Giới thiệu mô‑đun

**GameAI** là một dự án mô phỏng trò chơi 2‑D phong cách *Tom & Jerry* được xây dựng bằng **Python** và **Pygame**.  
- **Jerry** là nhân vật chính, cố gắng lấy được **phô mai** và tới **cửa ra** của mỗi level.
- **Tom** và các kẻ thù khác (vacuum boss, enemy adversarial, …) sẽ **chặn** Jerry, gây **điểm thương** hoặc **đánh bại** anh ta.
- Mỗi level được mô tả bằng một file **JSON** (`maps/level_X.json`) chứa lưới (grid), các tile, vị trí các thực thể và các zone đặc biệt (fog of war, spike patrol, …).
- Engine (`src/core/game_engine.py`) quản lý **luật trò chơi**, **trạng thái** (`GameState`), và **di chuyển** các thực thể.
- Giao diện được vẽ bằng `src/ui/renderer.py` kết hợp với `pygame`.

## 🧠 Khái niệm “Jerry vs Tom” trong AI

Dự án được thiết kế để **giảng dạy** và **thực hành** các thuật toán AI truyền thống:
- **Search trên đồ thị** (BFS, DFS, UCS, A*, Greedy, IDA*).
- **Local search** (Hill Climbing, Simulated Annealing, Beam Search).
- **Môi trường không chắc chắn** (No‑Observation, Partial‑Observable, AND‑OR Search).
- **CSP** (Backtracking, Forward‑Checking, AC‑3).
- **Adversarial Search** (Minimax, Alpha‑Beta, Expectimax).

Mỗi thuật toán được triển khai dưới dạng **agent** trong `src/agents/algorithms/` và có thể được **kích hoạt** trong game bằng phím **F1** (chọn thuật toán) và **F3/F4** (chạy AI / Auto‑Follow).

## 🎯 Mục tiêu học AI trong dự án này

| Mục tiêu | Nội dung chi tiết | Kết quả mong đợi |
|----------|-------------------|------------------|
| 1. Hiểu **Game Engine** | Nắm cách `GameState` được tạo, cách `GameEngine.step` cập nhật trạng thái, cách **boss** di chuyển. | Có thể viết một level mới hoặc chỉnh sửa luật (ví dụ thêm bẫy). |
| 2. Hiểu **AI Interface** | Biết `SearchAgentBase` / `AdversarialAgentBase`, cách `AIEvaluator.run` gọi `agent.get_action`. | Tự tạo một agent mới và tích hợp vào UI. |
| 3. Nắm **thuật toán tìm kiếm** | BFS, DFS, A*, Minimax, Alpha‑Beta, v.v. – cách triển khai, ưu nhược điểm, độ phức tạp. | So sánh độ nhanh, số node, độ dài đường qua **benchmark**. |
| 4. Thực hành **đánh giá hiệu năng** | Chạy `benchmark/benchmark_runner.py`, đọc CSV, vẽ biểu đồ, phân tích kết quả. | Biết lựa chọn thuật toán phù hợp cho từng loại level. |
| 5. Áp dụng **unit testing** | Viết test cho engine, agents, AI evaluator bằng `pytest`. | Đảm bảo mã không bị regression khi mở rộng. |
| 6. Khả năng **mở rộng** | Thêm level, sprite, âm thanh, hoặc thuật toán mới. | Đóng góp vào repository (fork, PR) một cách chuẩn. |

## 📂 Cấu trúc thư mục (tóm tắt)
```
GameAI/
├─ assets/                 # Sprite, UI, âm thanh
├─ benchmark/              # Benchmark runner & kết quả
├─ maps/                   # Các level JSON
├─ src/                    # Core, UI, Agents
│   ├─ core/               # Engine, state, AI evaluator, controller
│   ├─ ui/                 # Renderer, menu, sound manager
│   └─ agents/algorithms/  # 6 nhóm thuật toán AI
├─ tests/                  # Kiểm thử unit
├─ PROJECT_OVERVIEW.md     # (Bạn đang đọc) – Giới thiệu dự án
├─ README.md               # Hướng dẫn cài đặt, chạy, phím tắt
├─ requirements.txt        # Dependencies
└─ ASSETS_INTEGRATION_SUMMARY.md # Tóm tắt assets
```

## 🚀 Bắt đầu nhanh (Quick‑Start)
```powershell
# 1. Cài Python >=3.10 và phụ thuộc
python -m pip install -r requirements.txt

# 2. Chạy trò chơi (manual control)
python -m src.core.app_controller

# 3. Khám phá AI (F1 → chọn thuật toán, F3 → chạy, F4 → auto‑follow)
```

---

*File này được tạo để cung cấp **cái nhìn tổng quan** cho người mới bắt đầu, đồng thời liệt kê **mục tiêu học AI** khi làm việc với dự án.*
