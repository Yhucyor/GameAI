import os
import pygame
from pygame.locals import *
from .character import Character, WIDTH, HEIGHT, BASE_SPEED

class Spike(Character):
    def __init__(self):
        # Spike lúc đầu ở trạng thái nằm ngủ (defeated) với kích thước nằm ngang (110x70)
        super().__init__(300, 300, 110, 70, state="defeated")
        
        # Hướng mặt: E, N, NE, S, SE
        self.facing = 'E'
        # Bộ đếm cho các action tạm thời
        self.action_timer = 0
        
        # Các bộ đếm thời gian cho AI của Spike
        self.sleep_timer = 180  # Ngủ trong 3 giây
        self.awake_timer = 0    # Thời gian thức
        
        # Tải 9 ảnh Spike đứng
        self.standing_frames = []
        try:
            for i in range(0, 9):
                spike_path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Standing", f"Spike_Standing_{i}.png")
                img = pygame.image.load(spike_path).convert_alpha()
                img = pygame.transform.scale(img, (80, 100))
                self.standing_frames.append(img)
            print(f"✅ Đã load {len(self.standing_frames)} ảnh Spike Standing!")
        except Exception as e:
            print(f"❌ Lỗi khi load ảnh Spike Standing: {e}")
            img = pygame.Surface((80, 100))
            img.fill((139, 69, 19))  # Màu nâu gỗ cho Spike
            self.standing_frames = [img]
        
        # Tải 12 ảnh Spike chạy
        self.running_frames = []
        try:
            for i in range(1, 13):
                spike_path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Running", f"Spike_Running_{i}.png")
                img = pygame.image.load(spike_path).convert_alpha()
                img = pygame.transform.scale(img, (80, 100))
                self.running_frames.append(img)
            print(f"✅ Đã load {len(self.running_frames)} ảnh Spike Running!")
        except Exception as e:
            print(f"❌ Lỗi khi load ảnh Spike Running: {e}")
            self.running_frames = self.standing_frames.copy()

        # Tải ảnh Spike chạy theo hướng (4 frames mỗi hướng)
        self.running_east_frames = []
        self.running_up_frames = []
        self.running_down_frames = []
        
        try:
            for i in range(1, 5):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Running", f"Spike_Running_East_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                self.running_east_frames.append(pygame.transform.scale(img, (80, 100)))
            print("✅ Đã load ảnh Spike chạy hướng Đông!")
        except Exception as e:
            print(f"❌ Lỗi load Spike chạy hướng Đông: {e}")
            self.running_east_frames = self.running_frames.copy()

        try:
            for i in range(1, 5):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Running", f"Spike_Running_Up_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                self.running_up_frames.append(pygame.transform.scale(img, (80, 100)))
            print("✅ Đã load ảnh Spike chạy hướng Bắc!")
        except Exception as e:
            print(f"❌ Lỗi load Spike chạy hướng Bắc: {e}")
            self.running_up_frames = self.running_frames.copy()

        try:
            for i in range(1, 5):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Running", f"Spike_Running_Down_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                self.running_down_frames.append(pygame.transform.scale(img, (80, 100)))
            print("✅ Đã load ảnh Spike chạy hướng Nam!")
        except Exception as e:
            print(f"❌ Lỗi load Spike chạy hướng Nam: {e}")
            self.running_down_frames = self.running_frames.copy()

        # Tải ảnh Spike đứng theo hướng (tĩnh)
        self.standing_east = None
        self.standing_up = None
        self.standing_down = None
        try:
            path_east = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Standing", "Spike_Standing_East.png")
            self.standing_east = pygame.transform.scale(pygame.image.load(path_east).convert_alpha(), (80, 100))
            
            path_up = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Standing", "Spike_Standing_Up.png")
            self.standing_up = pygame.transform.scale(pygame.image.load(path_up).convert_alpha(), (80, 100))
            
            path_down = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Standing", "Spike_Standing_Down.png")
            self.standing_down = pygame.transform.scale(pygame.image.load(path_down).convert_alpha(), (80, 100))
            print("✅ Đã load ảnh Spike đứng theo hướng!")
        except Exception as e:
            print(f"❌ Lỗi load ảnh Spike đứng theo hướng: {e}")
        
        # Tải 4 ảnh Spike tấn công
        self.attacking_frames = []
        try:
            for i in range(1, 5):
                spike_path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Attacking", f"Spike_Attacking_{i}.png")
                img = pygame.image.load(spike_path).convert_alpha()
                # Spike is punching or barking, so he can scale larger when attacking (90x110)
                img = pygame.transform.scale(img, (90, 110))
                self.attacking_frames.append(img)
            print(f"✅ Đã load {len(self.attacking_frames)} ảnh Spike Attacking!")
        except Exception as e:
            print(f"❌ Lỗi khi load Spike Attacking: {e}")
            self.attacking_frames = self.standing_frames.copy()
        
        # Tải 5 ảnh Spike bị thương
        self.hurt_frames = {}
        directions = ['E', 'N', 'NE', 'S', 'SE']
        for direction in directions:
            try:
                spike_path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Hurt", f"Hurt_{direction}.png")
                img = pygame.image.load(spike_path).convert_alpha()
                img = pygame.transform.scale(img, (80, 100))
                self.hurt_frames[direction] = img
            except Exception as e:
                self.hurt_frames[direction] = self.standing_frames[0]
        print(f"✅ Đã load {len(self.hurt_frames)} ảnh Spike Hurt!")
        
        # Tải 4 ảnh Spike bị đánh bại (sleeping)
        self.defeated_frames = []
        try:
            for i in range(1, 5):
                spike_path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Defeated", f"Defeated_{i}.png")
                img = pygame.image.load(spike_path).convert_alpha()
                # Sleeping on the floor, so it is wider (110x70)
                img = pygame.transform.scale(img, (110, 70))
                self.defeated_frames.append(img)
            print(f"✅ Đã load {len(self.defeated_frames)} ảnh Spike Defeated!")
        except Exception as e:
            print(f"❌ Lỗi khi load Spike Defeated: {e}")
            self.defeated_frames = self.standing_frames.copy()

        # Tải 5 ảnh Spike đi ngủ (going_to_sleep)
        self.going_to_sleep_frames = []
        try:
            for i in range(1, 6):
                path = os.path.join(self.BASE_DIR, "assets", "characters", "spike", "Defeated", f"Going_to_sleep_{i}.png")
                img = pygame.image.load(path).convert_alpha()
                if i < 4:
                    img = pygame.transform.scale(img, (80, 100))
                else:
                    img = pygame.transform.scale(img, (110, 70))
                self.going_to_sleep_frames.append(img)
            print(f"✅ Đã load {len(self.going_to_sleep_frames)} ảnh Spike Going to Sleep!")
        except Exception as e:
            print(f"❌ Lỗi khi load Spike Going to Sleep: {e}")
            self.going_to_sleep_frames = self.standing_frames.copy()

    def set_size(self, new_width, new_height):
        """Điều chỉnh kích thước của Spike mà giữ chân (bottom) cố định tại chỗ"""
        old_bottom = self.rect.bottom
        old_centerx = self.rect.centerx
        self.rect.width = new_width
        self.rect.height = new_height
        self.rect.bottom = old_bottom
        self.rect.centerx = old_centerx

    def move(self, tom=None, jerry=None):
        """AI tự động của Spike:
        - Đứng yên một chỗ, lúc đầu ngủ (defeated).
        - Thỉnh thoảng thức dậy (standing) đứng yên, rồi lại ngủ lại (going_to_sleep -> defeated).
        - Nếu có vật thể (Tom hoặc Jerry) chạm vào, Spike lập tức thức dậy và đấm/sủa tấn công (attacking).
        """
        # 1. Kiểm tra va chạm với Tom và Jerry để phản kích
        collision_character = None
        if tom is not None and self.rect.colliderect(tom.rect):
            collision_character = tom
        elif jerry is not None and self.rect.colliderect(jerry.rect):
            collision_character = jerry
            
        if collision_character is not None:
            # Quay mặt về phía nhân vật đã chạm vào mình
            if collision_character.rect.centerx < self.rect.centerx:
                self.direction = -1
            else:
                self.direction = 1
                
            # Đổi trạng thái sang tấn công ngay lập tức
            if self.state != "attacking":
                self.state = "attacking"
                self.action_timer = 45  # Đấm/sủa trong 45 frames
                self.current_frame = 0
                self.frame_count = 0
                self.set_size(90, 110)  # Phóng to một chút khi tấn công
                return

        # 2. Xử lý trạng thái tấn công
        if self.state == "attacking":
            self.action_timer -= 1
            if self.action_timer <= 0:
                # Tấn công xong quay về trạng thái đứng yên
                self.state = "standing"
                self.awake_timer = 120  # Đứng thức trong 2 giây trước khi ngủ tiếp
                self.current_frame = 0
                self.frame_count = 0
                self.set_size(80, 100)
            
            # Cập nhật khung hình tấn công
            frame_speed = 6
            self.frame_count += 1
            if self.frame_count >= frame_speed:
                self.frame_count = 0
                self.current_frame = (self.current_frame + 1) % len(self.attacking_frames)
            return

        # 3. Chu trình AI tự động: Ngủ -> Thức giấc -> Đi ngủ -> Ngủ
        if self.state == "defeated":  # Đang ngủ say
            self.sleep_timer -= 1
            if self.sleep_timer <= 0:
                # Thức dậy đứng yên
                self.state = "standing"
                self.awake_timer = 120  # Thức đứng yên trong 2 giây (120 frames)
                self.current_frame = 0
                self.frame_count = 0
                self.set_size(80, 100)
                
        elif self.state == "standing":  # Đang thức đứng yên
            self.awake_timer -= 1
            if self.awake_timer <= 0:
                # Bắt đầu đi ngủ
                self.state = "going_to_sleep"
                self.current_frame = 0
                self.frame_count = 0
                self.set_size(80, 100)
                
        elif self.state == "going_to_sleep":  # Đang ngáp ngủ nằm xuống
            frame_speed = 8
            self.frame_count += 1
            if self.frame_count >= frame_speed:
                self.frame_count = 0
                self.current_frame += 1
                
                # Bắt đầu từ frame thứ 4 (chỉ số 3), Spike đã bắt đầu nằm rạp xuống
                if self.current_frame == 3:
                    self.set_size(110, 70)
                    
                if self.current_frame >= len(self.going_to_sleep_frames):
                    self.state = "defeated"
                    self.sleep_timer = 180  # Ngủ trong 3 giây (180 frames)
                    self.current_frame = 0
                    self.frame_count = 0
                    self.set_size(110, 70)
            return

        # 4. Cập nhật hoạt ảnh cho Standing và Defeated (Sleeping)
        frame_speed = 15
        self.frame_count += 1
        if self.frame_count >= frame_speed:
            self.frame_count = 0
            if self.state == "standing":
                self.current_frame = (self.current_frame + 1) % len(self.standing_frames)
            elif self.state == "defeated":
                self.current_frame = (self.current_frame + 1) % len(self.defeated_frames)

    def draw(self, surface):
        """Vẽ Spike lên màn hình với animation"""
        current_image = None
        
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
        elif self.state == "going_to_sleep":
            current_image = self.going_to_sleep_frames[self.current_frame % len(self.going_to_sleep_frames)]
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
