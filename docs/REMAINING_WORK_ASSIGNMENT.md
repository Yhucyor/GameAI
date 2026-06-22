# BACKLOG HOÀN THIỆN GAME TRONG 7 NGÀY

Tài liệu này liệt kê các task còn lại để hoàn thiện **Tom & Jerry: AI Escape**
trong 7 ngày, từ **22/06/2026 đến 28/06/2026**. Backlog không gán task cho cá
nhân; nhóm tự nhận task theo năng lực và khả năng làm song song.

## 1. Điều kiện hoàn thành bắt buộc

- Campaign Mode chơi liên tục từ level 1 đến level 6.
- Sáu level có gameplay, điều kiện thắng/thua và chuyển màn ổn định.
- Có đủ **18 thuật toán**, chia thành 6 nhóm, mỗi nhóm 3 thuật toán.
- Cả 18 thuật toán được đăng ký, chạy được, có test và có kết quả benchmark.
- AI Mode không trả về `Unknown`, không treo và có giới hạn thời gian.
- Bộ test logic chạy headless bằng một lệnh.
- README và báo cáo phản ánh đúng trạng thái thực tế của dự án.
- Có release candidate được kiểm tra trên clean checkout.

## 2. Ma trận 18 thuật toán

Đây là danh sách chính thức dùng để kiểm đếm, tích hợp và benchmark. `IDSAgent`
hiện có được giữ như thuật toán bổ sung, không thay thế một mục trong danh sách.

| Nhóm | Level | Thuật toán 1 | Thuật toán 2 | Thuật toán 3 | Hiện trạng |
| --- | --- | --- | --- | --- | --- |
| **Uninformed Search** | 1 | BFS | DFS | UCS | Đã có code |
| **Informed Search** | 2 | Greedy Best-First | A* | IDA* | Đã có code |
| **Local Search** | 3 | Hill Climbing | Simulated Annealing | Local Beam Search | Đã có code |
| **Complex Environments** | 4 | Partial Observation | No Observation | AND-OR Search | Đã có code, chưa tích hợp hoàn chỉnh |
| **CSP** | 5 | Backtracking | Forward Checking | AC-3 | Thiếu Forward Checking và AC-3 |
| **Adversarial Search** | 6 | Minimax | Alpha-Beta | Expectimax | Thiếu cả ba |

Mỗi thuật toán phải có:

1. Tên duy nhất trong AI registry.
2. Implementation hoặc class riêng có thể gọi qua interface chung.
3. Kết quả chuẩn hóa: `path/actions`, `visited`, `success`, `time`, `cost`.
4. Ít nhất một test thành công và một test biên/thất bại.
5. Một dòng riêng trong kết quả benchmark chính thức.

## 3. Quy ước backlog

- **P0:** Chặn game, chặn tích hợp hoặc chặn yêu cầu 18 thuật toán.
- **P1:** Bắt buộc trước release nhưng không chặn task khác ngay lập tức.
- **P2:** Cải thiện chất lượng; chỉ làm sau khi toàn bộ P0/P1 đạt nghiệm thu.
- Trạng thái task dùng: `TODO`, `IN PROGRESS`, `REVIEW`, `DONE`, `BLOCKED`.
- Một task chỉ chuyển sang `DONE` khi đạt toàn bộ tiêu chí nghiệm thu.

## 4. Backlog task còn lại

### Giai đoạn A - Ổn định nền móng

#### T01 - Chuẩn hóa dependency và lệnh chạy

- **Trạng thái:** DONE - `requirements-dev.txt`, `pytest.ini`, `scripts/verify.py`.
- **Ưu tiên:** P0
- **Phạm vi:** Bổ sung dependency cho game, test và benchmark; thống nhất lệnh
  chạy game, test, compile và benchmark.
- **Đầu ra:** File dependency đầy đủ; không còn tình trạng môi trường có Pygame
  nhưng thiếu pytest/pandas/matplotlib.
- **Nghiệm thu:** Cài đặt trên môi trường sạch và import được toàn bộ source.
- **Phụ thuộc:** Không.

