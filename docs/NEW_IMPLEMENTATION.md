# 🎮 Implementation Plan: Tom & Jerry AI Escape - Full Rebuild

## 1. Tổng Quan Kiến Trúc Mới

### 1.1 Bản Đồ 6 Màn Chơi

| Level | Môi trường | Kẻ thù | Nhóm thuật toán | 3 Thuật toán |
|-------|-----------|--------|-----------------|--------------|
| **1** | 🍳 Phòng Bếp | ❌ Không có | Uninformed Search | BFS, DFS, UCS |
| **2** | 🛋️ Phòng Khách | 🐱 Tom (tĩnh) | Informed Search | Greedy Best-First, A*, Heuristic Generation |
| **3** | 🏭 Ống Khói | ❌ Không có | Local Search | Hill Climbing, Simulated Annealing, Local Beam Search |
| **4** | 🏠 Nóc Nhà | 🌫️ Sương mù | Complex Environments | No Observation, Partial Observable, AND-OR Search |
| **5** | 🌳 Sân Vườn | 🐕 Spike (đuổi) | CSP | Backtracking, Min-Conflicts, AC-3 Path Consistency |
| **6** | 📦 Nhà Kho | 🤖 Máy hút bụi | Adversarial Search | Minimax, Alpha-Beta, Expectimax |

### 1.2 Cơ Chế Cốt Lõi Mới: Turn-Based Chase

```
Jerry đi 1 bước (manual/AI)
    ↓
GameState cập nhật jerry_pos
    ↓
Enemy AI evaluate → chọn thuật toán tối ưu → đi 1 bước
    ↓
GameState cập nhật enemy_pos
    ↓
Check collision → trừ HP nếu đụng
    ↓
HP = 0 → Stunned (bỏ lượt) → Regen 1 HP/turn
    ↓
Lặp lại
```

---

## 2. Thay Đổi Kiến Trúc Code

### 2.1 `GameState` (Nâng cấp lớn)

```python
@dataclass(frozen=True)
class GameState:
    jerry_pos: Tuple[int, int]
    walls: FrozenSet[Tuple[int, int]]
    cheese_pos: Tuple[int, int]
    grid_size: int
    turn: int = 0
    score: int = 0
    costs: dict = None

    # --- MỚI ---
    enemies: tuple = ()           # ((type, pos, hp, max_hp, stunned_turns), ...)
    jerry_hp: int = 5
    jerry_max_hp: int = 5
    jerry_stunned: int = 0        # Số lượt bị bất động còn lại
    fog_of_war: frozenset = None  # Level 4: Ô bị che mờ
    observable_radius: int = -1   # Level 4: -1 = thấy hết, >0 = partial
```

> [!IMPORTANT]
> `GameState` vẫn giữ `frozen=True` (immutable). Mọi thay đổi đều tạo state mới qua `replace()`.

**Thêm methods mới:**
- `apply_enemy_move(enemy_idx, new_pos)` → State mới sau khi enemy di chuyển
- `apply_collision()` → Kiểm tra va chạm, trừ HP
- `apply_regen()` → Hồi 1 HP cho nhân vật stunned
- `get_visible_cells(pos, radius)` → Trả về ô nhìn thấy (Level 4)
- `is_jerry_stunned()` / `is_enemy_stunned(idx)` → Check bất động

### 2.2 `GameEngine` (Nâng cấp)

Thêm:
- `step(jerry_action)` → Xử lý 1 lượt hoàn chỉnh: Jerry đi → Enemy đi → Collision → Regen
- Load nhiều loại entity: `tom`, `spike`, `vacuum`
- `enemy_ai_step()` → Gọi AI cho từng enemy

### 2.3 `EnemyAI` (Module mới)

```
src/agents/enemy_ai/
├── base_enemy_ai.py      # Interface chung
├── tom_ai.py             # Tom: đuổi Jerry bằng A*/Greedy
├── spike_ai.py           # Spike: tuần tra + đuổi khi phát hiện
└── vacuum_ai.py          # Máy hút bụi: di chuyển ngẫu nhiên/pattern
```

**Logic Enemy AI:**
- **Tom (Level 2):** Dùng A* hoặc Greedy tìm đường ngắn nhất tới Jerry mỗi lượt
- **Spike (Level 5):** Tuần tra theo patrol path, phát hiện Jerry trong bán kính → đuổi
- **Vacuum (Level 6):** Di chuyển semi-random, là đối thủ cho Adversarial Search

