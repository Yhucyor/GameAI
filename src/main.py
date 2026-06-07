import pygame
import sys
import os

from core.game_engine import GameEngine
from ui.renderer import Renderer

# Thiết lập đường dẫn tương đối để tìm thư mục maps
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAPS_DIR = os.path.join(os.path.dirname(BASE_DIR), "maps")

# Định nghĩa các màu sắc cho Menu
COLORS = {
    'bg': (30, 30, 30),
    'text': (240, 240, 240),
    'title': (255, 215, 0),
    'btn_normal': (70, 70, 70),
    'btn_hover': (100, 100, 100),
    'btn_active': (46, 204, 113),
    'play_btn': (231, 76, 60),
    'play_hover': (250, 90, 80)
}

class MainApp:
    def __init__(self):
        pygame.init()
        self.width, self.height = 800, 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Main Menu")
        
        self.font_title = pygame.font.SysFont("Arial", 56, bold=True)
        self.font_btn = pygame.font.SysFont("Arial", 32, bold=True)
        
        # Trạng thái ban đầu
        self.state = "MENU"
        self.selected_level = 1
        self.levels = [1, 2, 3, 4, 5, 6]
        
        # Khai báo các đối tượng trong quá trình chơi game
        self.engine = None
        self.renderer = None

    def draw_menu(self, mouse_pos):
        self.screen.fill(COLORS['bg'])
        
        # Vẽ tiêu đề
        title_surf = self.font_title.render("AI Escape: Menu", True, COLORS['title'])
        title_rect = title_surf.get_rect(center=(self.width // 2, 100))
        self.screen.blit(title_surf, title_rect)
        
        # Vẽ các nút chọn Level (1 đến 6)
        self.level_rects = {}
        start_x = 150
        start_y = 250
        spacing_x = 180
        spacing_y = 100
        
        for i, lvl in enumerate(self.levels):
            x = start_x + (i % 3) * spacing_x
            y = start_y + (i // 3) * spacing_y
            
            rect = pygame.Rect(x, y, 120, 60)
            self.level_rects[lvl] = rect
            
            # Đổi màu khi hover hoặc đang được chọn
            if lvl == self.selected_level:
                color = COLORS['btn_active']
            elif rect.collidepoint(mouse_pos):
                color = COLORS['btn_hover']
            else:
                color = COLORS['btn_normal']
                
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            
            # Vẽ viền cho nút đang chọn
            if lvl == self.selected_level:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, width=3, border_radius=10)
            
            text_surf = self.font_btn.render(f"Level {lvl}", True, COLORS['text'])
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)
            
        # Vẽ nút Play
        self.play_rect = pygame.Rect(self.width // 2 - 100, 480, 200, 70)
        play_color = COLORS['play_hover'] if self.play_rect.collidepoint(mouse_pos) else COLORS['play_btn']
        pygame.draw.rect(self.screen, play_color, self.play_rect, border_radius=15)
        
        play_surf = self.font_title.render("PLAY", True, COLORS['text'])
        play_text_rect = play_surf.get_rect(center=self.play_rect.center)
        self.screen.blit(play_surf, play_text_rect)
        
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while True:
            if self.state == "MENU":
                mouse_pos = pygame.mouse.get_pos()
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1: # Chuột trái
                            # Kiểm tra click nút level
                            for lvl, rect in self.level_rects.items():
                                if rect.collidepoint(event.pos):
                                    self.selected_level = lvl
                            # Kiểm tra click nút Play
                            if self.play_rect.collidepoint(event.pos):
                                self.start_game()
                                
                self.draw_menu(mouse_pos)
                clock.tick(60)
                
            elif self.state == "PLAYING":
                self.run_game_loop(clock)

    def start_game(self):
        map_path = os.path.join(MAPS_DIR, f"level_{self.selected_level}.json")
        if not os.path.exists(map_path):
            print(f"Không tìm thấy file map: {map_path}. Hãy chắc chắn level này đã được tạo.")
            return
            
        # Khởi tạo GameEngine và load màn chơi
        self.engine = GameEngine(map_path)
        
        # Khởi tạo lại cửa sổ Pygame thông qua Renderer cho phù hợp với kích thước lưới
        self.renderer = Renderer(cell_size=40, grid_size=self.engine.state.grid_size)
        self.state = "PLAYING"

    def run_game_loop(self, clock):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    # Tắt game
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    # Bấm ESC để quay lại Menu
                    if event.key == pygame.K_ESCAPE:
                        running = False
                        
                    # Cho phép dùng phím mũi tên để test di chuyển & chuyển màn (logic AI sẽ tự động thay thế sau)
                    pos = self.engine.state.jerry_pos
                    new_pos = pos
                    if event.key == pygame.K_UP:
                        new_pos = (pos[0]-1, pos[1])
                    elif event.key == pygame.K_DOWN:
                        new_pos = (pos[0]+1, pos[1])
                    elif event.key == pygame.K_LEFT:
                        new_pos = (pos[0], pos[1]-1)
                    elif event.key == pygame.K_RIGHT:
                        new_pos = (pos[0], pos[1]+1)
                        
                    # Kiểm tra tính hợp lệ của nước đi
                    if new_pos != pos and 0 <= new_pos[0] < self.engine.state.grid_size and 0 <= new_pos[1] < self.engine.state.grid_size:
                        if new_pos not in self.engine.state.walls:
                            # Di chuyển Jerry
                            self.engine.state = self.engine.state.apply_jerry_move(new_pos)
                            
                            # Kiểm tra nếu Jerry dẫm lên cửa để sang màn tiếp theo
                            if self.engine.check_level_transition():
                                # Reset lại Renderer nếu kích thước bản đồ thay đổi
                                self.renderer = Renderer(cell_size=40, grid_size=self.engine.state.grid_size)

            # Vẽ trạng thái hiện tại của game
            if self.engine:
                # Tham số flip=False để có thể vẽ đè thêm hiệu ứng cửa trước khi cập nhật màn hình
                self.renderer.draw_state(self.engine.state, flip=False)
                
                # Vẽ thêm hiệu ứng cho Cánh Cửa (Cổng)
                if hasattr(self.engine, 'door_pos') and self.engine.door_pos is not None:
                    door_r, door_c = self.engine.door_pos
                    door_rect = pygame.Rect(door_c * self.renderer.cell_size, 
                                            door_r * self.renderer.cell_size, 
                                            self.renderer.cell_size, self.renderer.cell_size)
                    # Viền cánh cửa màu tím
                    pygame.draw.rect(self.renderer.screen, (138, 43, 226), door_rect, 4)
                    
                pygame.display.flip()

            clock.tick(30)
            
        # Khi thoát vòng lặp playing, quay trở lại trạng thái Menu
        self.state = "MENU"
        # Trả lại kích thước cửa sổ của Menu
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Tom & Jerry: AI Escape - Main Menu")

if __name__ == "__main__":
    app = MainApp()
    app.run()
