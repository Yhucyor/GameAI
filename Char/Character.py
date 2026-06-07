import os
import pygame

# Cấu hình hằng số chia sẻ
WIDTH = 1000
HEIGHT = 600
BASE_SPEED = 7

class Character:
    def __init__(self, x, y, width, height, state="standing"):
        # Lấy thư mục gốc (UI) để xác định vị trí thư mục Assets
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.x = x
        self.y = y
        self.rect = pygame.Rect(self.x, self.y, width, height)
        self.direction = 1  # 1 = phải, -1 = trái
        self.state = state
        self.frame_count = 0
        self.current_frame = 0

    def move(self):
        """Phương thức di chuyển - sẽ được ghi đè ở các lớp con"""
        pass

    def draw(self, surface):
        """Phương thức vẽ - sẽ được ghi đè ở các lớp con"""
        pass