#### T02 - Validate schema của sáu map

- **Trạng thái:** DONE - sáu map qua schema; lỗi map có thông báo theo field.
- **Ưu tiên:** P0
- **Phạm vi:** Kiểm tra `width`, `height`, số hàng/cột terrain, tileset, entity
  bắt buộc, tọa độ entity, zones và environment parameters.
- **Đầu ra:** Map loader báo lỗi có tên file và trường sai thay vì tiếp tục với
  state không hợp lệ.
- **Nghiệm thu:** Sáu map hợp lệ; map cố ý sai kích thước bị từ chối bằng test.
- **Phụ thuộc:** T01.

#### T03 - Sửa game lifecycle

- **Trạng thái:** DONE - win/lose, terminal step, restart và transition có test.
- **Ưu tiên:** P0
- **Phạm vi:** Định nghĩa rõ win, lose, stun, hồi phục, rơi khỏi viewport, hết HP,
  boss defeat và chuyển level.
- **Đầu ra:** `is_win()` và `is_lose()` phản ánh đúng gameplay; không còn trường
  hợp HP bằng 0 nhưng game chạy vô hạn.
- **Nghiệm thu:** Có test cho win, lose, stun, restart và transition.
- **Phụ thuộc:** T02.

#### T04 - Tạo AI registry và interface kết quả chung

- **Trạng thái:** DONE - registry đủ 18 mục, hiện 13 available và 5 planned.
- **Ưu tiên:** P0
- **Phạm vi:** Thay chuỗi `if/elif` trong evaluator bằng registry; đồng bộ tên
  giữa controller, agent và benchmark; chuẩn hóa `SearchResult`.
- **Đầu ra:** Registry chứa đúng 18 thuật toán bắt buộc; tên sai báo lỗi rõ ràng.
- **Nghiệm thu:** Test duyệt đủ 18 tên; mục đã cài tạo đúng implementation; mục
  thuộc T13, T14, T16-T18 báo `unavailable` rõ ràng cho đến khi được triển khai.
- **Phụ thuộc:** T01.

### Giai đoạn B - Hoàn thiện nhóm thuật toán 1-3

#### T05 - Chuẩn hóa Uninformed Search

- **Trạng thái:** DONE - BFS/DFS/UCS qua interface chung và test no-path/cost.
- **Ưu tiên:** P0
- **Thuật toán:** BFS, DFS, UCS.
- **Phạm vi:** Đưa ba agent qua interface chung; thống nhất path, visited và no-path.
- **Nghiệm thu:** Ba thuật toán chạy trên level 1; BFS/UCS tìm đường tối ưu trên
  map đồng chi phí; DFS kết thúc trên map không có lời giải.
- **Phụ thuộc:** T04.

#### T06 - Chuẩn hóa Informed Search

- **Trạng thái:** DONE - Greedy/A*/IDA* tích hợp; A*/IDA* hỗ trợ cost nhỏ hơn 1.
- **Ưu tiên:** P0
- **Thuật toán:** Greedy Best-First, A*, IDA*.
- **Phạm vi:** Thống nhất heuristic, path cost và giới hạn tìm kiếm.
- **Nghiệm thu:** Ba thuật toán chạy trên level 2; A* và IDA* trả đường hợp lệ;
  benchmark ghi đúng tổng cost thay vì chỉ độ dài path.
- **Phụ thuộc:** T04.

#### T07 - Sửa Level 3 scrolling

- **Trạng thái:** DONE - coordinate đồng bộ; có test thắng, rơi và 100 tick.
- **Ưu tiên:** P0
- **Phạm vi:** Sửa terrain 60/59 hàng, loại bỏ spawn âm, tách world coordinate
  khỏi viewport coordinate, đồng bộ walls/costs/cheese/door khi scroll.
- **Nghiệm thu:** Jerry spawn trong viewport; chơi tay có thể thắng và thua; chạy
  100 turn không sinh tọa độ bất hợp lệ.
