import os
import pygame
from .Items import GameObject

# --- Nhóm 3: Sàn nhà (Thay đổi tốc độ/chi phí) ---
class FloorModifier(GameObject):
    def __init__(self, x, y, width, height, cost, image_surface=None):
        super().__init__(x, y, width, height, image_surface)
        self.cost = cost # Ví dụ: Thảm cost = 2, Sàn trơn cost = 0.5

class Rug(FloorModifier):
    def __init__(self):
        # Lấy thư mục gốc (UI) để xác định vị trí thư mục Assets
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        try:
            image_path = os.path.join(base_dir, "Assets", "Rug.png")
            image_surface = pygame.image.load(image_path).convert_alpha()
            # Xoay thảm 90 độ để nằm ngang cho đẹp hợp góc nhìn
            image_surface = pygame.transform.rotate(image_surface, 90)
        except Exception as e:
            print(f"❌ Lỗi tải Thảm: {e}")
            image_surface = None
            
        super().__init__(380, 230, 240, 160, 2.0, image_surface)

class Hole(FloorModifier):
    def __init__(self):
        # Lấy thư mục gốc (UI) để xác định vị trí thư mục Assets
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        try:
            image_path = os.path.join(base_dir, "Assets", "Hole.png")
            image_surface = pygame.image.load(image_path).convert_alpha()
        except Exception as e:
            print(f"❌ Lỗi tải Hố chuột: {e}")
            image_surface = None
            
        super().__init__(20, 515, 65, 65, 0.5, image_surface)