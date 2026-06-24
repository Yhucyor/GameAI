import os
import pygame
from pygame.locals import *
from .character import Character, WIDTH, HEIGHT, BASE_SPEED

class Jerry(Character):
    def __init__(self):
        # Chiều rộng 40, chiều cao 50
        super().__init__(WIDTH // 2 - 50, HEIGHT // 2 - 50, 40, 50)
        
        # Tải 3 ảnh Jerry đứng để tạo animation
        self.standing_frames = []
        try:
            for i in range(1, 4):  # Load 3 ảnh: 1, 2, 3
                jerry_path = os.path.join(self.BASE_DIR, "assets", "characters", "jerry", "Standing", f"Jeery_Standing_{i}.png")
                print(f"🔍 Đang tải ảnh Jerry Standing {i}: {jerry_path}")
                
                img = pygame.image.load(jerry_path).convert_alpha()
                # Resize Jerry về kích thước vừa phải
                img = pygame.transform.scale(img, (40, 50))
                self.standing_frames.append(img)
                
            print(f"✅ Đã load {len(self.standing_frames)} ảnh Jerry Standing!")
            
        except Exception as e:
            print(f"❌ Lỗi khi load ảnh Jerry Standing: {e}")
            img = pygame.Surface((40, 50))
            img.fill((255, 255, 0))
            self.standing_frames = [img]
        
        # Tải 5 ảnh Jerry chạy để tạo animation
        self.running_frames = []
        try:
            for i in range(1, 6):  # Load 5 ảnh: 1, 2, 3, 4, 5
                jerry_path = os.path.join(self.BASE_DIR, "assets", "characters", "jerry", "Running", f"Jeery_Running_{i}.png")
                print(f"🔍 Đang tải ảnh Jerry Running {i}: {jerry_path}")
                
                img = pygame.image.load(jerry_path).convert_alpha()
                # Resize Jerry về kích thước vừa phải
                img = pygame.transform.scale(img, (40, 50))
                self.running_frames.append(img)
                
            print(f"✅ Đã load {len(self.running_frames)} ảnh Jerry Running!")
            
        except Exception as e:
            print(f"❌ Lỗi khi load ảnh Jerry Running: {e}")
            self.running_frames = self.standing_frames.copy()

    def move(self):
        """Di chuyển Jerry bằng phím mũi tên"""
        pressed_keys = pygame.key.get_pressed()
        
        speed = BASE_SPEED * 1.5 if pressed_keys[K_LSHIFT] else BASE_SPEED
        
        # Kiểm tra xem có phím nào được nhấn không
        is_moving = False

        # Di chuyển trái/phải
        if self.rect.left > 0 and pressed_keys[K_LEFT]:
            self.direction = -1  # Quay trái
            self.rect.move_ip(-speed, 0)
            is_moving = True

        if self.rect.right < WIDTH and pressed_keys[K_RIGHT]:
            self.direction = 1  # Quay phải
            self.rect.move_ip(speed, 0)
            is_moving = True

        # Di chuyển lên/xuống
        if self.rect.top > 0 and pressed_keys[K_UP]:
            self.rect.move_ip(0, -speed)
            is_moving = True

        if self.rect.bottom < HEIGHT and pressed_keys[K_DOWN]:
            self.rect.move_ip(0, speed)
            is_moving = True
        
        # Cập nhật trạng thái và reset frame nếu trạng thái thay đổi
        new_state = "running" if is_moving else "standing"
        if new_state != self.state:
            self.state = new_state
            self.current_frame = 0  # Reset về frame đầu tiên khi đổi trạng thái
            self.frame_count = 0
        
        # Cập nhật animation frame
        # Chạy nhanh hơn khi running (mỗi 8 frames), chậm hơn khi standing (mỗi 15 frames)
        frame_speed = 8 if self.state == "running" else 15
        
        self.frame_count += 1
        if self.frame_count >= frame_speed:
            self.frame_count = 0
            
            # Chọn animation phù hợp
            frames = self.running_frames if self.state == "running" else self.standing_frames
            self.current_frame = (self.current_frame + 1) % len(frames)

    def draw(self, surface):
        """Vẽ Jerry lên màn hình với animation"""
        # Chọn frame list phù hợp với trạng thái
        if self.state == "running":
            frames = self.running_frames
        else:
            frames = self.standing_frames
        
        # Lấy frame hiện tại
        current_image = frames[self.current_frame]
        
        # Lật ảnh nếu đi sang trái
        if self.direction == -1:
            flipped_image = pygame.transform.flip(current_image, True, False)
            surface.blit(flipped_image, self.rect)
        else:
            surface.blit(current_image, self.rect)
