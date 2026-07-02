# 📚 Giải thích chi tiết toàn bộ các file trong dự án **GameAI**

---

## 📁 Cấu trúc thư mục gốc
```
GameAI/
├─ assets/                 # Hình ảnh sprite, âm thanh, UI, background
├─ benchmark/              # Công cụ benchmark, kết quả CSV/PNG
├─ maps/                   # Các file JSON mô tả level
├─ src/                    # Mã nguồn chính (core, agents, ui)
├─ tests/                  # Kiểm thử unit với pytest
├─ docs/ (optional)        # Tài liệu mở rộng
├─ ASSETS_INTEGRATION_SUMMARY.md   # Tóm tắt assets cho mỗi level
├─ README.md               # Tài liệu khởi động & hướng dẫn (đã tạo ở trên)
├─ requirements.txt        # Danh sách phụ thuộc pip
└─ PROJECT_EXPLANATION_DETAILED.md   # <--- File này (chi tiết toàn bộ file)
```
---

## 🗂️ Thư mục `assets/`
| File/Thư mục | Mô tả |
|---|---|
| `assets/sprites/` | Các sprite PNG cho **Jerry**, **Tom**, **Enemies**, **Cheese**, **Door**, **Tiles** (floor, wall, trap, fog). |
| `assets/ui/` | Các hình ảnh UI: nút Play, Exit, Back, các biểu tượng HUD, background menu. |
| `assets/sfx/` | Âm thanh **sound effects** (jump.wav, scan.wav, eat.wav, death.wav, …). |
| `assets/music/` | Nhạc nền **background music** cho menu và gameplay (bgm_menu.mp3, bgm_game.mp3). |

> Để thay đổi sprite hoặc âm thanh, chỉ cần thay thế file PNG/MP3 trong thư mục tương ứng và **reload** level (khởi động lại game).  
> Các assets được tải trong `src/ui/renderer.py` và `src/ui/sound_manager.py`.

---

## 📊 Thư mục `benchmark/`
| File | Mô tả |
|---|---|
| `benchmark/benchmark_runner.py` | Chạy **tất cả 18 thuật toán** trên level 6, đo thời gian, số node mở rộng, độ dài đường. Kết quả được ghi vào `benchmark_results.csv` và sinh 3 biểu đồ PNG: `benchmark_time.png`, `benchmark_nodes.png`, `benchmark_path.png`. |
| `benchmark/benchmark_results.csv` | Kết quả CSV chứa các cột: `algorithm`, `elapsed_ms`, `nodes_expanded`, `path_length`, `success`. |
| `benchmark/benchmark_time.png` | Biểu đồ thời gian thực thi các thuật toán. |
| `benchmark/benchmark_nodes.png` | Biểu đồ số node mở rộng. |
| `benchmark/benchmark_path.png` | Biểu đồ độ dài đường (số bước) cho mỗi thuật toán. |
| `benchmark/visualize_level1.py` (nếu có) | Script demo vẽ một level mà không chạy vòng game; hữu ích cho debug assets. |

---

## 🗺️ Thư mục `maps/`
Mỗi file `.json` mô tả một **level**.

### Cấu trúc mẫu (được dùng trong `src/core/game_engine.py`)
```json
{
  "width": 15,
  "height": 15,
  "grid": [ [ {"type": "floor", "walkable": true, "cost": 1}, … ], … ],
  "entities": [
    {"id": "jerry", "type": "jerry", "x": 1, "y": 2},
    {"id": "cheese", "type": "cheese", "x": 13, "y": 13},
    {"id": "door", "type": "door", "x": 0, "y": 0, "properties": {"target_map": "level_2.json"}},
    {"id": "tom1", "type": "tom", "x": 5, "y": 5, "properties": {"hp": 3}}
  ],
  "zones": [
    {"type": "fog_of_war", "area": [[3,4],[3,5]]},
    {"type": "spike_patrol_path", "path": [[6,6],[6,7],[6,8]]}
  ],
  "env_params": {"gravity": true, "wind_chance": 0.2}
}
```
- **grid**: Mảng 2‑D chứa các **tile** (floor, wall, trap, fog). Mỗi tile có `walkable` và `cost`.
- **entities**: Các thực thể chính – Jerry, Cheese, Door, các kẻ thù (Tom, VacuumBoss, …). Mỗi thực thể có `id`, `type`, vị trí `(x, y)` và các thuộc tính tùy loại.
- **zones**: Các khu vực đặc biệt như **fog_of_war** (ông mây mù), **spike_patrol_path** (đường di chuyển của chông). Các zone này được `GameEngine` đọc để áp dụng hiệu ứng.
- **env_params**: Các tham số môi trường (gravity, wind, …) ảnh hưởng tới physics.

