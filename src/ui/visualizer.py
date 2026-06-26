import time
import pygame
import sys
from ui.renderer import Renderer
from ui.sound_manager import SoundManager

COLORS = {
    'bg': (10, 8, 20),
    'panel': (20, 15, 35),
    'text': (245, 245, 250),
    'text_dim': (130, 125, 150),
    'title': (0, 229, 255),
    'title_glow': (0, 150, 200),
}

class Visualizer:
    """Lớp điều phối Animation, diễn hoạt quá trình duyệt đồ thị và vẽ bảng thống kê."""
    
    def __init__(self, renderer: Renderer):
        self.renderer = renderer
        self.sound_manager = SoundManager.get_instance()
        # Đảm bảo đã init pygame font từ trước
        self.font_info = pygame.font.SysFont("Courier New", 16, bold=True)
        
    def animate_search(self, state, visited_log: list, path: list, algo_name: str, success: bool, clock, auto_close=False, time_ms: float = 0.0, history_states=None, algo_group: str = ""):
        speed = 0.05
        drawn_visited = []
        is_running = True
        idx = 0
        
        status = "SCANNING"
        sound_triggered = False
        finished_frames = 0
        max_finished_frames = 60  # 2 giây ở 30 FPS
        if history_states:
            max_finished_frames = len(history_states) * 6 + 30 # Chờ hết animation + 1s

        while is_running:
            # Ngăn lỗi chia cho 0 khi speed quá nhỏ
            safe_speed = max(0.001, speed)
            sound_throttle = max(1, int(0.08 / safe_speed))
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        is_running = False
                    elif event.key == pygame.K_UP:
                        speed = max(0.005, speed - 0.01)
                    elif event.key == pygame.K_DOWN:
                        speed = speed + 0.01
                    elif event.key == pygame.K_SPACE:
                        speed = 0.0
                    elif event.key == pygame.K_s:
                        idx = len(visited_log)
                        status = "FINISHED" if success else "STUCK"
                        finished_frames = max_finished_frames  # Bỏ qua luôn thời gian chờ 2s cuối
            if status == "SCANNING":
                if idx < len(visited_log):
                    pos = visited_log[idx]
                    drawn_visited.append(pos)
                    
                    if speed > 0 and idx % sound_throttle == 0:
                        self.sound_manager.play_sfx("scan", volume=0.1)
                        
                    idx += 1
                else:
                    status = "FINISHED" if success else "STUCK"

            # 1. Vẽ nền map và các ô đã thăm
            current_draw_state = state
            if history_states and status in ["FINISHED", "STUCK"]:
                frame_idx = finished_frames // 6  # 6 frames per step (0.2s)
                if frame_idx >= len(history_states):
                    frame_idx = len(history_states) - 1
                current_draw_state = history_states[frame_idx]
            
            self.renderer.draw_state(current_draw_state, flip=False)
            self.renderer.draw_visited_cells(drawn_visited, flip=False)
            
            # 2. Vẽ đường đi nếu hoàn thành
            if status in ["FINISHED", "STUCK"]:
                if success and path:
                    self.renderer.draw_path(path, flip=False)
                    if not sound_triggered:
                        self.sound_manager.play_sfx("success", volume=0.5)
                        sound_triggered = True
                else:
                    if not sound_triggered:
                        self.sound_manager.play_sfx("fail", volume=0.5)
                        sound_triggered = True
                
                if auto_close:
                    finished_frames += 1
                    if finished_frames >= max_finished_frames:
                        is_running = False

            # 3. Update Renderer Stats (in left panel)
            self.renderer.selected_algorithm = algo_name
            self.renderer.ai_stats = {
                'nodes_visited': len(drawn_visited) if status == "SCANNING" else len(visited_log),
                'nodes_visited_str': f"{len(drawn_visited)} / {len(visited_log)}",
                'path_length': len(path) if success else 0,
                'path_length_str': f"{len(path)} / {len(path)}" if status in ["FINISHED", "STUCK"] and success else f"0 / {len(path) if path else 0}",
                'time_taken': time_ms / 1000.0,
                'success': success,
                'status': status,
                'group': algo_group
            }
            
            # 4. Vẽ thanh hướng dẫn phím bấm
            ox = self.renderer.left_panel_width
            instr_w = self.renderer.window_width - self.renderer.left_panel_width - 20
            instr_rect = pygame.Rect(ox + 10, self.renderer.window_height - 40, instr_w, 30)
            instr_surf = pygame.Surface((instr_rect.width, instr_rect.height), pygame.SRCALPHA)
            instr_surf.fill((20, 18, 32, 210))
            self.renderer.screen.blit(instr_surf, instr_rect.topleft)
            pygame.draw.rect(self.renderer.screen, COLORS['text_dim'], instr_rect, 1, border_radius=5)
            
            hint_str = "UP/DOWN: Tốc độ | SPACE: Tối đa | S: Bỏ qua (Skip) | ESC: Thoát"
            hint_surf = self.font_info.render(hint_str, True, COLORS['text'])
            self.renderer.screen.blit(hint_surf, hint_surf.get_rect(center=instr_rect.center))
            
            # 5. Vẽ Left Panel (bên trái)
            self.renderer.available_algos = ["Thuật toán Benchmark"]
            self.renderer.draw_left_panel(state, is_benchmark=True)

            pygame.display.flip()
            
            if status == "SCANNING" and speed > 0:
                time.sleep(speed)
            else:
                clock.tick(30)
