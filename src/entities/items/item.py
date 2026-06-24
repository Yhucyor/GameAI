import pygame

# ==========================================
# 1. LỚP GỐC (CHA CỦA MỌI THỨ)
# ==========================================
class GameObject:
    def __init__(self, x, y, width, height, image_surface=None):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, width, height)
        
        # Nếu có ảnh thì dùng, không thì tạo khối màu tạm thời để test
        if image_surface:
            self.image = pygame.transform.scale(image_surface, (width, height))
        else:
            self.image = pygame.Surface((width, height))
            self.image.fill((150, 150, 150)) # Màu xám mặc định

    def draw(self, surface):
        surface.blit(self.image, self.rect)