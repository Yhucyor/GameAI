import os
import pygame
from paths import PROJECT_ROOT
from .item import GameObject

# --- Nhóm 2: Vật cản (Không đi qua được) ---
class Obstacle(GameObject):
    def __init__(self, x, y, width, height, image_surface=None):
        super().__init__(x, y, width, height, image_surface)
        # Có thể thêm các thuộc tính khác như độ cứng, phá hủy được không...

class Sofa(Obstacle):
    def __init__(self):
        # Lấy thư mục gốc (UI) để xác định vị trí thư mục Assets
        base_dir = str(PROJECT_ROOT)
        try:
            image_path = os.path.join(base_dir, "assets", "items", "Sofa.png")
            image_surface = pygame.image.load(image_path).convert_alpha()
        except Exception as e:
            print(f"❌ Lỗi tải Sofa: {e}")
            image_surface = None
            
        super().__init__(425, 200, 150, 80, image_surface)

class Cabinet(Obstacle):
    def __init__(self):
        # Lấy thư mục gốc (UI) để xác định vị trí thư mục Assets
        base_dir = str(PROJECT_ROOT)
        try:
            image_path = os.path.join(base_dir, "assets", "items", "Cabinet.png")
            image_surface = pygame.image.load(image_path).convert_alpha()
        except Exception as e:
            print(f"❌ Lỗi tải Tủ (Cabinet): {e}")
            image_surface = None
            
        super().__init__(220, 130, 60, 140, image_surface)