### 2.4 Cấu Trúc Thư Mục Mới

```
src/
├── agents/
│   ├── base_agent.py
│   ├── human_agent.py
│   ├── enemy_ai/                    # MỚI
│   │   ├── base_enemy_ai.py
│   │   ├── tom_ai.py
│   │   ├── spike_ai.py
│   │   └── vacuum_ai.py
│   └── algorithms/
│       ├── bfs_agent.py             ✅ Có sẵn
│       ├── dfs_agent.py             ✅ Có sẵn
│       ├── ucs_agent.py             ✅ Có sẵn
│       ├── greedy_agent.py          ✅ Có sẵn (= Best-First)
│       ├── a_star_agent.py          ✅ Có sẵn
│       ├── heuristic_gen_agent.py   🆕 Mới
│       ├── simple_hill_climbing_agent.py  ✅ Có sẵn
│       ├── simulated_annealing_agent.py   ✅ Có sẵn
│       ├── local_beam_search_agent.py     ✅ Có sẵn
│       ├── no_observation_agent.py        🆕 Mới
│       ├── partial_observable_agent.py    🆕 Mới
│       ├── and_or_search_agent.py         🆕 Mới
│       ├── backtracking_csp_agent.py      🆕 Mới
│       ├── min_conflicts_agent.py         🆕 Mới
│       ├── ac3_agent.py                   🆕 Mới
│       ├── minimax_agent.py               🆕 Mới
│       ├── alpha_beta_agent.py            🆕 Mới
│       └── expectimax_agent.py            🆕 Mới
├── core/
│   ├── action.py
│   ├── ai_evaluator.py     (nâng cấp: hỗ trợ 18 thuật toán)
│   ├── app_controller.py   (nâng cấp: turn-based loop, HP UI)
│   ├── game_engine.py      (nâng cấp: step(), enemy AI)
│   └── game_state.py       (nâng cấp: enemies, HP, fog)
├── maps/
│   ├── level_1.json         ✅ Có sẵn (chỉnh sửa nhẹ)
│   ├── level_2.json         ✅ Có sẵn (thêm Tom entity)
│   ├── level_3.json         ✅ Có sẵn
│   ├── level_4.json         🆕 Mới (Nóc nhà + fog)
│   ├── level_5.json         🆕 Mới (Sân vườn + Spike)
│   ├── level_6.json         🆕 Mới (Nhà kho + Vacuum)
│   └── map_loader.py       (nâng cấp: load fog, enemies)
└── ui/
    ├── renderer.py          (nâng cấp: HP bar, fog of war, new enemies)
    ├── visualizer.py
    ├── menu_renderer.py     (nâng cấp: unlock all 6 levels)
    └── sound_manager.py
```

---

## 3. Chi Tiết 18 Thuật Toán

### Nhóm 1: Uninformed Search (Level 1 - Phòng Bếp)

| # | Thuật toán | Mô tả trong game | Status |
|---|-----------|-------------------|--------|
| 1 | **BFS** | Loang đều ra tất cả hướng, tìm đường ngắn nhất theo số bước | ✅ Có |
| 2 | **DFS** | Đi sâu 1 hướng rồi backtrack, không đảm bảo tối ưu | ✅ Có |
| 3 | **UCS** | Tương tự BFS nhưng xét chi phí ô (dù Level 1 cost=1 hết) | ✅ Có |

### Nhóm 2: Informed Search (Level 2 - Phòng Khách, Tom xuất hiện)

| # | Thuật toán | Mô tả trong game | Status |
|---|-----------|-------------------|--------|
| 4 | **Greedy Best-First** | Ưu tiên ô gần đích nhất (Manhattan), bỏ qua chi phí đã đi | ✅ Có |
| 5 | **A*** | f(n) = g(n) + h(n), kết hợp chi phí thực + ước lượng | ✅ Có |
| 6 | **Heuristic Generation** | So sánh nhiều heuristic (Manhattan, Euclidean, Chebyshev + penalty Tom) rồi chọn tốt nhất | 🆕 Mới |

> [!NOTE]
> **Heuristic Generation** không phải là 1 thuật toán search riêng mà là meta-strategy: chạy A* với nhiều heuristic khác nhau, so sánh kết quả, chọn heuristic tốt nhất. Showcase cách lựa chọn heuristic ảnh hưởng hiệu suất.

