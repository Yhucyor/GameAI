import os
import pygame
from pygame.locals import *
from .character import Character, WIDTH, HEIGHT, BASE_SPEED

class Tom(Character):
    def __init__(self):
        # x = 100, y = 100, width = 60, height = 80
        super().__init__(100, 100, 60, 80)
        
        # Hướng mặt: E, N, NE, S, SE
        self.facing = 'E'
        # Bộ đếm cho các action tạm thời
        self.action_timer = 0
        
        # Tải 9 ảnh Tom đứng - từ Tom_Standing_0 đến Tom_Standing_8
        self.standing_frames = []
        try:
            for i in range(0, 9):  # Load 9 ảnh: 0, 1, 2, 3, 4, 5, 6, 7, 8
                tom_path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Standing", f"Tom_Standing_{i}.png")
                print(f"🔍 Đang tải ảnh Tom Standing {i}")
                
                img = pygame.image.load(tom_path).convert_alpha()
                # Resize Tom lớn hơn Jerry một chút (60x80)
                img = pygame.transform.scale(img, (60, 80))
                self.standing_frames.append(img)
                
            print(f"✅ Đã load {len(self.standing_frames)} ảnh Tom Standing!")
            
        except Exception as e:
            print(f"❌ Lỗi khi load ảnh Tom Standing: {e}")
            img = pygame.Surface((60, 80))
            img.fill((255, 100, 0))  # Màu cam cho Tom
            self.standing_frames = [img]
        
        # Tải 12 ảnh Tom chạy - Tom_Running_1 đến Tom_Running_12
        self.running_frames = []
        try:
            for i in range(1, 13):  # Load 12 ảnh: 1 đến 12
                tom_path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Running", f"Tom_Running_{i}.png")
                print(f"🔍 Đang tải ảnh Tom Running {i}")
                
                img = pygame.image.load(tom_path).convert_alpha()
                img = pygame.transform.scale(img, (60, 80))
                self.running_frames.append(img)
                
            print(f"✅ Đã load {len(self.running_frames)} ảnh Tom Running!")
            
        except Exception as e:
            print(f"❌ Lỗi khi load ảnh Tom Running: {e}")
            self.running_frames = self.standing_frames.copy()

        # Tải ảnh Tom chạy theo hướng (4 frames mỗi hướng)
        self.running_east_frames = []
        self.running_up_frames = []
        self.running_down_frames = []
        
        try:
            for i in range(1, 5):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Running", f"Tom_Running_East_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                self.running_east_frames.append(pygame.transform.scale(img, (60, 80)))
            print("✅ Đã load ảnh Tom chạy hướng Đông!")
        except Exception as e:
            print(f"❌ Lỗi load Tom chạy hướng Đông: {e}")
            self.running_east_frames = self.running_frames.copy()

        try:
            for i in range(1, 5):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Running", f"Tom_Running_Up_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                self.running_up_frames.append(pygame.transform.scale(img, (60, 80)))
            print("✅ Đã load ảnh Tom chạy hướng Bắc!")
        except Exception as e:
            print(f"❌ Lỗi load Tom chạy hướng Bắc: {e}")
            self.running_up_frames = self.running_frames.copy()

        try:
            for i in range(1, 5):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Running", f"Tom_Running_Down_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                self.running_down_frames.append(pygame.transform.scale(img, (60, 80)))
            print("✅ Đã load ảnh Tom chạy hướng Nam!")
        except Exception as e:
            print(f"❌ Lỗi load Tom chạy hướng Nam: {e}")
            self.running_down_frames = self.running_frames.copy()

        # Tải ảnh Tom đứng theo hướng (tĩnh)
        self.standing_east = None
        self.standing_up = None
        self.standing_down = None
        try:
            path_east = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Standing", "Tom_Standing_East.png")
            self.standing_east = pygame.transform.scale(pygame.image.load(path_east).convert_alpha(), (60, 80))
            
            path_up = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Standing", "Tom_Standing_Up.png")
            self.standing_up = pygame.transform.scale(pygame.image.load(path_up).convert_alpha(), (60, 80))
            
            path_down = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Standing", "Tom_Standing_Down.png")
            self.standing_down = pygame.transform.scale(pygame.image.load(path_down).convert_alpha(), (60, 80))
            print("✅ Đã load ảnh Tom đứng theo hướng!")
        except Exception as e:
            print(f"❌ Lỗi load ảnh Tom đứng theo hướng: {e}")
        
        # Tải 4 ảnh Tom tấn công - Tom_Attacking_1 đến Tom_Attacking_4
        self.attacking_frames = []
        try:
            for i in range(1, 5):  # Load 4 ảnh: 1, 2, 3, 4
                tom_path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Attacking", f"Tom_Attacking_{i}.png")
                print(f"🔍 Đang tải ảnh Tom Attacking {i}")
                
                img = pygame.image.load(tom_path).convert_alpha()
                img = pygame.transform.scale(img, (70, 90))  # Lớn hơn khi tấn công
                self.attacking_frames.append(img)
                
            print(f"✅ Đã load {len(self.attacking_frames)} ảnh Tom Attacking!")
            
        except Exception as e:
            print(f"❌ Lỗi khi load Attacking: {e}")
            self.attacking_frames = self.standing_frames.copy()
        
        # Tải 5 ảnh Tom bị thương theo hướng
        self.hurt_frames = {}
        directions = ['E', 'N', 'NE', 'S', 'SE']
        for direction in directions:
            try:
                tom_path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Hurt", f"Hurt_{direction}.png")
                print(f"🔍 Đang tải ảnh Tom Hurt_{direction}")
                
                img = pygame.image.load(tom_path).convert_alpha()
                img = pygame.transform.scale(img, (60, 80))
                self.hurt_frames[direction] = img
                
            except Exception as e:
                print(f"❌ Lỗi khi load Hurt_{direction}: {e}")
                self.hurt_frames[direction] = self.standing_frames[0]
        
        print(f"✅ Đã load {len(self.hurt_frames)} ảnh Tom Hurt!")
        
        # Tải 2 ảnh Tom bị đánh bại
        self.defeated_frames = []
        try:
            for i in range(1, 3):  # Load 2 ảnh: 1, 2
                tom_path = os.path.join(self.BASE_DIR, "assets", "characters", "tom", "Defeated", f"Defeated_{i}.png")
                print(f"🔍 Đang tải ảnh Tom Defeated {i}")
                
                img = pygame.image.load(tom_path).convert_alpha()
                img = pygame.transform.scale(img, (80, 60))  # Nằm ngang
                self.defeated_frames.append(img)
                
            print(f"✅ Đã load {len(self.defeated_frames)} ảnh Tom Defeated!")
            
        except Exception as e:
            print(f"❌ Lỗi khi load Defeated: {e}")
            self.defeated_frames = self.standing_frames.copy()

    def move(self):
        """Di chuyển Tom bằng phím WASD và các phím action"""
        pressed_keys = pygame.key.get_pressed()
        
        speed = BASE_SPEED
        
        # Giảm action timer
        if self.action_timer > 0:
            self.action_timer -= 1
            if self.action_timer == 0:
                self.state = "standing"  # Quay về trạng thái đứng
        
        # Phím action (chỉ thực hiện khi không có action đang diễn ra)
        if self.action_timer == 0:
            if pressed_keys[K_q]:  # Phím Q - Tấn công
                self.state = "attacking"
                self.action_timer = 30  # Giữ trạng thái trong 30 frames
                self.current_frame = 0
                self.frame_count = 0
                return
        
        # Di chuyển (chỉ khi không có action đang diễn ra)
        if self.action_timer == 0:
            is_moving = False
  
            # Di chuyển trái/phải
            if self.rect.left > 0 and pressed_keys[K_a]:
                self.direction = -1  # Quay trái
                self.facing = 'E'  # Hướng Đông (sẽ flip)
                self.rect.move_ip(-speed, 0)
                is_moving = True

            if self.rect.right < WIDTH and pressed_keys[K_d]:
                self.direction = 1  # Quay phải
                self.facing = 'E'  # Hướng Đông
                self.rect.move_ip(speed, 0)
                is_moving = True

            # Di chuyển lên/xuống
            if self.rect.top > 0 and pressed_keys[K_w]:
                self.facing = 'N'  # Hướng Bắc
                self.rect.move_ip(0, -speed)
                is_moving = True

            if self.rect.bottom < HEIGHT and pressed_keys[K_s]:
                self.facing = 'S'  # Hướng Nam
                self.rect.move_ip(0, speed)
                is_moving = True
            
            # Cập nhật trạng thái
            new_state = "running" if is_moving else "standing"
            if new_state != self.state:
                self.state = new_state
                self.current_frame = 0
                self.frame_count = 0
        
        # Cập nhật animation frame
        if self.state == "running":
            frame_speed = 8
        elif self.state == "attacking":
            frame_speed = 6  # Chạy animation nhanh hơn một chút khi tấn công
        else:
            frame_speed = 15
        
        self.frame_count += 1
        if self.frame_count >= frame_speed:
            self.frame_count = 0
            
            if self.state in ["standing", "running"]:
                if self.state == "running":
                    if self.facing == 'N':
                        frames = self.running_up_frames
                    elif self.facing == 'S':
                        frames = self.running_down_frames
                    else:
                        frames = self.running_east_frames
                else:
                    frames = self.standing_frames
                self.current_frame = (self.current_frame + 1) % len(frames)
            elif self.state == "attacking":
                self.current_frame = (self.current_frame + 1) % len(self.attacking_frames)
            elif self.state == "defeated":
                self.current_frame = (self.current_frame + 1) % len(self.defeated_frames)

    def draw(self, surface):
        """Vẽ Tom lên màn hình với animation"""
        current_image = None
        
        # Chọn ảnh theo trạng thái
        if self.state == "standing":
            current_image = self.standing_frames[self.current_frame % len(self.standing_frames)]
        elif self.state == "running":
            if self.facing == 'N':
                frames = self.running_up_frames
            elif self.facing == 'S':
                frames = self.running_down_frames
            else:
                frames = self.running_east_frames
            current_image = frames[self.current_frame % len(frames)]
        elif self.state == "attacking":
            current_image = self.attacking_frames[self.current_frame % len(self.attacking_frames)]
        elif self.state == "hurt":
            current_image = self.hurt_frames.get(self.facing, self.standing_frames[0])
        elif self.state == "defeated":
            current_image = self.defeated_frames[self.current_frame % len(self.defeated_frames)]
        else:
            current_image = self.standing_frames[0]
      
        # Lật ảnh nếu đi sang trái (chỉ cho hướng E)
        if self.direction == -1 and self.facing == 'E':
            flipped_image = pygame.transform.flip(current_image, True, False)
            surface.blit(flipped_image, self.rect)
        else:
            surface.blit(current_image, self.rect)
