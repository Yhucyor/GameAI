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
        
    def animate_search(self, state, visited_log: list, path: list, algo_name: str, success: bool, clock, auto_close=False):
        speed = 0.05
        drawn_visited = []
        is_running = True
        idx = 0
        
        status = "SCANNING"
        sound_triggered = False
        finished_frames = 0
        max_finished_frames = 60  # 2 giây ở 30 FPS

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
            self.renderer.draw_state(state, flip=False)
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

            # 3. Vẽ bảng Stats Panel
            panel_rect = pygame.Rect(10, 10, 360, 120)
            panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
            panel_surf.fill((20, 18, 32, 210))
            self.renderer.screen.blit(panel_surf, panel_rect.topleft)
            pygame.draw.rect(self.renderer.screen, COLORS['title'], panel_rect, 2, border_radius=5)

            algo_surf = self.font_info.render(f"Thuật Toán: {algo_name}", True, COLORS['title'])
            status_color = (100, 255, 100) if status == "FINISHED" else ((255, 64, 129) if status == "STUCK" else (0, 229, 255))
            status_surf = self.font_info.render(f"Trạng Thái: {status}", True, status_color)
            nodes_surf = self.font_info.render(f"Ô đã quét: {len(drawn_visited)} / {len(visited_log)}", True, COLORS['text'])
            path_len_str = str(len(path)) if success else "N/A"
            path_surf = self.font_info.render(f"Độ dài đường đi: {path_len_str}", True, COLORS['text'])
            
            self.renderer.screen.blit(algo_surf, (20, 15))
            self.renderer.screen.blit(status_surf, (20, 40))
            self.renderer.screen.blit(nodes_surf, (20, 65))
            self.renderer.screen.blit(path_surf, (20, 90))

            # 4. Vẽ thanh hướng dẫn phím bấm
            instr_rect = pygame.Rect(10, self.renderer.grid_size * self.renderer.cell_size - 40, self.renderer.grid_size * self.renderer.cell_size - 20, 30)
            instr_surf = pygame.Surface((instr_rect.width, instr_rect.height), pygame.SRCALPHA)
            instr_surf.fill((20, 18, 32, 210))
            self.renderer.screen.blit(instr_surf, instr_rect.topleft)
            pygame.draw.rect(self.renderer.screen, COLORS['text_dim'], instr_rect, 1, border_radius=5)
            
            hint_str = "UP: Tăng tốc | DOWN: Giảm tốc | SPACE: Nhảy nhanh | ESC: Thoát"
            hint_surf = self.font_info.render(hint_str, True, COLORS['text'])
            self.renderer.screen.blit(hint_surf, hint_surf.get_rect(center=instr_rect.center))

            pygame.display.flip()
            
            if status == "SCANNING" and speed > 0:
                time.sleep(speed)
            else:
                clock.tick(30)