### Nhóm 3: Local Search (Level 3 - Ống Khói)

| # | Thuật toán | Mô tả trong game | Status |
|---|-----------|-------------------|--------|
| 7 | **Simple Hill Climbing** | Chọn neighbor đầu tiên tốt hơn, dễ kẹt local optimum | ✅ Có |
| 8 | **Simulated Annealing** | Chấp nhận bước xấu hơn với xác suất giảm dần | ✅ Có |
| 9 | **Local Beam Search** | Giữ k trạng thái song song, chọn k tốt nhất mỗi bước | ✅ Có |

### Nhóm 4: Complex Environments (Level 4 - Nóc Nhà)

| # | Thuật toán | Mô tả trong game | Status |
|---|-----------|-------------------|--------|
| 10 | **No Observation** | Jerry KHÔNG thấy gì → đi theo belief state (tập hợp trạng thái có thể) | 🆕 |
| 11 | **Partial Observable** | Jerry chỉ thấy bán kính 2-3 ô xung quanh (fog of war) | 🆕 |
| 12 | **AND-OR Search** | Map có ô ngẫu nhiên (gió đẩy), dùng AND-OR tree xử lý bất định | 🆕 |

> [!IMPORTANT]
> Level 4 là level phức tạp nhất về mặt thiết kế. Cần thêm `fog_of_war` vào `GameState` và `Renderer`.

**Thiết kế Level 4:**
- Nóc nhà có **sương mù** che phủ → Jerry không thấy toàn bộ map
- Có **ô gió** đẩy Jerry sang hướng ngẫu nhiên (non-deterministic action)
- No Observation: Chạy BFS trên belief state space
- Partial Observable: Cập nhật belief khi di chuyển và quan sát
- AND-OR: Tạo AND-OR tree cho các ô gió (mỗi ô gió = OR node với nhiều kết quả)

### Nhóm 5: CSP (Level 5 - Sân Vườn, Spike xuất hiện)

| # | Thuật toán | Mô tả trong game | Status |
|---|-----------|-------------------|--------|
| 13 | **Backtracking Search** | Thử từng ô, backtrack khi vi phạm ràng buộc (tường, Spike patrol) | 🆕 |
| 14 | **Min-Conflicts** | Bắt đầu từ solution ngẫu nhiên, sửa conflict mỗi bước | 🆕 |
| 15 | **AC-3 (Path Consistency)** | Loại bỏ giá trị không hợp lệ khỏi domain trước khi search | 🆕 |

**Thiết kế Level 5 - CSP Formulation:**
- **Biến (Variables):** Mỗi bước đi `X_i` = vị trí Jerry tại bước `i`
- **Domain:** Các ô kề cạnh hợp lệ (không tường)
- **Ràng buộc (Constraints):**
  - `X_i` không trùng patrol path của Spike tại thời điểm `i`
  - `X_i` phải liền kề `X_{i-1}` (di chuyển hợp lệ)
  - `X_n` = cheese_pos (đích)
  - Jerry phải tránh vùng nguy hiểm (bụi gai, ao nước)

### Nhóm 6: Adversarial Search (Level 6 - Nhà Kho, Máy hút bụi)

| # | Thuật toán | Mô tả trong game | Status |
|---|-----------|-------------------|--------|
| 16 | **Minimax** | Jerry (MAX) vs Vacuum (MIN), tìm nước đi tối ưu cho cả 2 bên | 🆕 |
| 17 | **Alpha-Beta Pruning** | Minimax + cắt tỉa, nhanh hơn đáng kể | 🆕 |
| 18 | **Expectimax** | Giống Minimax nhưng Vacuum đi ngẫu nhiên (chance node) | 🆕 |

**Thiết kế Level 6:**
- **Jerry = MAX player** (muốn tối đa hóa cơ hội lấy cheese)
- **Vacuum = MIN player** (muốn chặn Jerry) hoặc **CHANCE node** (Expectimax)
- **Evaluation function:** Khoảng cách tới cheese - penalty khi gần vacuum
- **Depth limit:** 4-6 levels (giới hạn để không lag)

---

## 4. Hệ Thống HP & Combat

