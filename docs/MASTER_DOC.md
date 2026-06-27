# MASTER_DOC - Tom & Jerry: AI Escape

Cap nhat: 2026-06-27  
Pham vi: tai lieu tong hop tu toan bo `docs/*.md`, `README.md`, cau truc source code, 6 map JSON, registry thuat toan, scripts verify va benchmark hien co.

Tai lieu nay la ban gom trung tam cho du an. Cac file markdown cu trong `docs/` van duoc giu nhu tai lieu lich su/chuyen de; khi co mau thuan, tai lieu nay uu tien trang thai thuc te cua code hien tai trong workspace.

## 1. Tom Tat Du An

**Tom & Jerry: AI Escape** la game Python/Pygame theo mo hinh grid world, trong do Jerry tim duong toi cheese va tranh cac yeu to nguy hiem nhu tuong, bay, lua, Spike/Tom/boss. Du an dung game nhu mot moi truong truc quan de minh hoa 18 thuat toan tri tue nhan tao, chia theo 6 nhom va 6 level.

Muc tieu chinh:

- Xay dung game 6 man co co che rieng cho tung nhom thuat toan AI.
- Tich hop manual mode va AI visualization mode tren cung GameEngine.
- Chuan hoa agent interface, registry thuat toan va ket qua tim kiem.
- Ho tro ve duong di, visited nodes, thong ke AI, auto-follow bang phim F4.
- Luu map bang JSON va tai nguyen hinh/nhac rieng cho tung level.
- Co test headless va script verify de kiem tra logic khong can mo cua so game.

## 2. Trang Thai Hien Tai

Snapshot tu code hien tai:

- Source Python chinh nam trong `src/`.
- Runtime assets nam trong `Assets/`.
- Tai lieu nam trong `docs/`.
- 6 map JSON nam trong `src/maps/levels/level_1.json` den `level_6.json`.
- Registry hien dang khai bao du **18/18 thuat toan** trong `src/agents/registry.py`.
- Luu do class Mermaid nam trong `docs/class_diagram.mmd`.
- Benchmark nam trong `benchmark/`, gom runner, CSV va 3 bieu do PNG.
- Script verify chinh: `python scripts/verify.py`.

Luu y ve tai lieu cu:

- `SUMMARIZE.md` va `REMAINING_WORK_ASSIGNMENT.md` co mot so noi dung lich su noi level 4-6 hoac nhom CSP/adversarial con thieu. Code hien tai da co `level_4.json`, `level_5.json`, `level_6.json` va registry du 18 thuat toan.
- `FEATURE_F4_AUTO_FOLLOW.md` mo ta ban F4 cu. Hien tai level 3 da duoc dieu chinh: local search co the tra ve mot buoc cuc bo chua success, Jerry di theo buoc do roi re-search; Jerry khong bi ep di heuristic toi uu neu mui ten/path cua thuat toan chi huong khac.
- `README.md` trong terminal co the hien mojibake tuy moi truong console; file docs/code nen doc/ghi bang UTF-8.

## 3. Cach Chay Va Kiem Thu

### 3.1. Yeu Cau

- Python 3.8+.
- `pygame-ce` theo `requirements.txt`.
- `pytest` can co trong moi truong de chay test/verify.