- **Phụ thuộc:** T02, T03.

#### T08 - Tích hợp Local Search

- **Trạng thái:** DONE - ba agent có giới hạn; SA/Beam tái lập theo seed.
- **Ưu tiên:** P0
- **Thuật toán:** Hill Climbing, Simulated Annealing, Local Beam Search.
- **Phạm vi:** Kết nối ba agent với state/goal của level 3; thêm seed và giới hạn
  iteration để kết quả hữu hạn và tái lập được.
- **Nghiệm thu:** Cả ba thuật toán có kết quả success hoặc failure rõ ràng, không
  treo; mỗi thuật toán có test local optimum/no-path phù hợp.
- **Phụ thuộc:** T04, T07.

### Giai đoạn C - Hoàn thiện nhóm thuật toán 4

#### T09 - Hoàn thiện physics và observation Level 4

- **Trạng thái:** DONE - physics, seeded wind, fog cells và local observation dùng
  chung transition/observation model.
- **Ưu tiên:** P0
- **Phạm vi:** Gravity, jump, jump-left/right, collision, wind, fog và observation.
  Engine và agent phải dùng cùng transition model.
- **Nghiệm thu:** Không đi xuyên tường; chơi tay tới được cheese; cùng seed tạo
  cùng kết quả gió.
- **Phụ thuộc:** T02, T03.

#### T10 - Tích hợp Complex Environments

- **Trạng thái:** DONE - ba agent qua registry, có giới hạn node/belief và scenario
  test riêng; AI Mode trên map chính kết thúc hữu hạn.
- **Ưu tiên:** P0
- **Thuật toán:** Partial Observation, No Observation, AND-OR Search.
- **Phạm vi:** Chuẩn hóa belief state, sensor model, nondeterministic outcomes và
  giới hạn depth/nodes/time.
- **Nghiệm thu:** Ba thuật toán chạy qua registry; có scenario nhỏ chứng minh đúng
  đặc tính từng thuật toán; AI Mode không treo trên map chính.
- **Phụ thuộc:** T04, T09.

### Giai đoạn D - Hoàn thiện nhóm thuật toán 5

#### T11 - Sửa constraint model của Level 5

- **Ưu tiên:** P0
- **Phạm vi:** Sửa parser `spike_patrol_path`, đồng bộ tọa độ, timeline, patrol
  cycle và collision theo turn.
- **Nghiệm thu:** Spike đi đúng path trong JSON; cùng turn không cho Jerry và
  Spike chiếm cùng vị trí.
- **Phụ thuộc:** T02, T03.

#### T12 - Chuẩn hóa Backtracking CSP

- **Ưu tiên:** P0
- **Phạm vi:** Đưa agent hiện có qua CSP interface chung; domain là vị trí theo
  thời gian, constraint gồm tường, adjacency và Spike collision.
- **Nghiệm thu:** Tìm được assignment hợp lệ trên level 5 và phát hiện no-solution.
- **Phụ thuộc:** T04, T11.

#### T13 - Cài đặt Forward Checking

- **Ưu tiên:** P0
- **Phạm vi:** Cài forward checking trên cùng CSP model; loại giá trị domain vi
  phạm ngay sau mỗi assignment; ghi nodes expanded và backtracks.
- **Nghiệm thu:** Kết quả đúng như Backtracking và giảm domain thực sự; có test
  chứng minh pruning được thực hiện.
- **Phụ thuộc:** T11, T12.

#### T14 - Cài đặt AC-3

- **Ưu tiên:** P0
- **Phạm vi:** Cài queue of arcs, `revise`, phát hiện domain rỗng và tích hợp với
  bước giải CSP để tạo plan hoàn chỉnh.
- **Nghiệm thu:** AC-3 có implementation/test riêng, tạo một dòng benchmark riêng
  và không chỉ là tên alias của Backtracking.
- **Phụ thuộc:** T11, T12.

### Giai đoạn E - Hoàn thiện nhóm thuật toán 6