```python
# Cấu hình HP mặc định
HP_CONFIG = {
    "jerry":  {"max_hp": 3, "regen_rate": 1, "stun_turns": 2},
    "tom":    {"max_hp": 3, "regen_rate": 1, "stun_turns": 2},
    "spike":  {"max_hp": 5, "regen_rate": 1, "stun_turns": 1},
    "vacuum": {"max_hp": 999, "regen_rate": 0, "stun_turns": 0},  # Bất tử
}
```

**Flow va chạm:**
1. Jerry và Enemy ở cùng ô → Cả 2 mất 1 HP
2. HP = 0 → Stunned (bỏ lượt `stun_turns` turn)
3. Mỗi turn bị stunned → Hồi 1 HP
4. Khi HP > 0 → Hết stunned, hoạt động lại

**Ý nghĩa AI:** HP trở thành yếu tố trong heuristic:
- `h(n) = manhattan(n, cheese) + penalty_if_near_enemy(n) + risk_factor(jerry_hp)`

---

## 5. Kế Hoạch Phát Triển Theo Phase

### Phase 1: Core Mechanics (Ưu tiên cao nhất)
- [ ] Nâng cấp `GameState` (enemies, HP, stunned)
- [ ] Nâng cấp `GameEngine.step()` (turn-based loop)
- [ ] Tạo `EnemyAI` module (Tom AI trước)
- [ ] Nâng cấp `Renderer` (HP bar, enemy sprites)
- [ ] Nâng cấp `AppController` (turn-based game loop)
- [ ] Unlock 6 levels trong `MenuRenderer`

### Phase 2: Thuật Toán Nhóm 1-3 (Đã có sẵn, cần chỉnh)
- [ ] Verify BFS, DFS, UCS hoạt động với GameState mới
- [ ] Verify Greedy, A* hoạt động khi có Tom
- [ ] Tạo `HeuristicGenAgent`
- [ ] Verify Hill Climbing, SA, Local Beam Search

### Phase 3: Thuật Toán Nhóm 4 (Complex Environments)
- [ ] Thiết kế Level 4 map (Nóc nhà + fog + wind tiles)
- [ ] Implement fog of war trong `Renderer`
- [ ] Implement `NoObservationAgent`
- [ ] Implement `PartialObservableAgent`
- [ ] Implement `AndOrSearchAgent`

### Phase 4: Thuật Toán Nhóm 5 (CSP)
- [ ] Thiết kế Level 5 map (Sân vườn + Spike patrol)
- [ ] Implement Spike AI (patrol + chase)
- [ ] Implement `BacktrackingCSPAgent`
- [ ] Implement `MinConflictsAgent`
- [ ] Implement `AC3Agent`

### Phase 5: Thuật Toán Nhóm 6 (Adversarial)
- [ ] Thiết kế Level 6 map (Nhà kho)
- [ ] Implement Vacuum AI
- [ ] Implement `MinimaxAgent`
- [ ] Implement `AlphaBetaAgent`
- [ ] Implement `ExpectimaxAgent`

### Phase 6: Polish & Documentation
- [ ] UI/UX polish (animations, sound effects mới)
- [ ] Cập nhật SUMMARIZE.md và README.md
- [ ] Test toàn bộ 6 levels
- [ ] Class Diagram cho báo cáo

---

## 6. Đánh Giá Tính Khả Thi

| Tiêu chí | Đánh giá |
|----------|----------|
| **Phù hợp đồ án AI** | ⭐⭐⭐⭐⭐ — Cover đủ 6 nhóm thuật toán trong giáo trình |
| **Độ phức tạp** | ⭐⭐⭐⭐ — Cao nhưng khả thi với codebase MVC hiện tại |
| **Tính sáng tạo** | ⭐⭐⭐⭐⭐ — Game hóa thuật toán AI rất ấn tượng |
| **Rủi ro** | Level 4 (Complex Env) và Level 5 (CSP) cần thiết kế cẩn thận |

> [!WARNING]
> **Thuật toán cần lưu ý đặc biệt:**
> - **Heuristic Generation (Level 2):** Cần giải thích rõ đây là meta-strategy, không phải thuật toán search
> - **No Observation (Level 4):** Belief state space có thể rất lớn → cần giới hạn
> - **CSP (Level 5):** Cần formulate bài toán pathfinding thành CSP một cách tự nhiên
> - **Adversarial (Level 6):** Depth limit là bắt buộc để tránh lag
