# GameAI – Trò chơi Jerry vs Tom (Python)

## 📖 Giới thiệu

**GameAI** là một dự án mô phỏng trò chơi nền 2D (Jerry cố gắng lấy phô mai, Tom và các kẻ thù khác cố ngăn cản).  
Dự án được thiết kế để:
- Giúp người mới học lập trình, thuật toán AI và cấu trúc phần mềm hiểu cách xây dựng một game engine đơn giản.
- Cung cấp các **thuật toán tìm kiếm** (BFS, DFS, A*, Minimax, Alpha‑Beta, Expectimax, Simulated Annealing, …) để so sánh hiệu năng trong cùng một môi trường.
- Được viết hoàn toàn bằng **Python 3** và sử dụng **Pygame** cho giao diện.

> **Lưu ý:** Toàn bộ tài liệu và hướng dẫn dưới đây đều được viết bằng tiếng Việt vì người dùng yêu cầu.

---

## 💻 Yêu cầu môi trường

- Windows 10/11 (hoặc Linux/macOS nếu bạn muốn tự biên dịch).  
- Python **>= 3.10** (khuyến nghị 3.12).
- Các gói Python được liệt kê trong `requirements.txt`:
  - `pygame`
  - `numpy`
  - `pandas`
  - `matplotlib`
  - `tqdm`
  - `tabulate`

---

## 🚀 Cài đặt nhanh

```powershell
# 1. Chuyển tới thư mục dự án
cd d:\Tom_and_Jerry\GameAI

# 2. Kiểm tra phiên bản Python
python --version   # phải >= 3.10

# 3. Cài các phụ thuộc
python -m pip install -r requirements.txt
```

Nếu gặp lỗi về `pygame` trên Windows, hãy chắc chắn đã cài **Microsoft Visual C++ Build Tools**.

---

## 📂 Cấu trúc thư mục

```
GameAI/
├─ assets/                 # Hình ảnh sprite, âm thanh, hình nền UI
├─ benchmark/              # Công cụ benchmark & kết quả CSV/PNG
│   ├─ benchmark_runner.py
│   └─ benchmark_results.csv
├─ maps/                   # Các file JSON mô tả level
├─ src/                    # Mã nguồn chính
│   ├─ core/               # Engine, state, AI evaluator
│   │   ├─ action.py
│   │   ├─ game_state.py
│   │   ├─ game_engine.py
│   │   ├─ boss_logic.py
│   │   └─ ai_evaluator.py
│   ├─ agents/             # Thuật toán AI (các nhóm 1‑6)
│   │   ├─ algorithms/     # Mỗi nhóm một thư mục con
│   │   │   ├─ group_1_2_search/
│   │   │   ├─ group_3_local_search/
│   │   │   ├─ group_4_complex_env/
│   │   │   ├─ group_5_csp/
│   │   │   └─ group_6_adversarial_search/
│   │   └─ __init__.py
│   ├─ ui/                 # Renderer, menu, âm thanh
│   │   ├─ renderer.py
│   │   ├─ menu_renderer.py
│   │   └─ sound_manager.py
│   └─ core/app_controller.py   # Vòng game chính, UI state machine
├─ tests/                  # Kiểm thử unit với pytest
├─ docs/                   # (Không bắt buộc) các tài liệu chi tiết
├─ ASSETS_INTEGRATION_SUMMARY.md   # Tóm tắt assets cho mỗi level
├─ README.md               # <--- File này (đang chỉnh sửa)
└─ requirements.txt
```

---

## 🎮 Chạy trò chơi

### 1. Chế độ **Manual** (điều khiển bằng bàn phím)
```powershell
python -m src.core.app_controller
```
- Các phím chính:
  - ⬆️⬇️⬅️➡️ : di chuyển Jerry.
  - **Space**: nhảy (nếu level hỗ trợ).
  - **F1**: chuyển thuật toán AI (khi ở chế độ AI).
  - **F3**: chạy AI một lần và hiển thị visited cells + path.
  - **F4**: bật **Auto‑Follow** – Jerry sẽ tự động di chuyển theo đường AI đã tính.
  - **Esc**: thoát.

### 2. Chế độ **AI Visualizer**
- Khi chọn **Play** → **AI**, nhấn **F3** để AI tính toán hành động và **F4** để Jerry tự động di chuyển theo đường đã tính.
- Các thuật toán được liệt kê trong menu (bên trái) và có thể chuyển bằng **F1**.

---

## 🧠 Các thuật toán AI có trong dự án

