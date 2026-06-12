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