---

## 🧩 Thư mục `src/`
### 1️⃣ `src/core/`
| File | Mô tả chi tiết |
|---|---|
| **`action.py`** | Định nghĩa **Enum `Action`**: `UP, DOWN, LEFT, RIGHT, JUMP, JUMP_LEFT, JUMP_RIGHT, STAY, SCAN, …`. Các module khác import enum này để truyền hành động giữa UI và engine. |
| **`game_state.py`** | Định nghĩa **immutable dataclass `GameState`**. Chứa toàn bộ thông tin về trạng thái hiện tại (vị trí Jerry, HP, enemies, walls, cheese, fog, cost, turn, …). Các phương thức `apply_*` trả về **bản sao mới** của state, giúp AI search không gây side‑effects. |
| **`boss_logic.py`** | Hàm `move(state, boss_type, position)` quyết định hành vi của các boss (Tom, VacuumBoss, EnemyAdversarial). Dựa vào `state.get_neighbors` và logic chase/random. |
| **`game_engine.py`** | Trung tâm **engine**:
- `__init__(map_path)`: Đọc file JSON, tạo `GameState`.
- `step(action, apply_scroll=False) -> GameState`: Xử lý một lượt chơi (di chuyển Jerry, xử lý bẫy, di chuyển kẻ thù, scroll, win/lose).  
- Các helper nội bộ (`_effective_action`, `_step_grid`, `_step_platformer`, `_apply_trap_damage`, `_move_enemies`, `_scroll_state`, …) thực hiện các quy tắc game. |
| **`ai_evaluator.py`** | Lớp tĩnh **`AIEvaluator`** có phương thức `run(algo_name, state, engine)`. Tạo một **agent** dựa trên tên, lặp tới khi thắng/ thua, trả về `Result` (tên thuật toán, path, visited_log, success, elapsed_ms). |
| **`app_controller.py`** | **Controller** chính – vòng lặp game, quản lý **state machine** UI (`MAIN_MENU`, `MAP_SELECT`, `PLAYING_MANUAL`, `PLAYING_AI`).  
- Xử lý sự kiện (phím, chuột).  
- Khởi tạo `GameEngine`, `Renderer`, `SoundManager`.  
- Cung cấp các phím tắt **F1** (chuyển thuật toán), **F3** (chạy AI), **F4** (Auto‑Follow).  
- Khi thắng, hiển thị banner và chuyển sang level tiếp theo. |

### 2️⃣ `src/agents/`
Thư mục con **`algorithms/`** chứa 6 nhóm thuật toán, mỗi nhóm một thư mục.

#### `group_1_2_search/`
| File | Thuật toán | Mô tả |
|---|---|---|
| `bfs_agent.py` | BFS | Breadth‑First Search – duyệt mức độ, dùng queue, lưu visited set. |
| `dfs_agent.py` | DFS | Depth‑First Search – duyệt đệ quy, giới hạn độ sâu để tránh vòng lặp vô hạn. |
| `ucs_agent.py` | Uniform Cost Search | Dùng priority queue, mở rộng theo chi phí tích lũy. |
| `a_star_agent.py` | A* | `f = g + h` với heuristic Manhattan. |
| `greedy_agent.py` | Greedy Best‑First | Chỉ dùng heuristic `h`, không tính chi phí `g`. |
| `idastar_agent.py` | IDA* | Iterative Deepening A* – giảm bộ nhớ, tăng bound dần. |

#### `group_3_local_search/`
| File | Thuật toán | Mô tả |
|---|---|---|
| `simple_hill_climbing_agent.py` | Hill Climbing | Di chuyển tới trạng thái láng giềng tốt hơn, dừng khi không còn cải thiện. |
| `simulated_annealing_agent.py` | Simulated Annealing | Giảm nhiệt độ dần, chấp nhận các giải pháp kém hơn với xác suất giảm. |
| `local_beam_search_agent.py` | Local Beam Search | Giữ K best nodes mỗi vòng, mở rộng đồng thời. |

#### `group_4_complex_env/`
| File | Thuật toán | Mô tả |
|---|---|---|
| `no_observation_agent.py` | No‑Observation | Agent không nhận thông tin môi trường, dựa vào hàm xác suất ngẫu nhiên. |
| `partial_observable_agent.py` | Partial‑Observable | Agent nhìn được một phần grid (không có fog). |
| `and_or_search_graph_agent.py` | AND‑OR Search | Xử lý môi trường không chắc chắn (có nhiều kết quả có thể). |

