# Tom & Jerry: AI Escape 🐱🐭

Chào mừng bạn đến với dự án **Tom & Jerry: AI Escape**! Đây là một dự án lập trình Python mô phỏng trò chơi mèo đuổi chuột Tom và Jerry, tích hợp đồ họa trực quan sinh động bằng `pygame` và các thuật toán trí tuệ nhân tạo (AI Search Algorithms) để giúp Jerry tìm đường thoát thân.

Dưới đây là tài liệu hướng dẫn và cũng là **mẫu quy chuẩn chung** cho các tài liệu của dự án này.

---

## 📋 Mục lục
1. [Giới thiệu dự án](#-giới-thiệu-dự-án)
2. [Cấu trúc thư mục](#-cấu-trúc-thư-mục)
3. [Hướng dẫn cài đặt](#%EF%B8%8F-hướng-dẫn-cài-đặt)
4. [Hướng dẫn sử dụng](#-hướng-dẫn-sử-dụng)
5. [Quy chuẩn thiết kế AI & Game Engine](#-quy-chuẩn-thiết-kế-ai--game-engine)
6. [Các lưu ý quan trọng về mã nguồn hiện tại](#-các-lưu-ý-quan-trọng-về-mã-nguồn-hiện-tại)
7. [Tiêu chuẩn đóng góp mã nguồn](#-tiêu-chuẩn-đóng-góp-mã-nguồn)

---

## 🌟 Giới thiệu dự án

Dự án này mô phỏng môi trường lưới (Grid World) kích thước $N \times N$, nơi:
*   **Jerry (Chuột)**: Cần tìm đường đi ngắn nhất đến vị trí **Pho mát (Cheese)** mà không đụng độ với **Tom (Mèo)**.
*   **Tom (Mèo)**: Có thể đứng yên hoặc di chuyển tuần tra/đuổi theo Jerry tùy thuộc vào cấp độ.
*   **Tường (Walls)**: Các ô chướng ngại vật Jerry và Tom không thể đi vào.
*   **Thuật toán AI**: Áp dụng các thuật toán như BFS, DFS, UCS, A*, v.v. để tính toán đường đi tối ưu cho Jerry.

---

## 📂 Cấu trúc thư mục

```text
GameAI/
├── Assets/                        # Hình ảnh, âm thanh và các tài nguyên tĩnh khác
├── Char/                          # Các tài nguyên đồ họa (characters)
├── docs/                          # Tài liệu dự án
│   ├── MAP_DESIGN_REQUIREMENTS.md # Yêu cầu thiết kế bản đồ
│   ├── PEAS.md                    # Phân tích tác tử thông minh PEAS (Performance, Environment, Actuators, Sensors)
│   ├── SOUND_RESOURCES.md         # Nguồn tài nguyên âm thanh
│   └── TomJerry_AI_Escape_Tuần_4.pdf
├── src/
│   ├── main.py                    # Điểm bắt đầu của trò chơi (Entry point), quản lý state flow
│   ├── agents/                    # Thư mục chứa các tác tử AI điều khiển Jerry/Tom
│   │   ├── algorithms/            # Thư mục con chứa các thuật toán tìm kiếm (BFS, DFS, A*, UCS, Hill Climbing, Simulated Annealing, Local Beam Search, v.v.)
│   │   ├── base_agent.py          # Lớp cơ sở (Base Class) kế thừa cho mọi Agent
│   │   └── human_agent.py         # Chế độ chơi bằng tay (sử dụng phím mũi tên)
│   ├── core/                      # Chứa logic cốt lõi của Game (Model & Controllers)
│   │   ├── action.py              # Định nghĩa các hành động di chuyển (UP, DOWN, LEFT, RIGHT, STAY)
│   │   ├── ai_evaluator.py        # Đánh giá hiệu suất của thuật toán AI
│   │   ├── app_controller.py      # Điều phối ứng dụng (App Controller)
│   │   ├── game_engine.py         # Bộ điều phối vòng lặp game, tương tác giữa Agent và State
│   │   └── game_state.py          # Trạng thái tĩnh của game (Vị trí nhân vật, tường, điểm số, chi phí)
│   ├── maps/                      # Cấu hình bản đồ trò chơi
│   │   ├── level_1.json           # Tập tin cấu hình bản đồ màn chơi số 1
│   │   ├── level_2.json           # Tập tin cấu hình bản đồ màn chơi số 2
│   │   ├── level_3.json           # Tập tin cấu hình bản đồ màn chơi số 3
│   │   └── map_loader.py          # Module đọc và tải bản đồ từ tập tin
│   └── ui/                        # Quản lý giao diện và trực quan hóa (View)
│       ├── menu_renderer.py       # Render giao diện Menu chính
│       ├── renderer.py            # Công cụ vẽ đồ họa Pygame (vẽ lưới, tường, nhân vật)
│       ├── sound_manager.py       # Quản lý âm thanh và nhạc nền
│       └── visualizer.py          # Điều phối hiệu ứng loang màu thuật toán tìm kiếm từng bước
├── tests/                         # Thư mục chứa các Unit tests
│   ├── test_a_star.py
│   ├── test_bfs.py
│   └── ...                        # Các file test cho các thuật toán, UI, Game Engine, Map Loader
├── .gitignore                     # Các tệp tin Git cần bỏ qua (venv, __pycache__, ...)
├── requirements.txt               # Danh sách các thư viện Python cần cài đặt
└── README.md                      # Tài liệu hướng dẫn sử dụng này
```

---

## 🛠️ Hướng dẫn cài đặt

### 1. Yêu cầu hệ thống
*   **Python**: Phiên bản `3.8` trở lên.
*   **Pygame**: Phiên bản `2.0` trở lên.

### 2. Cài đặt môi trường ảo (Khuyến nghị)
Mở terminal tại thư mục gốc `GameAI/` và chạy các lệnh sau:

**Trên Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Trên Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Cài đặt thư viện phụ thuộc
Sau khi kích hoạt môi trường ảo, tiến hành cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```
*(Yêu cầu tối thiểu phải có `pygame` trong tệp [requirements.txt](requirements.txt)).*

Để phát triển, chạy test và tạo benchmark, cài thêm bộ dependency phát triển:
```bash
pip install -r requirements-dev.txt
```

---

## 🚀 Hướng dẫn sử dụng

Khởi động game từ thư mục gốc của dự án:
```bash
python src/main.py
```

Kiểm tra compile và chạy toàn bộ test headless:
```bash
python scripts/verify.py
```

### Điều khiển

- Dùng bốn phím mũi tên để di chuyển ở tất cả các level.
- Ở level 3, thao tác của Jerry không làm màn hình cuộn thêm; scrolling chạy
  độc lập theo auto-tick của level.
- Ở level 4, `UP` để nhảy, `DOWN` để rơi nhanh và `LEFT`/`RIGHT` để di chuyển
  ngang. Không cần giữ phím Space.

---

## 📐 Quy chuẩn thiết kế AI & Game Engine

Dự án tuân thủ mô hình kiến trúc **MVC (Model-View-Controller)** và **Strategy Pattern** cho tác tử AI:

```mermaid
graph LR
    subgraph Model
        GS[GameState]
    end
    subgraph View
        RD[Renderer]
        VS[Visualizer]
    end
    subgraph Controller
        GE[GameEngine]
        AG[BaseAgent]
    end
    GE -->|Cập nhật| GS
    GE -->|Yêu cầu vẽ| RD
    AG -->|Trả về Action| GE
    GS -->|Truyền trạng thái| AG
    VS -->|Hoạt ảnh tìm kiếm| RD
```

*   **Model (`GameState`)**: Lưu trữ thông tin tĩnh, không đổi trạng thái của chính nó trừ khi được yêu cầu tạo bản sao mới (bất biến - immutable).
*   **View (`Renderer`, `Visualizer`)**: Chỉ làm nhiệm vụ vẽ hình lên màn hình dựa trên dữ liệu từ `GameState`, hoàn toàn độc lập và không can thiệp vào logic AI hoặc luật chơi.
*   **Controller (`GameEngine`, `BaseAgent`)**: Điều khiển luồng trò chơi, nhận trạng thái từ `GameState` đưa vào Agent, nhận phản hồi hành động từ Agent rồi cập nhật lại `GameState`.

---

## ⚠️ Các lưu ý quan trọng về mã nguồn hiện tại

Khi phát triển tiếp, nhóm phát triển cần đặc biệt lưu ý các điểm kỹ thuật sau:

### 1. Vấn đề băm trạng thái (`GameState` Hashability)
Trong file [game_state.py](src/core/game_state.py#L15), biến `costs` được định nghĩa là một `dict`:
```python
costs: dict = None
```
Do `GameState` sử dụng `@dataclass(frozen=True)` để đảm bảo tính bất biến, toàn bộ các thuộc tính của nó mặc định phải hash được để đưa vào `set` hoặc làm key cho `dict` (rất quan trọng trong các thuật toán lưu danh sách các ô đã đi qua - `visited`). Tuy nhiên, `dict` là kiểu dữ liệu mutable nên **không thể băm (unhashable)**. 

**Biện pháp khắc phục**: Cần khai báo thuộc tính này bỏ qua việc so sánh và băm bằng cách sử dụng `field(compare=False, hash=False)`:
```python
from dataclasses import dataclass, replace, field

# ...
costs: dict = field(default=None, compare=False, hash=False)
```

### 2. Định dạng tên tệp bản đồ
Tệp cấu hình bản đồ hiện tại nằm trong thư mục `src/maps/` có tên là `level_1.json.py`.
*   Nếu đây là một tệp cấu hình dạng **JSON**, đuôi tệp nên đổi thành `level_1.json`.
*   Nếu đây là tệp mã nguồn Python định nghĩa bản đồ bằng code, nên đổi tên thành `level_1.py`. Tránh đặt tên có dạng kép `.json.py` gây nhầm lẫn khi nạp bản đồ trong `map_loader.py`.

### 3. Khởi chạy và Imports
Mã nguồn sử dụng dạng import tuyệt đối tương đối từ thư mục `src`:
```python
from core.game_state import GameState
```
Để tránh lỗi `ModuleNotFoundError` khi chạy dự án từ thư mục gốc `GameAI`, hãy cấu hình biến môi trường `PYTHONPATH=src` hoặc chạy python kèm cờ `-m` từ thư mục gốc, hoặc điều chỉnh import thành:
```python
from src.core.game_state import GameState
```

---

## 🧪 Quy trình Phát triển, Kiểm thử & Staging (Workflow)

Để đảm bảo chất lượng phần mềm, tính ổn định của các thuật toán AI và khả năng cộng tác nhóm hiệu quả, dự án tuân thủ nghiêm ngặt quy trình dưới đây:

### 1. Quy trình Phát triển (Development Workflow)

Chúng tôi sử dụng mô hình phân nhánh **Git Flow** rút gọn để quản lý mã nguồn:

```mermaid
gitGraph
    commit id: "Khởi tạo"
    branch develop
    checkout develop
    commit id: "Cài đặt UI"
    branch feature/bfs-algorithm
    checkout feature/bfs-algorithm
    commit id: "Viết BFS"
    commit id: "Viết test BFS"
    checkout develop
    merge feature/bfs-algorithm
    branch staging
    checkout staging
    commit id: "Kiểm thử hệ thống"
    checkout main
    merge staging tag: "v1.0.0"
```

*   **Nhánh `main`**: Lưu trữ mã nguồn chạy ổn định nhất (Production-ready). Chỉ gộp nhánh từ `staging` hoặc `hotfix` sau khi đã qua kiểm thử nghiệm ngặt và được đánh tag phiên bản (ví dụ: `v1.0.0`).
*   **Nhánh `develop`**: Nhánh tích hợp chính. Mọi tính năng mới sau khi hoàn thành ở nhánh `feature/` sẽ được tích hợp vào đây.
*   **Nhánh `feature/*`**: Nhánh phát triển tính năng hoặc thuật toán mới (ví dụ: `feature/bfs-agent`, `feature/map-editor`).
*   **Nhánh sửa bug ngoài task (phát sinh):**

```bash
fix/t06-timeline-empty-state    # Fix bug phát sinh từ T06
fix/t09-api-timeout-handling    # Fix timeout phát sinh ở T09
```

**Quy tắc thêm:**

- Tên nhánh **chữ thường hoàn toàn**, không dùng chữ HOA
- Dùng dấu `-` để nối từ, **không dùng `_` hoặc space**
- Tên nhánh **tối đa 50 ký tự**
- **Không** đặt tên nhánh chung chung: `feature/update`, `fix/bug`, `dev`

**1. Luôn tạo nhánh từ `staging` mới nhất:**

```bash
git checkout staging
git pull origin staging
git checkout -b feature/<mã-task>-<tên-ngắn-gọn>

# Ví dụ:
git checkout -b feature/t04-base-form-ui
git checkout -b feature/t07-core-gen-algorithm
```

### Xóa nhánh sau khi merge

```bash
# Sau khi PR được merge vào staging, xóa nhánh feature để giữ repo sạch

# Xóa trên remote
git push origin --delete feature/t04-base-form-ui

# Xóa trên local
git branch -d feature/t04-base-form-ui
```

**2. Commit thường xuyên, message rõ ràng:**  
Bắt buộc: Phải tuân theo chuẩn các quy tắc đặt tên khi commit  
Format: `<type>(<task-id>): <mô tả ngắn>`

| Type       | Ý nghĩa                               | Ví dụ                                                   |
| ---------- | ------------------------------------- | ------------------------------------------------------- |
| `feat`     | Thêm tính năng mới                    | `feat(T04): complete budget input form`                 |
| `fix`      | Sửa bug                               | `fix(T07): fix 1-day itinerary generation bug`          |
| `docs`     | Cập nhật tài liệu                     | `docs(T03): add /optimize endpoint to Swagger`          |
| `refactor` | Tái cấu trúc, không thay đổi behavior | `refactor(T11): extract TSP solver into separate class` |
| `test`     | Thêm hoặc sửa test                    | `test(T20): add E2E test for 3-day flow`                |
| `chore`    | Cấu hình, dependencies, CI/CD         | `chore(T01): update GitHub Actions workflow`            |
| `style`    | Chỉnh format, không thay đổi logic    | `style(T06): format code using black`                   |
| `perf`     | Cải thiện hiệu năng                   | `perf(T19): add index for poi.city table`               |

#### Examples

```bash
# ✅ ĐÚNG
git commit -m "feat(T04): complete budget slider and preference dropdown"
git commit -m "fix(T07): fix POI allocation when num_days=1"
git commit -m "test(T20): add test case for 10% budget overrun"
git commit -m "chore(T01): add lint step to CI pipeline"

# ✅ ĐÚNG — Commit có body (khi cần giải thích thêm)
git commit -m "refactor(T11): extract TSP solver into separate class

Previously, the entire TSP logic was in a 150-line function.
Extracted into TspRouteSolver class for easier testing and scaling.
No behavior changes, only structural."

# ❌ SAI — Không có task ID
git commit -m "fix bug"
git commit -m "update"

# ❌ SAI — Chữ HOA ở đầu mô tả
git commit -m "feat(T04): Complete the form"

# ❌ SAI — Dùng dấu chấm cuối câu
git commit -m "feat(T04): complete the input form."

# ❌ SAI — Mô tả quá dài (>72 ký tự)
git commit -m "feat(T04): complete the entire input interface including budget slider preference dropdown and submit button"
```


*   **Tiêu chuẩn code:** Bắt buộc tuân thủ PEP 8. Khuyên dùng công cụ định dạng tự động `black` và kiểm tra lỗi cú pháp bằng `flake8`.

---

### 2. Quy trình Kiểm thử (Testing Process)

Hệ thống kiểm thử được tổ chức trong thư mục `tests/` để xác thực tính đúng đắn của logic game và thuật toán AI tìm đường trước khi ghép nối lên giao diện đồ họa.

#### A. Phân loại kiểm thử
1.  **Unit Tests (Kiểm thử đơn vị):**
    *   **Logic Trạng thái (`GameState`):** Kiểm tra tính hợp lệ của việc di chuyển chuột Jerry, cơ chế tính toán điểm số (`score`), phát hiện thắng/thua (`is_win`/`is_lose`), và hàm trả về ô kề cạnh (`get_neighbors`).
    *   **Thuật toán AI (Agents):** Đầu vào là một ma trận bản đồ giả lập tĩnh, kiểm tra xem thuật toán (BFS, DFS, A*,...) có tìm ra đường đi tối ưu hay không, có bị lặp vô hạn khi bản đồ không có đường thoát hay không.
2.  **Integration Tests (Kiểm thử tích hợp):**
    *   **Nạp bản đồ (`map_loader`):** Kiểm tra đọc file cấu hình bản đồ (`.json`), xác minh cấu trúc dữ liệu nạp vào đúng định dạng trước khi tạo `GameState`.
    *   **Luồng điều phối (`GameEngine`):** Giả lập trò chơi tự chạy tự động để kiểm tra vòng lặp trò chơi có kết thúc đúng khi đạt điều kiện dừng hay không.

#### B. Cách chạy kiểm thử trên máy cục bộ
Chúng tôi sử dụng thư viện tiêu chuẩn `unittest` của Python hoặc `pytest`.

*   **Chạy toàn bộ các test cases:**
    ```bash
    python -m unittest discover -s tests
    ```
*   **Chạy kiểm thử có hiển thị chi tiết (verbose):**
    ```bash
    python -m unittest discover -s tests -v
    ```

---

### 3. Quy trình Staging & Đánh giá (Staging Workflow)

Trước khi một tính năng từ `develop` được đưa lên nhánh chính `main`, nó phải đi qua môi trường Staging ảo:

```text
[Local Dev / Feature] ──> [Pull Request] ──> [GitHub Actions (CI)] ──> [Staging Branch] ──> [Production (Main)]
```

#### Bước 1: Kiểm thử Tự động (CI - Continuous Integration)
Khi tạo Pull Request (PR) gộp mã nguồn vào nhánh `develop` hoặc `staging`, hệ thống GitHub Actions sẽ tự động kích hoạt pipeline:
1.  Khởi tạo môi trường ảo Python sạch trên môi trường Linux & Windows.
2.  Chạy công cụ linting (`flake8`) kiểm tra chuẩn code PEP 8.
3.  Tự động chạy toàn bộ các Unit Tests. PR chỉ được phép gộp nếu vượt qua 100% các bài test và không bị xung đột code (conflict).

#### Bước 2: Kiểm thử trực quan (Visual Staging / UAT)
Nhóm phát triển thực hiện kiểm thử trực quan trên môi trường Staging:
1.  Chạy trò chơi với cấu hình bản đồ phức tạp để kiểm nghiệm hiệu năng hiển thị và tốc độ vẽ của `Renderer`.
2.  Theo dõi vết loang màu của thuật toán hiển thị trên `Visualizer` xem có bị nhảy ô, nhấp nháy màn hình hoặc rò rỉ bộ nhớ (memory leak) do Pygame hay không.
3.  Chạy thử chế độ chơi bằng tay `HumanAgent` để đảm bảo cơ chế nhận phím hoạt động mượt mà, độ trễ thấp.

#### Bước 3: Đóng gói và Phát hành (Release)
*   Khi nhánh `staging` vượt qua các bài kiểm thử trực quan và tự động, quản trị viên dự án (Repository Owner) tiến hành duyệt gộp (Merge) vào nhánh `main`.
*   Tạo bản phát hành (GitHub Release) đi kèm với tag phiên bản và danh sách các thay đổi (Changelog).

---

*Tài liệu này được biên soạn nhằm đảm bảo sự thống nhất, tính ổn định và chất lượng mã nguồn cao nhất cho dự án.*