Lenh cai dat toi thieu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install pytest
```

### 3.2. Chay Game

```powershell
python src\main.py
```

Neu chay module/test ngoai script da cau hinh `pythonpath`, dam bao `src` nam trong Python path.

### 3.3. Chay Test Va Verify

```powershell
pytest -p no:cacheprovider
python scripts\verify.py
```

`pytest.ini` hien cau hinh:

- `testpaths = tests/unit tests/integration`
- `pythonpath = src`
- `norecursedirs = tests/legacy`

`scripts/verify.py` hien chay:

```text
python -m compileall -q src tests/unit benchmark
python -m pytest -q
```

## 4. Cau Truc Thu Muc

```text
GameAI/
|-- README.md
|-- requirements.txt
|-- pytest.ini
|-- scripts/
|   `-- verify.py
|-- benchmark/
|   |-- README.md
|   |-- benchmark_runner.py
|   |-- benchmark_results.csv
|   |-- benchmark_time.png
|   |-- benchmark_nodes.png
|   `-- benchmark_path.png
|-- docs/
|   |-- MASTER_DOC.md
|   |-- MASTER_DOCUMENTATION.md
|   |-- PEAS.md
|   |-- SUMMARIZE.md
|   |-- REMAINING_WORK_ASSIGNMENT.md
|   |-- RESOURCES_AND_MAP_REQUIREMENTS.md
|   |-- UI_INTEGRATION_GUIDE.md
|   |-- FEATURE_F4_AUTO_FOLLOW.md
|   |-- ASSETS_INTEGRATION_SUMMARY.md
|   |-- LEVEL1_KITCHEN_ASSETS_UPDATE.md
|   |-- LEVEL2_ASSETS_UPDATE.md
|   |-- LEVEL2_LIVINGROOM_FINAL_UPDATE.md
|   |-- QUICK_START_LEVEL2.md
|   |-- JERRY_STANDING_ANIMATION_FIX.md
|   |-- PHYSICS_GUIDE_MEMBER_2.md
|   |-- class_diagram.mmd
|   |-- images/
|   `-- references/
|-- Assets/
|   |-- backgrounds/
|   |-- characters/
|   |-- concepts/
|   |-- maps/
|   |-- previews/
|   |-- sounds/
|   |-- tiles/
|   `-- ui/
`-- src/
    |-- main.py
    |-- paths.py
    |-- agents/
    |-- core/
    |-- entities/
    |-- maps/
    `-- ui/