#### T15 - Xây dựng adversarial game model Level 6

- **Ưu tiên:** P0
- **Phạm vi:** Định nghĩa player turn, boss turn, legal actions, HP, trap, terminal
  state, utility và stochastic transition cho boss.
- **Nghiệm thu:** Có thể chơi tay tới win/lose; clone/simulate state không sửa
  trực tiếp state thật.
- **Phụ thuộc:** T02, T03.

#### T16 - Cài đặt Minimax

- **Ưu tiên:** P0
- **Phạm vi:** Minimax với depth limit, terminal utility và tie-breaking xác định.
- **Nghiệm thu:** Chọn action đúng trên game tree nhỏ; kết thúc trong time budget.
- **Phụ thuộc:** T04, T15.

#### T17 - Cài đặt Alpha-Beta

- **Ưu tiên:** P0
- **Phạm vi:** Alpha-Beta pruning trên cùng evaluation model với Minimax; ghi số
  node duyệt và số nhánh bị cắt.
- **Nghiệm thu:** Trả cùng action/utility với Minimax trên tree xác định và duyệt
  không nhiều node hơn; có implementation và benchmark row riêng.
- **Phụ thuộc:** T16.

#### T18 - Cài đặt Expectimax

- **Ưu tiên:** P0
- **Phạm vi:** Chance node và probability distribution cho boss/wind; validate
  tổng xác suất và tính expected utility.
- **Nghiệm thu:** Chọn action đúng trên cây xác suất nhỏ; chạy được trên level 6
  với seed và time limit.
- **Phụ thuộc:** T04, T15.

### Giai đoạn F - Tích hợp, kiểm thử và bàn giao

#### T19 - Tích hợp Campaign và AI Mode 1-6

- **Ưu tiên:** P0
- **Phạm vi:** Chuyển level, restart, Escape, manual/AI mode, timeout, success và
  failure message.
- **Nghiệm thu:** Chơi liên tục 1-6 không cần khởi động lại; mỗi level hiển thị và
  chạy đúng ba thuật toán trong nhóm.
- **Phụ thuộc:** T05-T18.

#### T20 - Hoàn thiện UI, HUD và fallback tài nguyên

- **Ưu tiên:** P1
- **Phạm vi:** HP, stun, turn, level, algorithm stats, boss HP, fog, viewport;
  xử lý tile/audio thiếu mà không crash.
- **Nghiệm thu:** UI không vẽ ngoài viewport; game chạy được khi thiếu optional
  audio hoặc tile có fallback.
- **Phụ thuộc:** T03, T07, T09, T11, T15.

#### T21 - Chuyển test demo thành test headless

- **Ưu tiên:** P0
- **Phạm vi:** Bỏ Pygame event loop và `sys.exit()` khỏi test logic; thêm test
  map, lifecycle, registry, 18 thuật toán và campaign smoke.
- **Nghiệm thu:** `pytest -q` tự kết thúc, không mở cửa sổ và không phụ thuộc input.
- **Phụ thuộc:** Được làm song song và hoàn tất sau T19.

#### T22 - Benchmark đủ 18 thuật toán

- **Ưu tiên:** P0
- **Phạm vi:** Dùng interface chung thay vì gọi private method; ghi algorithm,
  group, map/scenario, seed, success, time, nodes, path length/cost và memory nếu có.
- **Nghiệm thu:** CSV có đúng 18 dòng thuật toán; mỗi nhóm đủ 3; một lệnh tạo lại
  CSV và biểu đồ; failure không bị tính là success chỉ vì path khác rỗng.
- **Phụ thuộc:** T04-T18, T21.

#### T23 - Đồng bộ README, PEAS và báo cáo

- **Ưu tiên:** P1
- **Phạm vi:** Cập nhật cách chạy, ma trận 18 thuật toán, đặc tính môi trường từng
  level, kết quả benchmark và giới hạn của từng phương pháp.
- **Nghiệm thu:** Báo cáo có 6 nhóm x 3 thuật toán; tên và số liệu khớp registry/CSV.
- **Phụ thuộc:** T22.

