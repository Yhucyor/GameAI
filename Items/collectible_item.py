import os
import random
import math
import pygame

from .Items import GameObject

# --- Nhóm 1: Đồ để nhặt ---
class Collectible(GameObject):
    def __init__(self, x, y, width, height, name, image_surface=None):
        super().__init__(x, y, width, height, image_surface)
        self.name = name
        self.is_collected = False

    def draw(self, surface):
        if not self.is_collected:
            super().draw(surface) # Gọi hàm vẽ của lớp cha

class Cheese(Collectible):
    def __init__(self):
        # Lấy thư mục gốc (UI) để xác định vị trí thư mục Assets
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.width = 35
        self.height = 33
        
        # Tải ảnh miếng pho mát
        try:
            path = os.path.join(self.BASE_DIR, "Assets", "Cheese.png")
            image_surface = pygame.image.load(path).convert_alpha()
        except Exception as e:
            print(f"❌ Lỗi khi tải ảnh Cheese: {e}")
            image_surface = None
            
        # Gọi __init__ của Collectible
        super().__init__(0, 0, self.width, self.height, "Cheese", image_surface)
        
        # Biến cho hoạt ảnh bay lơ lửng (bobbing effect)
        self.bob_timer = 0.0
        
        # Khởi tạo vị trí ngẫu nhiên
        self.respawn()

    @property
    def active(self):
        return not self.is_collected

    @active.setter
    def active(self, value):
        self.is_collected = not value

    def respawn(self):
        """Đặt lại miếng pho mát ở một vị trí ngẫu nhiên trên màn hình"""
        # Tránh sát mép màn hình (WIDTH = 1000, HEIGHT = 600)
        self.x = random.randint(50, 950 - self.width)
        self.y = random.randint(50, 550 - self.height)
        self.rect.x = self.x
        self.rect.y = self.y
        self.is_collected = False

    def update(self):
        """Cập nhật hoạt ảnh lơ lửng của pho mát"""
        self.bob_timer += 0.05
        # Tạo chuyển động hình sin dao động nhẹ 4 pixels lên xuống
        self.current_y_offset = math.sin(self.bob_timer) * 4
        # Cập nhật vị trí của hộp va chạm (không đổi vị trí gốc self.y)
        self.rect.y = self.y + int(self.current_y_offset)

    def draw(self, surface):
        """Vẽ miếng pho mát lên màn hình với hoạt ảnh lơ lửng"""
        # Sử dụng hàm vẽ của Collectible (chỉ vẽ khi is_collected = False)
        super().draw(surface)