```

Thong ke workspace tai thoi diem doc:

- Khoang 599 file ngoai `.git`, `.venv`, `.pytest_cache`.
- `src`: 134 file.
- `Assets`: 209 file.
- `docs`: 227 file, trong do 14 file markdown cap cao.
- `Assets/characters`: 118 file sprite.
- `Assets/tiles`: 25 tile sprite.
- `Assets/backgrounds`: 6 anh nen level.
- `Assets/previews`: 6 anh preview map.
- `Assets/sounds`: 3 sound effect.
- `Assets/ui`: 3 anh UI.

## 5. Kien Truc Tong The

Du an theo huong MVC ket hop Strategy Pattern cho AI agents.

### 5.1. Model

`src/core/game_state.py`

- `GameState` la dataclass frozen, dai dien snapshot bat bien cua game.
- Thuoc tinh chinh: `jerry_pos`, `jerry_hp`, `jerry_max_hp`, `jerry_stunned_turns`, `enemies`, `walls`, `cheese_pos`, `grid_size`, `turn`, `score`, `costs`, `jerry_velocity_y`, `scroll_offset_y`, `loss_reason`, `fog_cells`, `vision_radius`, `last_action`.
- Method chinh: `in_bounds`, `is_walkable`, `get_neighbors`, `apply_jerry_state`, `apply_enemies_state`, `advance_turn`, `is_win`, `is_lose`, `get_cost`, `get_visible_positions`.

### 5.2. Controller / Engine

`src/core/game_engine.py`

- Load map JSON va tao `GameState`.
- Dieu phoi `step(action, apply_scroll=False)`.
- Xu ly movement top-down, gravity/platformer level 4, seeded wind, trap damage, enemy collision, enemy movement, scrolling level 3 va door transition giua level.

`src/core/app_controller.py`

- Quan ly launcher/menu/game loop.
- Chon level va chon thuat toan.
- Goi `AIEvaluator` khi nhan F3/F4.
- Quan ly AI animation va auto-follow.
- Dieu khien manual mode bang phim mui ten.
- Load renderer, assets, tile grid va sound.

`src/core/ai_evaluator.py`

- Chay agent theo ten thuat toan trong registry.
- Tra ve `SearchResult`.
- Tinh success, path cost, elapsed time, visited log.
- Co simulate rieng cho adversarial search.

### 5.3. View

`src/ui/renderer.py`

- Ve grid, HUD, left panel, bottom panel.
- Load backgrounds, character sprites, tile assets, map previews.
- Ve cheese, door, trap, walls, walkable tiles.
- Doc `tile_grid` tu map JSON de render dung sprite theo tile name.

`src/ui/visualizer.py`

- Animate visited cells va path cua AI.
- Dung trong AI visualization loop.

`src/ui/menu_renderer.py`

- Ve main menu, map select, nut pixel-style.

`src/ui/sound_manager.py`

- Singleton quan ly music va SFX.
- SFX hien co: `scan.wav`, `success.wav`, `fail.wav`.

### 5.4. Agents

`src/agents/base_agent.py`

- Interface chinh: `get_action(state)` va `get_visited_log()`.

`src/agents/registry.py`

- Registry 18 thuat toan.
- Ten, nhom, level, agent class, search method, aliases.
- Bao loi ro neu ten thuat toan khong ton tai hoac chua available.

`src/agents/search_result.py`

- Ket qua chuan hoa gom algorithm, group, path, visited, success, elapsed, path_cost, error, history_states.

`src/agents/search_utils.py`

- Helper chung: `manhattan`, `pos_to_action`, `first_step_action`, `minimum_step_cost`, `neighbors_without_cat`, `legal_cardinal_actions`, `walkable_cells`, `within_jump_limit`, `next_unassigned`, `clone_domains`.

## 6. Map JSON Va Tai Nguyen

### 6.1. Cau Truc JSON Map

Map nam trong `src/maps/levels/`. Cac truong chinh:

- `map_info`: id, name, width, height, ai_category, description.
- `tilesets`: map tile id sang name/walkable/cost.
- `layers`: terrain grid 2D.
- `entities`: Jerry, cheese, door, Spike, Tom/boss.
- `zones`: fog, spike patrol path, vung dac biet.
- `environment_params`: scrolling, gravity, wind, boss AI, vision radius.

`src/maps/map_loader.py` validate width/height, terrain dimensions, tile id, entity type va position. Loi map nem `MapValidationError`.

### 6.2. Bang 6 Level

| Level | Map | Category | Size | Co che | Thuat toan |
| --- | --- | --- | --- | --- | --- |
| 1 | Nha Bep | `blind_search` | 15x15 | top-down static, stove cost cao | BFS, DFS, UCS |
| 2 | Phong Khach Tinh Te | `informed_search` | 15x15 | top-down static, rug/stairs co cost | Greedy, A*, IDA* |
| 3 | Ong Khoi | `local_search` | 15x59, viewport 15 | scrolling speed 1, lua/bay cost cao | Hill Climbing, Simulated Annealing, Local Beam |
| 4 | Noc Nha | `complex_environments` | 15x15 | gravity, wind, fog of war, vision radius 2 | Partial Observation, No Observation, AND-OR |
| 5 | San Vuon | `csp` | 15x15 | Spike patrol path, path cost, gai doc | Backtracking, Forward Checking, AC-3 |
| 6 | Nha Kho | `adversarial` | 15x15 | Tom/boss adversarial, trap/cost | Minimax, Alpha-Beta, Expectimax |

### 6.3. Entity Va Door Flow

Campaign flow:

```text
level_1.json -> level_2.json -> level_3.json -> level_4.json -> level_5.json -> level_6.json
```

Door target nam trong entity `door_next.properties.target_map`.

Win condition:

- Jerry den `cheese_pos`, hoac
- Boss/vacuum boss bi danh bai neu level co boss model tuong ung.

Lose condition:

- `loss_reason` khac `None`.
- Jerry HP <= 0.
- Jerry ra ngoai grid.
- Level 3 co the thua vi roi khoi viewport hoac miss cheese khi scrolling.

## 7. Ma Tran 18 Thuat Toan

| Level | Nhom | Thuat toan | Agent | Entry |
| --- | --- | --- | --- | --- |
| 1 | Uninformed Search | BFS | `BFSAgent` | `_bfs` |
| 1 | Uninformed Search | DFS | `DFSAgent` | `_dfs` |
| 1 | Uninformed Search | UCS | `UCSAgent` | `_ucs` |
| 2 | Informed Search | Greedy Best-First | `GreedyAgent` | `_greedy` |
| 2 | Informed Search | A* | `AStarAgent` | `_astar` |
| 2 | Informed Search | IDA* | `IDAStarAgent` | `_ida_star` |
| 3 | Local Search | Hill Climbing | `HillClimbingAgent` | `_shc` |
| 3 | Local Search | Simulated Annealing | `SimulatedAnnealingAgent` | `_sa` |
| 3 | Local Search | Local Beam Search | `LocalBeamSearchAgent` | `_local_beam_search` |
| 4 | Complex Environments | Partial Observation | `PartialObservableAgent` | `_search` |
| 4 | Complex Environments | No Observation | `NoObservationAgent` | `_search` |
| 4 | Complex Environments | AND-OR Search | `AndOrSearchGraphAgent` | `_search` |
| 5 | CSP | Backtracking | `BacktrackingCSPAgent` | `_solve_csp` |
| 5 | CSP | Forward Checking | `ForwardCheckingCSPAgent` | `_solve_csp` |
| 5 | CSP | AC-3 | `AC3CSPAgent` | `_solve_csp` |
| 6 | Adversarial Search | Minimax | `MinimaxAgent` | `get_action` |
| 6 | Adversarial Search | Alpha-Beta | `AlphaBetaAgent` | `get_action` |
| 6 | Adversarial Search | Expectimax | `ExpectimaxAgent` | `get_action` |

Aliases trong registry:

- Greedy Best-First: `Greedy`
- A*: `AStar`
- IDA*: `IDAStar`
- AND-OR Search: `AND-OR`
- Backtracking: `Backtracking CSP`
- AC-3: `AC3`
- Alpha-Beta: `Alpha Beta`

## 8. Mo Ta Tung Nhom Thuat Toan

### 8.1. Level 1 - Uninformed Search

Muc tieu: minh hoa tim kiem khong dung heuristic.

- BFS: duyet theo chieu rong, phu hop tim duong it buoc tren cost dong nhat.
- DFS: duyet sau, de thay khac biet ve thu tu mo rong va khong dam bao toi uu.
- UCS: uu tien tong cost, phu hop map co tile cost khac nhau nhu stove.

Level 1 dat trong nha bep. Tile dac biet:

- `stove`: walkable, cost 3.0.
- Dining table, cabinet, fern plant, island sink, appliances: obstacle.

### 8.2. Level 2 - Informed Search

Muc tieu: minh hoa heuristic va weighted cost.

- Greedy Best-First: uu tien heuristic gan cheese, nhanh nhung co the suboptimal.
- A*: ket hop `g + h`, phu hop tim duong cost tot.
- IDA*: iterative deepening theo nguong heuristic/cost, tiet kiem bo nho hon A*.

Level 2 dat trong phong khach. Tile dac biet:

- `living_rug`: walkable, cost 2.0.
- `stairs`: walkable, cost 1.5.
- Piano, tree bottle, stove pipe, wall clock, chair, windows, living wall: obstacle.

### 8.3. Level 3 - Local Search

Muc tieu: minh hoa han che va tinh ngau nhien/cuc bo cua local search trong man scrolling.

- Hill Climbing: chon neighbor cai thien heuristic; co the ket o local minimum.
- Simulated Annealing: co random acceptance, co the nhan buoc xau hon tuy temperature.
- Local Beam Search: giu nhieu ung vien cuc bo, co seed de tai lap.

Co che hien tai trong controller:

- AI co the tra ve path cuc bo chua den cheese.
- Neu path co it nhat 2 o va buoc tiep theo hop le, UI/F4 xem la followable.
- Jerry di dung `path[1]` ma thuat toan tra ve.
- Sau moi buoc level 3, map scroll va controller re-search tu state moi.
- Khong con heuristic rieng ep Jerry luon di len/toi uu; huong di phai khop mui ten/path cua thuat toan.

Dieu nay giu dung ban chat local search: co the ngau nhien, co the di vong, co the fail, va khong phai luc nao cung toi uu.

### 8.4. Level 4 - Complex Environments

Muc tieu: minh hoa moi truong phuc tap/khong quan sat day du/khong xac dinh.

- Partial Observation: quan ly belief state theo visible positions va replan.
- No Observation: conformant plan, khong dua vao quan sat day du.
- AND-OR Search: lap ke hoach trong moi truong co nondeterministic outcomes.

Co che map:

- `gravity = true`
- `wind_chance = 0.3`
- `vision_radius = 2`
- `fog_of_war` trong zones
- Action level 4 gom move ngang, jump, fast fall va cac bien the jump.

### 8.5. Level 5 - CSP

Muc tieu: dua bai toan di chuyen thanh constraint satisfaction.

- Backtracking: gan vi tri theo thoi gian va kiem tra rang buoc.
- Forward Checking: cat domain cua bien sau khi gan.
- AC-3: arc consistency, co the dung MAC/backtracking co consistency.

Rang buoc chinh:

- Khong di vao wall.
- Khong trung footprint Spike theo patrol path.
- Path theo tung turn phai lien thong/hop le.
- Tranh tile nguy hiem tuy theo cost/constraint cua agent.

Level 5 co `spike_patrol_path` trong zones.

### 8.6. Level 6 - Adversarial Search

Muc tieu: minh hoa tim kiem doi khang va chance node.

- Minimax: Jerry toi da hoa utility, boss toi thieu hoa.
- Alpha-Beta: cung model voi Minimax nhung pruning.
- Expectimax: boss/chance node co distribution.

`AIEvaluator` co simulate rieng cho adversarial search, chay step-by-step va cap nhat enemy state bang `BossLogic`.

## 9. Co Che Game Quan Trong

### 9.1. Action Space

`src/core/action.py`:

- `UP`
- `DOWN`
- `LEFT`
- `RIGHT`
- `STAY`
- `JUMP`
- `JUMP_LEFT`
- `JUMP_RIGHT`

Level 1, 2, 3, 5, 6 chu yeu dung cardinal actions. Level 4 dung platformer action mapping.

### 9.2. Movement Va Physics

Top-down:

- `_step_grid()` tinh candidate theo action.
- Chi di neu candidate trong grid va khong nam trong walls.

Platformer level 4:

- `UP` duoc map thanh `JUMP`.
- `DOWN` lam fast fall.
- `JUMP_LEFT`/`JUMP_RIGHT` ket hop jump va horizontal.
- Gravity cap nhat `jerry_velocity_y`.
- Wind co the lam action ngang thanh `STAY`.

Level 3 scrolling:

- `_initial_scroll_offset()` dat viewport 15x15 quanh Jerry tren map cao.
- `_scroll_state()` dich Jerry, cheese, walls, costs, enemies, door xuong theo viewport.
- Neu Jerry vuot day viewport: lose `fell_outside_viewport`.
- Neu cheese vuot day viewport: lose `missed_cheese`.

### 9.3. Combat/Enemy

`src/core/boss_logic.py`:

- Tinh footprint enemy.
- Kiem tra collision voi Jerry.
- Tinh valid moves.
- Di chuyen greedy theo Jerry voi tie-break xac dinh.

`GameEngine`:

- Trap damage khi Jerry vao tile cost >= 3.0.
- Enemy collision tru HP va stun.
- Enemy co footprint theo type.
- Spike co patrol path neu map khai bao.

## 10. UI, HUD, Visualizer Va Dieu Khien

### 10.1. Launcher Va Menu

`AppController` co cac state chinh:

- Main menu.
- Map select.
- Manual/gameplay mode.
- AI visualization loop.

Menu renderer tai:

- `Assets/ui/main_menu_bg.png`
- `Assets/ui/map_select_bg.png`
- `Assets/ui/victory_bg.png`
- `Assets/previews/map_preview_1.png` den `map_preview_6.png`

### 10.2. Cua So Va Layout

Theo docs UI:

- Cua so game co kich thuoc co dinh 800x600.
- HUD/left panel hien HP, turn, algorithm, AI stats, auto status.
- Grid ve ben phai/trung tam tuy renderer.
- UI chi doc `GameState`, khong nen tu sua game logic.

### 10.3. Dieu Khien

- Mui ten: di chuyen.
- Level 4:
  - `UP`: jump.
  - `DOWN`: fast fall.
  - `LEFT`/`RIGHT`: di ngang.
- `F1`: doi thuat toan cua level hien tai.
- `F3`: chay AI search/visualization.
- `F4`: bat/tat auto-follow theo path AI.
- `R`: restart level.
- `ESC`: thoat ve menu.

### 10.4. F4 Auto-Follow

Y tuong goc tu `FEATURE_F4_AUTO_FOLLOW.md`:

- F3 tim duong va ve visited/path.
- F4 cho Jerry tu dong di theo path da tim.
- Renderer hien `[AUTO: ON]`.
- Khi het path, auto mode tat.

Trang thai hien tai:

- Level 1, 2, 5: auto-follow di theo path thanh cong neu AI tim full path.
- Level 3: local search co the chi dua mot buoc cuc bo; controller van cho di buoc do, scroll, roi re-search.
- Level 4: auto-follow co logic rieng de xu ly platformer va overshoot.
- Level 6: adversarial search step-by-step.

## 11. Assets

### 11.1. Backgrounds, Preview, UI

- `Assets/backgrounds/level_1_bg.png` den `level_6_bg.png`.
- `Assets/previews/map_preview_1.png` den `map_preview_6.png`.
- `Assets/ui/main_menu_bg.png`
- `Assets/ui/map_select_bg.png`
- `Assets/ui/victory_bg.png`

### 11.2. Tiles

Level 1 kitchen assets:

- `dining_table_tile.png`
- `kitchen_cabinet_tile.png`
- `fern_plant_tile.png`
- `stove_tile.png`
- `island_sink_tile.png`
- `appliances_tile.png`

Level 2 living room assets:

- `living_wall_tile.png`
- `wall_clock_tile.png`
- `chair_tile.png`
- `living_rug_tile.png`
- `piano_tile.png`
- `tree_botle_tile.png`
- `stove_pipe_tile.png`
- `stairs_tile.png`
- `windows_tile.png`

Other reusable tiles include grass, fire, water puddle, wooden crate, roof, red carpet and bush sprites.

### 11.3. Characters

`Assets/characters/` gom:

- Jerry: standing, running, sprite sheet.
- Tom: standing, running, attacking, hurt, defeated.
- Spike: standing, running, attacking, hurt, defeated.

Renderer chon sprite theo `last_action` va moving state. Fix Jerry standing animation da duoc ghi lai trong `JERRY_STANDING_ANIMATION_FIX.md`: khi khong bam phim, controller gui `Action.STAY`, renderer ve standing sprites thay vi tiep tuc running.

### 11.4. Sounds

`Assets/sounds/`:

- `scan.wav`
- `success.wav`
- `fail.wav`

Docs cu de xuat them BGM menu/chase `.mp3` va SFX jump, hit, stun, trap, boss.

## 12. PEAS

Tu `PEAS.md`, agent chinh la Jerry/AI controller.

### Performance Measure

- Den cheese/cua dich.
- Giam so buoc va tong path cost.
- Tranh Tom/Spike/boss, trap, lua, viewport death.
- Khong treo, khong loop vo han.
- Hoan thanh dung level-specific objective.

### Environment

- Grid world, co tuong va tile cost.
- Co enemy va hazards.
- Co map static va dynamic.
- Level 3 scrolling.
- Level 4 partially observable, gravity/wind.
- Level 5 constraint voi Spike patrol.
- Level 6 adversarial boss.

### Actuators

- Cardinal move: UP/DOWN/LEFT/RIGHT.
- STAY.
- Platformer actions: JUMP, JUMP_LEFT, JUMP_RIGHT, fast fall via DOWN.

### Sensors

- Full state cho cac level static/search.
- Local visible positions/fog cho partial observation.
- Enemy positions, HP, tile cost, walls, cheese, door.

## 13. Benchmark

`benchmark/README.md` mo ta benchmark cho 18 thuat toan:

- Runner: `benchmark/benchmark_runner.py`.
- Ket qua tho: `benchmark/benchmark_results.csv`.
- Bieu do: `benchmark_time.png`, `benchmark_nodes.png`, `benchmark_path.png`.

Metric:

- Success rate.
- Execution time.
- Nodes expanded.
- Path length.

Nhan xet tu benchmark docs:

- A* va IDA* co uu diem ve duong di va heuristic.
- Greedy nhanh, duyet it node, nhung suboptimal.
- Hill Climbing/Simulated Annealing co the ket local minima.
- AND-OR phu hop nondeterministic environment.
- CSP agents hieu qua nho pruning/consistency.
- Adversarial agents can duoc danh gia step-by-step; benchmark max step co the lam ket qua can dien giai can than.

## 14. Backlog Va Quy Trinh Phat Trien

`REMAINING_WORK_ASSIGNMENT.md` la backlog lich su theo 24 task trong 7 ngay. Tai thoi diem code hien tai, nhieu task da duoc hoan tat trong source. Cac nhom task:

- Giai doan A: dependency, map validation, lifecycle, AI registry.
- Giai doan B: nhom thuat toan 1-3.
- Giai doan C: complex environments level 4.
- Giai doan D: CSP level 5.
- Giai doan E: adversarial level 6.
- Giai doan F: integration, UI, headless tests, benchmark, README/report, release candidate.

Definition of Done chung:

- Code chay qua registry/evaluator.
- Co test headless.
- Khong crash/manual mode va AI mode.
- Renderer/UI hien thi khong vuot viewport.
- Benchmark/doc cap nhat neu thay doi behavior.
- `python scripts\verify.py` pass.

Git workflow tu README/docs:

- Nhanh on dinh: `main`.
- Nhanh tich hop: `develop`.
- Staging/release: `staging`.
- Feature/fix branches dat ten lower-case, dung `-`, co task id khi co the.
- Commit format: `<type>(<task-id>): <mo ta ngan>`.

## 15. Testing Inventory

Theo `pytest.ini`, test chinh nam trong:

- `tests/unit/agents/`
- `tests/unit/core/`
- `tests/integration/`

Test legacy bi exclude:

- `tests/legacy/`

Nhom test quan trong:

- Agent registry va evaluator.
- Search groups 1-3.
- Complex environments.
- CSP agents.
- Adversarial agents.
- Map validation.
- Game lifecycle.
- Gameplay fixes.
- Level 3 scrolling.

Luu y: working tree hien tai co nhieu thay doi Git san co lien quan file test/docs. Khong nen revert neu khong co yeu cau ro.

## 16. Tai Lieu Nguon Da Duoc Gop

Tat ca file markdown cap cao trong `docs/` da duoc doc va gop vao tai lieu nay:

| File | Noi dung da gop |
| --- | --- |
| `ASSETS_INTEGRATION_SUMMARY.md` | Tong ket asset level 1/2, tile_grid, gameplay impact, checklist |
| `FEATURE_F4_AUTO_FOLLOW.md` | F3/F4 workflow, auto-follow, renderer status |
| `JERRY_STANDING_ANIMATION_FIX.md` | Fix standing/running sprite khi dung phim |
| `LEVEL1_KITCHEN_ASSETS_UPDATE.md` | Level 1 kitchen assets, tile usage, technical changes |
| `LEVEL2_ASSETS_UPDATE.md` | Level 2 asset update ban dau |
| `LEVEL2_LIVINGROOM_FINAL_UPDATE.md` | Level 2 living room final assets va mapping |
| `MASTER_DOCUMENTATION.md` | Tong quan MVC, dual-mode, 6 level, workflow |
| `PEAS.md` | PEAS agent/environment |
| `PHYSICS_GUIDE_MEMBER_2.md` | Scrolling level 3, gravity/jump level 4 |
| `QUICK_START_LEVEL2.md` | Cach chay nhanh level 2 va asset list |
| `REMAINING_WORK_ASSIGNMENT.md` | Backlog 24 task, 7-day plan, DoD |
| `RESOURCES_AND_MAP_REQUIREMENTS.md` | Map JSON schema, assets, sounds, UI overlay requirements |
| `SUMMARIZE.md` | Project summary/refactoring status lich su |
| `UI_INTEGRATION_GUIDE.md` | HUD layout va cach doc GameState |

Tai lieu khac duoc doi chieu:

- `README.md`
- `benchmark/README.md`
- `docs/class_diagram.mmd`
- `src/maps/levels/*.json`
- `src/agents/registry.py`
- `src/core/*.py`
- `src/ui/*.py`
- `scripts/verify.py`
- `pytest.ini`

## 17. Huong Dan Cap Nhat MASTER_DOC

Khi thay doi du an:

1. Neu them/sua thuat toan, cap nhat bang 18 thuat toan va registry section.
2. Neu sua map JSON, cap nhat bang 6 level, tile/entity/params.
3. Neu sua UI/F4/physics, cap nhat phan game mechanics va controls.
4. Neu them asset, cap nhat phan Assets.
5. Neu thay doi test/verify/benchmark, cap nhat phan Testing va Benchmark.
6. Neu co file docs moi, them vao bang "Tai Lieu Nguon Da Duoc Gop".
7. Chay `python scripts\verify.py` truoc khi xem tai lieu la ban release-ready.

## 18. Ket Luan

Du an hien la mot game AI/Pygame co kien truc kha ro:

- `GameState` giu state bat bien.
- `GameEngine` la noi duy nhat xu ly luat game.
- `Renderer` va `Visualizer` chi hien thi.
- `AIEvaluator` va `registry` chuan hoa 18 agent.
- 6 level tuong ung 6 nhom AI.
- Docs cu da duoc hop nhat vao file nay, nhung van nen giu lai de tra cuu chi tiet tung chang asset/feature.

`MASTER_DOC.md` nen duoc xem la tai lieu tong hop chinh khi onboarding, lam bao cao, review kien truc, hoac tiep tuc phat trien du an.