#### `group_5_csp/`
| File | Thuật toán | Mô tả |
|---|---|---|
| `backtracking_csp_agent.py` | Backtracking CSP | Tìm giải pháp bằng backtrack, kiểm tra **consistency** mỗi khi gán giá trị. |
| `forward_checking_csp_agent.py` | Forward‑Checking CSP | Trước khi gán, loại bỏ giá trị không khả thi khỏi domain của các biến còn lại. |
| `ac3_csp_agent.py` | AC‑3 CSP | Áp dụng **arc‑consistency** để thu hẹp domain trước khi backtrack. |

#### `group_6_adversarial_search/`
| File | Thuật toán | Mô tả |
|---|---|---|
| `minimax_agent.py` | Minimax | Đánh giá cây trò chơi tới độ sâu cố định, giá trị min/max cho Jerry và adversary. |
| `alpha_beta_agent.py` | Alpha‑Beta | Minimax có **pruning** (`alpha >= beta`) để giảm số node mở rộng; đếm node đã cắt (`self._nodes_pruned`). |
| `expectimax_agent.py` | Expectimax | Giống Minimax nhưng các node ngẫu nhiên (boss hành động ngẫu nhiên) được tính **expected value**. |

> **Cách thêm thuật toán mới**: Tạo file trong thư mục phù hợp, kế thừa `SearchAgentBase` (đối với search) hoặc `AdversarialAgentBase` (đối với Minimax). Đăng ký trong `src/core/app_controller.py::_update_algorithm_for_level`.

### 3️⃣ `src/ui/`
| File | Mô tả |
|---|---|
| `renderer.py` | Lớp `Renderer` chịu vẽ **grid**, **tiles**, **sprites**, **path**, **visited cells**, **door**, **panel UI**. Tự tính `cell_size` dựa trên kích thước màn hình, tải sprite từ `assets/`. |
| `menu_renderer.py` | Vẽ **menu chính** và **màn chọn level** (các thumbnail). |
| `sound_manager.py` | Singleton `SoundManager` quản lý âm thanh (`pygame.mixer`). Các phương thức: `load_sfx`, `play_sfx`, `load_music`, `play_music`, `stop_music`. |

---

## 🧪 Thư mục `tests/`
Chứa các **unit test** sử dụng `pytest`.
| File | Mục đích |
|---|---|
| `test_game_engine.py` | Kiểm tra load map, `step` với các hành động, phát hiện win/lose, xử lý bẫy. |
| `test_agents.py` | Kiểm tra mỗi agent trả về hành động hợp lệ và không gây lỗi. |
| `test_ai_evaluator.py` | Đảm bảo `AIEvaluator.run` trả về `Result` chính xác và thời gian hợp lệ. |
| `conftest.py` (nếu có) | Fixtures chung cho các test (khởi tạo engine, state mẫu). |

Bạn có thể chạy tất cả test bằng:
```powershell
pytest
```
Tất cả phải **pass** trước khi thêm tính năng mới.

---

## 📚 Tài liệu bổ sung (optional)
| File | Nội dung |
|---|---|
| `PROJECT_OVERVIEW.md` | Hướng dẫn tổng quan cho người mới (được tạo trước). |
| `PROJECT_EXPLANATION.md` | Giải thích chi tiết các core file (đã tồn tại). |
| `ASSETS_INTEGRATION_SUMMARY.md` | Bảng tóm tắt assets (số sprite, âm thanh, tile cho mỗi level). |
| `docs/` (nếu có) | Có thể chứa diagram UML, flowchart, hoặc tài liệu cho giảng dạy. |

---

## ⚙️ Các lệnh thường dùng
```powershell
# Cài đặt phụ thuộc
python -m pip install -r requirements.txt

# Chạy game (manual)
python -m src.core.app_controller

# Chạy AI visualizer
# Khi trong menu, chọn "Play" → "AI", sau đó dùng F3/F4/F1.

# Chạy benchmark
python benchmark/benchmark_runner.py

# Chạy unit tests
pytest
```
---

## 🤝 Đóng góp
1. Fork repo.
2. Tạo branch mới (`git checkout -b feature/…`).
3. Thêm/ sửa code, **đảm bảo** tất cả test vẫn pass.
4. Commit chi tiết, mở Pull Request, mô tả thay đổi và cập nhật tài liệu (README, PROJECT_EXPLANATION_DETAILED.md, …) nếu cần.

---

## 📄 License
Dự án được cấp phép **MIT License** – cho phép sao chép, sửa đổi và phân phối tự do, với điều kiện giữ lại thông báo bản quyền.

---

*Bản giải thích này được tạo nhằm cung cấp **tổng quan chi tiết** cho mọi thành phần của dự án, giúp bạn (người mới) nắm bắt nhanh chóng cấu trúc và cách mở rộng.*

---
