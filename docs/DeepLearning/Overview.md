# 🗺️ Lộ trình Học và Đọc Code Dự án GameAI (Tom & Jerry)

> [!TIP]
> **Chào bạn!** Để có thể hiểu tường tận và sâu sắc toàn bộ code của dự án, tôi đã xem xét cấu trúc mã nguồn và thiết kế một **Learning Plan** chi tiết. Dự án này được tổ chức rất tốt, phân tách rõ ràng giữa **Core Game (Logic)**, **UI (Giao diện hiển thị)**, và **AI Agents (Thuật toán trí tuệ nhân tạo)**. Bạn nên đọc theo thứ tự từ nền tảng lên mức độ phức tạp.

Dưới đây là kế hoạch chi tiết từng bước (Phase) dành cho bạn. Bạn có thể đánh dấu `[x]` vào các ô trống khi hoàn thành để theo dõi tiến độ!

---

## 📍 Phase 1: Nắm bắt bức tranh tổng thể (Overview)

> [!NOTE]
> **Mục tiêu:** Trước khi đi sâu vào các dòng code, hãy hiểu dự án có những thành phần nào và vận hành ra sao ở mức khái quát nhất.

- [ ] 📖 **Đọc** [PROJECT_EXPLANATION_DETAILED.md](file:///d:/Tom_and_Jerry/GameAI/PROJECT_EXPLANATION_DETAILED.md): Đọc kĩ file này vì nó liệt kê chi tiết nhiệm vụ của từng file và thư mục trong dự án.
- [ ] 📖 **Khám phá `docs/`**: Đọc lướt qua các file (đặc biệt là `MASTER_DOCUMENTATION.md` và `PEAS.md`) để hiểu bài toán AI mà game đang giải quyết. Xem kiến trúc lớp thông qua `class_diagram.mmd` (nếu có công cụ hỗ trợ).
- [ ] 🗺️ **Xem cấu trúc Map**: Mở xem thử một file bản đồ trong `maps/` (ví dụ: `level_1.json`) để biết cấu trúc cấu tạo nên một màn chơi (bao gồm `grid`, `entities`, và `zones`).

---

## 📍 Phase 2: Khám phá "Trái tim" của Game (Core Logic)

> [!IMPORTANT]
> **Mục tiêu:** Đi vào thư mục `src/core/`. Đây là trung tâm đầu não, nơi quyết định mọi quy luật vật lý và hành vi trong trò chơi.

Hãy đọc theo trình tự sau để dễ tiếp thu nhất:

| File Code | Vai trò & Chức năng | Trạng thái |
|:---|:---|:---:|
| 🕹️ [action.py](file:///d:/Tom_and_Jerry/GameAI/src/core/action.py) | Nơi định nghĩa các hành động (`Up`, `Down`, `Jump`, v.v.). Đây là phương tiện giao tiếp giữa người chơi/AI và Game Engine. | [ ] |
| 📦 [game_state.py](file:///d:/Tom_and_Jerry/GameAI/src/core/game_state.py) | **Rất quan trọng!** Lưu trữ trạng thái màn chơi tại một thời điểm (Vị trí Jerry, Tom...). <br>*Lưu ý:* Cấu trúc này là bất biến (`immutable`), nghĩa là mỗi khi di chuyển nó sẽ sinh ra một bản sao mới. Đây là cốt lõi để các thuật toán AI chạy mô phỏng mà không làm hỏng game thực tế. | [ ] |
| 👾 [boss_logic.py](file:///d:/Tom_and_Jerry/GameAI/src/core/boss_logic.py) | Định nghĩa quy luật di chuyển của kẻ thù (như Tom). | [ ] |
| ⚙️ [game_engine.py](file:///d:/Tom_and_Jerry/GameAI/src/core/game_engine.py) | Cốt lõi trò chơi. Đọc hàm `__init__` để xem cách load JSON map, và hàm `step()` để hiểu điều gì xảy ra sau mỗi lượt đi (rơi do trọng lực, va chạm, win/lose). | [ ] |

---

## 📍 Phase 3: Hệ thống Controller và Giao diện (UI)

> [!NOTE]
> **Mục tiêu:** Tìm hiểu cách Game tương tác với người dùng và vẽ hình ảnh ra màn hình.

- [ ] 🎮 [src/core/app_controller.py](file:///d:/Tom_and_Jerry/GameAI/src/core/app_controller.py): File điều phối chính. Quản lý các State Machine (Ví dụ: `Menu`, `Chọn level`, hay `Đang chơi`). Nhận sự kiện phím/chuột để điều khiển Game Engine.
- [ ] 🎨 **Thư mục `src/ui/`**: 
  - [renderer.py](file:///d:/Tom_and_Jerry/GameAI/src/ui/renderer.py): Khám phá cách thư viện `Pygame` được sử dụng để vẽ bản đồ, load sprite và vẽ đường đi của AI.
  - [sound_manager.py](file:///d:/Tom_and_Jerry/GameAI/src/ui/sound_manager.py): Cách âm thanh được tải và phát ra.

---

## 📍 Phase 4: Bộ não AI - Thuật toán (The Meat of GameAI)

> [!IMPORTANT]
> **Mục tiêu:** Khám phá phần tinh túy nhất của môn học AI. Bắt đầu từ file đánh giá rồi mới đi sâu vào từng thuật toán trong `src/agents/algorithms/`.

- [ ] ⚖️ [ai_evaluator.py](file:///d:/Tom_and_Jerry/GameAI/src/core/ai_evaluator.py): Chịu trách nhiệm nhận thuật toán AI, cung cấp `game_state`, nhận lại đường đi (`path`) và đo lường hiệu năng (số node mở rộng, thời gian).

**Đọc các Agent theo độ khó tăng dần:**

| Nhóm Thuật Toán | Các file tiêu biểu | Mô tả ngắn |
|:---|:---|:---|
| 🔍 **Search Cơ bản**<br>(Nhóm 1 & 2) | `bfs_agent.py`<br>`a_star_agent.py` | Đọc nhóm này trước. Hiểu cách dùng `game_state.get_neighbors()` để sinh cây trạng thái và lưu tập `visited`. |
| 🏔️ **Local Search**<br>(Nhóm 3) | `simulated_annealing_agent.py`<br>`local_beam_search_agent.py` | Các thuật toán tối ưu hóa cục bộ, đi tìm đỉnh đồi. |
| 🌫️ **Complex Env**<br>(Nhóm 4) | (Các file trong nhóm 4) | Xử lý môi trường thiếu thông tin, không chắc chắn. |
| 🧩 **CSP**<br>(Nhóm 5) | (Các file trong nhóm 5) | Giải quyết bài toán bằng cách thỏa mãn ràng buộc (Backtracking, AC3). |
| ⚔️ **Adversarial**<br>(Nhóm 6) | `minimax_agent.py`<br>`alpha_beta_agent.py` | Thuật toán đối kháng. AI tính toán nước đi tối ưu khi đối mặt với kẻ thù di chuyển liên tục như Tom. |

---

## 📍 Phase 5: Testing và Đánh giá (Benchmark)

> [!NOTE]
> **Mục tiêu:** Tìm hiểu cách dự án đảm bảo tính đúng đắn và đánh giá sức mạnh của AI.

- [ ] 🧪 **Thư mục `tests/`**: Đọc các file như `test_game_engine.py`. Các unit test định nghĩa hành vi đúng của Game (ví dụ: chạm bẫy -> mất máu). Đọc test giúp hiểu rõ cách sử dụng (`use-case`) của các hàm.
- [ ] 📊 [benchmark_runner.py](file:///d:/Tom_and_Jerry/GameAI/benchmark/benchmark_runner.py): Đoạn code tự động chạy vòng lặp cho tất cả 18 thuật toán, ghi kết quả ra CSV và vẽ biểu đồ. Rất hữu ích khi cần viết báo cáo.

---

## 💡 Lời khuyên để học hiệu quả

1. **Thực hành với Debugger:** Mở file [game_engine.py](file:///d:/Tom_and_Jerry/GameAI/src/core/game_engine.py), đặt một vài lệnh `print()` hoặc Breakpoint trong hàm `step()`. Chạy thử game với chế độ *Manual* để tận mắt thấy `state` thay đổi thế nào sau mỗi bước.
2. **Thử nghiệm mã nguồn:** Hãy thử sửa đổi một Agent! Ví dụ, bạn có thể tinh chỉnh lại hàm Heuristic trong `a_star_agent.py` và chạy thử để so sánh kết quả.

> Chúc bạn có những giờ phút học tập và khám phá code thật hiệu quả và thú vị! 🚀