#### T24 - Regression, clean install và release candidate

- **Ưu tiên:** P0
- **Phạm vi:** Clean checkout/install, compile, full test, campaign 1-6, AI Mode,
  benchmark và hai lần diễn tập demo.
- **Nghiệm thu:** Hai lần demo liên tiếp không crash; không còn bug P0/P1; gắn tag
  release sau lần diễn tập cuối.
- **Phụ thuộc:** T19-T23.

## 5. Lịch thực hiện 7 ngày

| Ngày | Task phải hoàn thành | Cổng chất lượng cuối ngày |
| --- | --- | --- |
| **22/06 - Ngày 1** | T01, T02, T03, bắt đầu T04/T21 | Sáu map validate; lifecycle có test; registry có danh sách 18 |
| **23/06 - Ngày 2** | T04, T05, T06, T07 | Level 1-3 chơi được; 6 thuật toán nhóm 1-2 chạy qua registry |
| **24/06 - Ngày 3** | T08, T09, T10 | Đủ 9 thuật toán nhóm 1-3 và 3 thuật toán nhóm 4 chạy hữu hạn |
| **25/06 - Ngày 4** | T11, T12, T13, T14, bắt đầu T15 | Nhóm CSP đủ 3 implementation/test; Level 5 chơi được |
| **26/06 - Ngày 5** | T15, T16, T17, T18, bắt đầu T19 | Nhóm adversarial đủ 3; registry đạt đủ 18/18 |
| **27/06 - Ngày 6** | T19, T20, T21, T22, bắt đầu T23 | Campaign 1-6 ổn định; test xanh; CSV đủ 18 dòng |
| **28/06 - Ngày 7** | T23, T24 | Clean install, hai lần diễn tập và release candidate |

## 6. Thứ tự nhận task để làm song song

Sau khi T01-T04 hoàn thành, backlog có thể tách thành các nhánh độc lập:

- **Luồng 1:** T05 -> T06 -> T15 -> T16 -> T17.
- **Luồng 2:** T07 -> T08 -> T09 -> T20.
- **Luồng 3:** T10 -> T11 -> T12 -> T13/T14 -> T18.
- **Luồng liên tục:** T21 bổ sung test theo từng task đã merge.
- **Luồng cuối:** T19 -> T22 -> T23 -> T24.

Nhóm có thể tự nhận task ở mỗi luồng; không cần giữ cố định một người cho cả
luồng nếu bàn giao có test và mô tả rõ interface.

## 7. Definition of Done chung

Một task chỉ được chuyển sang `DONE` khi:

1. Hành vi chạy từ entry point hoặc interface thật, không chỉ từ script riêng.
2. Có test success và test failure/edge case liên quan.
3. `pytest -q` và `compileall` không lỗi, không mở cửa sổ Pygame.
4. Không hard-code level bằng tên file nếu map có metadata tương ứng.
5. Không làm hỏng task đã hoàn thành trước đó.
6. Có hướng dẫn kiểm tra hoặc số liệu benchmark khi phù hợp.
7. Tài liệu liên quan được cập nhật cùng thay đổi.

## 8. Quy tắc giảm phạm vi

Không được cắt bất kỳ thuật toán nào trong ma trận 18. Nếu trễ tiến độ, cắt theo
thứ tự sau:

1. Animation và hiệu ứng âm thanh mới.
2. Polish menu và sprite mới.
3. Map chính quá phức tạp cho một thuật toán thì thêm scenario nhỏ để chứng minh,
   nhưng thuật toán vẫn phải có implementation, test và benchmark.
4. Giảm depth/iteration/time budget có giải thích, không bỏ thuật toán.
5. Dừng các thuật toán ngoài danh sách chính thức như IDS khỏi benchmark release.

Mục tiêu là đủ 18 thuật toán có bằng chứng chạy đúng, đồng thời giữ campaign 6
màn ổn định và có thể trình diễn trong thời gian giới hạn.