| Nhóm | Thuật toán | Tệp nguồn | Mô tả ngắn |
|------|------------|-----------|------------|
| **1‑2** | BFS, DFS, UCS, A*, Greedy, IDA* | `agents/algorithms/group_1_2_search/` | Tìm kiếm trên đồ thị, dùng để so sánh độ sâu, chi phí và heuristic. |
| **3**   | Hill Climbing, Simulated Annealing, Local Beam Search | `agents/algorithms/group_3_local_search/` | Các thuật toán **local search** (có tính ngẫu nhiên). |
| **4**   | No‑Observation, Partial‑Observable, AND‑OR Search | `agents/algorithms/group_4_complex_env/` | Xử lý môi trường không đầy đủ thông tin hoặc có nhiều kết quả. |
| **5**   | Backtracking CSP, Forward‑Checking CSP, AC‑3 CSP | `agents/algorithms/group_5_csp/` | Giải quyết các bài toán **Constraint Satisfaction**. |
| **6**   | Minimax, Alpha‑Beta, Expectimax | `agents/algorithms/group_6_adversarial_search/` | Thuật toán đối thủ (đánh giá minimax, pruning, và kỳ vọng). |

Bạn có thể **thêm** thuật toán mới bằng cách tạo file trong thư mục phù hợp, kế thừa lớp base (`SearchAgentBase` hoặc `AdversarialAgentBase`) và đăng ký trong `AppController._update_algorithm_for_level`.

---

## 📊 Benchmark (đánh giá hiệu năng)

File `benchmark/benchmark_runner.py` sẽ:
1. Chạy **tất cả 18 thuật toán** trên `maps/level_6.json`.
2. Đo thời gian, số node mở rộng, chiều dài đường (path length).
3. Lưu kết quả vào `benchmark/benchmark_results.csv` và sinh 3 biểu đồ PNG:
   - `benchmark_time.png`
   - `benchmark_nodes.png`
   - `benchmark_path.png`

**Chạy Benchmark**:
```powershell
python benchmark/benchmark_runner.py
```
Bạn sẽ thấy một màn hình tổng kết với các thống kê và biểu đồ.

---

## 🖼️ Assets & Maps

- **Sprites**: nằm trong `assets/` (Jerry, Tom, enemies, tiles, UI).  
- **Sound**: `assets/sfx/` và `assets/music/`.  
- **Maps**: mỗi level là một file JSON trong `maps/`.  
  - Các trường quan trọng: `grid`, `entities`, `zones`, `env_params`.
  - Để **thêm level mới**, sao chép một file JSON hiện có, đổi `width`, `height`, và cập nhật `entities`/`zones`.

**ASSETS_INTEGRATION_SUMMARY.md** chứa bảng tóm tắt số lượng sprite, âm thanh và tile cho mỗi level – tham khảo khi muốn thay đổi hoặc mở rộng nội dung.

---

## 🤝 Đóng góp (Contribution)

1. Fork repository.
2. Tạo một **branch** mới cho tính năng hoặc sửa lỗi:
   ```powershell
   git checkout -b feature/my-new-agent
   ```
3. Viết code, **đảm bảo** mọi test vẫn **pass** (`pytest`).
4. Commit với thông điệp mô tả chi tiết.
5. Tạo Pull Request, mô tả thay đổi và cập nhật tài liệu (README, PROJECT_EXPLANATION.md, hoặc ASSETS_INTEGRATION_SUMMARY.md) nếu cần.

> **Quy tắc**: Không thay đổi giao diện người dùng mà không cập nhật tài liệu UI. Mỗi thuật toán mới cần được đăng ký trong `AppController._update_algorithm_for_level` và có test unit trong `tests/`.

---

## 📄 License

Dự án được cấp phép **MIT License** – bạn có thể sao chép, sửa đổi và phân phối phần mềm tự do, nhưng phải giữ lại thông báo bản quyền trong mọi bản sao.

---

## 📚 Tài liệu tham khảo & Học thêm

- `PROJECT_OVERVIEW.md` – Hướng dẫn tổng quan cho người mới.
- `PROJECT_EXPLANATION.md` – Giải thích chi tiết từng file (các module core, UI, agents).
- `README.md` (đây) – Hướng dẫn cài đặt, chạy, cấu trúc và cách đóng góp.
- Các bài giảng về **AI search** (A*, Minimax, Simulated Annealing) trên Coursera / edX để hiểu sâu hơn thuật toán.

---

**Chúc bạn khám phá và học tập vui vẻ!** 🎉
