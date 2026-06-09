# Kiến Trúc Dự Án: Tom & Jerry AI Escape

Dưới đây là sơ đồ lớp (Class Diagram) tổng quan thể hiện cấu trúc hiện tại của dự án theo chuẩn thiết kế MVC kết hợp với Strategy Pattern cho các thuật toán AI.

## 1. Class Diagram (Mermaid)

Bạn có thể copy đoạn code dưới đây và dán vào [draw.io](https://app.diagrams.net/) (chọn tính năng *Arrange > Insert > Advanced > Mermaid*) hoặc xem trực tiếp trên các trình duyệt hỗ trợ file Markdown.

```mermaid
classDiagram
    %% Entry Point
    class main {
        <<entry_point>>
        +main()
    }
    
    %% Controller (Điều hướng chính)
    class AppController {
        -state: str
        -selected_level: int
        -engine: GameEngine
        -renderer: Renderer
        -menu_renderer: MenuRenderer
        -sound_manager: SoundManager
        +__init__()
        +run()
        +start_game()
        +run_manual_game_loop(clock)
        +run_ai_visualization_loop(clock)
    }

    class Visualizer {
        -renderer: Renderer
        -sound_manager: SoundManager
        +animate_search()
    }

    %% Models (Dữ liệu và Logic game)
    class GameEngine {
        -state: GameState
        -door_pos: tuple
        -map_path: str
        +__init__(map_path)
        +load_map()
        +check_level_transition()
    }

    class GameState {
        -grid_size: int
        -walls: set
        -jerry_pos: tuple
        -tom_pos: tuple
        -cheese_pos: tuple
        +apply_jerry_move(action)
        +is_win()
        +is_lose()
    }

    %% Views (Giao diện)
    class MenuRenderer {
        -screen: pygame.Surface
        -assets_dir: str
        +draw_main_menu()
        +draw_map_select()
        +draw_pixel_button()
    }

    class Renderer {
        -screen: pygame.Surface
        +draw_state(state)
        +draw_visited_cells(cells)
        +draw_path(path)
    }

    class SoundManager {
        <<Singleton>>
        -sounds: dict
        +get_instance()$
        +load_sfx()
        +play_sfx()
    }

    %% AI / Algorithms (Strategy Pattern)
    class BaseAgent {
        <<Abstract>>
        #_visited_log: list
        +get_action(state)*
        +get_visited_log()
    }

    %% Relationships
    main --> AppController : Khởi tạo
    AppController *-- GameEngine : Chứa Model
    AppController *-- MenuRenderer : Chứa View (Menu)
    AppController *-- Renderer : Chứa View (Game)
    AppController *-- Visualizer : Giao việc diễn hoạt
    AppController --> SoundManager : Gọi âm thanh
    Visualizer --> Renderer : Dùng để vẽ đồ họa
    Visualizer --> SoundManager : Phát âm thanh quét
    GameEngine *-- GameState : Quản lý trạng thái
    
    AppController ..> BaseAgent : Gọi thuật toán để duyệt
    
    BaseAgent <|-- BFSAgent
    BaseAgent <|-- DFSAgent
    BaseAgent <|-- UCSAgent
    BaseAgent <|-- HillClimbingAgent
    BaseAgent <|-- SimulatedAnnealingAgent
    BaseAgent <|-- LocalBeamSearchAgent
```

---

## 2. Đánh Giá Kiến Trúc Hiện Tại

Cấu trúc mã nguồn của chúng ta hiện tại đã đi theo **mô hình MVC (Model - View - Controller)** khá chuẩn mực trong thiết kế Game UI:
- **Model (`GameEngine`, `GameState`):** Chỉ giữ dữ liệu lưới bản đồ, trạng thái tọa độ Tom/Jerry và các quy tắc thắng/thua. Hoàn toàn không dính dáng đến Pygame.
- **View (`MenuRenderer`, `Renderer`, `Visualizer`):** Chỉ làm nhiệm vụ nhận tọa độ hoặc chỉ thị để vẽ (Blit) lên màn hình, quản lý vòng lặp animation đồ họa chuyên biệt.
- **Controller (`AppController`):** Nhận phím bấm (Event) từ người chơi, điều phối việc gọi AI (Model), ra lệnh cho Engine tính toán, rồi yêu cầu Renderer/Visualizer vẽ lại màn hình.
- **Strategy / AI Layer (`agents/`):** Tách biệt toàn bộ AI ra thành các module thừa kế chung một interface `BaseAgent`.

### Ưu điểm
1. **Tính mở rộng cao:** Dễ dàng bổ sung thuật toán AI mới (ví dụ A*) bằng cách kế thừa `BaseAgent`.
2. **Tuân thủ Single Responsibility (SRP):** Việc diễn hoạt AI vòng lặp `while is_running` vốn dĩ rất phức tạp nay đã được tách hoàn toàn vào `Visualizer`, giúp `AppController` không bị quá tải.
3. **Dễ test và chấm điểm:** Logic thuật toán tách biệt khỏi View, giúp test logic thuần túy trên Console (CLI).

### Đề Xuất Nâng Cấp Cuối Cùng (Nếu muốn)
Dù đã cực kỳ hoàn hảo, dự án vẫn còn 1 điểm có thể tinh chỉnh nếu bạn muốn đạt đến cảnh giới cao nhất của code sạch:

**Tách Logic chấm điểm AI khỏi Controller**
- **Vấn đề:** Hiện tại `AppController.run_ai_visualization_loop` vẫn đang ôm phần việc chạy vòng lặp để so sánh 6 thuật toán xem cái nào tìm ra đường ngắn nhất.
- **Đề xuất:** Việc chấm điểm/so sánh này có thể tách ra thành class `AIEvaluator`. Controller chỉ việc lấy kết quả từ Evaluator rồi vứt sang cho Visualizer.

### Kết luận
Cấu trúc hiện tại đã **đạt chuẩn MVC mở rộng cực kỳ chặt chẽ** và rất dễ hiểu. Đây là một bộ khung lý tưởng để bảo vệ và báo cáo với giảng viên!
