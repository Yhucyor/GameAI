import pygame, sys, os
from pygame.locals import * 

# Tránh lỗi mã hóa Unicode trên Windows khi in emojis và tiếng Việt ra console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

pygame.init()

# ===== 1. CẤU HÌNH HẰNG SỐ =====
SIZE = WIDTH, HEIGHT = (1000, 600)
DISPLAY = pygame.display.set_mode(SIZE)

# Thêm icon cho Game (Sử dụng ảnh Jerry làm icon)
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    icon_path = os.path.join(BASE_DIR, 'TomandJerry.png')
    icon_surface = pygame.image.load(icon_path)
    pygame.display.set_icon(icon_surface)
except Exception as e:
    print(f" Không")
pygame.display.set_caption("Tom and Jerry")
clock = pygame.time.Clock() # Đổi tên biến thành clock cho đúng bản chất
FPS = 60

BASE_SPEED = 7

# Tạo nền màu đồng cỏ đơn giản
BG = pygame.Surface(SIZE)
BG.fill((124, 204, 122)) # Màu xanh lá cây

# ===== 2. NẠP NHÂN VẬT TỪ THƯ MỤC CHAR =====
# 1. Lấy đường dẫn của thư mục chứa file hiện tại (thư mục 'tests')
current_dir = os.path.dirname(os.path.abspath(__file__))

# 2. Lấy đường dẫn của thư mục cha (thư mục 'GameAI')
parent_dir = os.path.dirname(current_dir)

# 3. Thêm thư mục cha vào đường dẫn hệ thống của Python
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

# ===== 2. NẠP NHÂN VẬT TỪ THƯ MỤC CHAR =====
from entities.characters import Jerry, Tom, Spike
from entities.items import Sofa, Cabinet, Rug, Hole, Cheese
# ===== 4. KHỞI TẠO VÀ VÒNG LẶP CHÍNH =====
jerry = Jerry()
tom = Tom()
spike = Spike()
cheese = Cheese()
jerry_score = 0
font = pygame.font.SysFont("Arial", 24, bold=True)

# ===== Nạp các Scenery Assets (Thảm, Sofa, Hố chuột & Tủ) =====
sofa = Sofa()
rug = Rug()
hole = Hole()
cabinet = Cabinet()

print("\n🎮 Điều khiển:")
print("🐭 JERRY (Chuột):")
print("   ⬅️ ➡️ ⬆️ ⬇️  - Di chuyển Jerry")
print("   SHIFT + Phím   - Chạy nhanh")
print("   * Mục tiêu: Thu thập Pho mát bay lơ lửng trên bản đồ!")
print("\n🐱 TOM (Mèo):")
print("   A     - Sang trái")
print("   D     - Sang phải")
print("   W     - Đi lên")
print("   S     - Đi xuống")
print("   Q     - Tấn công (Attacking)")
print("\n🐶 SPIKE (Chó - Tự động):")
print("   Spike bắt đầu ở trạng thái ngủ. Thỉnh thoảng sẽ thức dậy đứng yên rồi ngủ lại.")
print("   Nếu Tom hoặc Jerry chạm vào Spike, Spike sẽ lập tức phản kích đấm/sủa!")
print("\n")

while True:
    # 1. Xử lý thoát game
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    # 2. Cập nhật di chuyển và trạng thái
    jerry.move()
    tom.move()
    spike.move(tom, jerry)
    if cheese.active:
        cheese.update()

        # Kiểm tra Jerry ăn pho mát
        if jerry.rect.colliderect(cheese.rect):
            jerry_score += 1
            print(f"🐭 Jerry đã ăn pho mát! Điểm số hiện tại: {jerry_score}")
            cheese.active = False  # Pho mát bị ăn mất luôn và không xuất hiện lại

    # 3. Vẽ đồ họa
    DISPLAY.blit(BG, (0, 0))  # Vẽ nền
    
    # Vẽ thảm và sofa trước để các nhân vật đè lên trên
    rug.draw(DISPLAY)
    sofa.draw(DISPLAY)
        
    # Vẽ hố chuột ở góc dưới bên trái
    hole.draw(DISPLAY)
        
    # Vẽ tủ ở góc bên trái
    cabinet.draw(DISPLAY)
        
    if cheese.active:
        cheese.draw(DISPLAY)   # Vẽ pho mát lơ lửng nếu còn tồn tại
    tom.draw(DISPLAY)          # Vẽ Tom trước
    spike.draw(DISPLAY)        # Vẽ Spike tiếp theo
    jerry.draw(DISPLAY)        # Vẽ Jerry sau (để Jerry ở trên cùng)

    # Vẽ điểm số của Jerry góc trên bên trái (hiệu ứng đổ bóng chữ)
    score_text = f"Jerry Score: {jerry_score}"
    shadow_surface = font.render(score_text, True, (0, 0, 0))
    score_surface = font.render(score_text, True, (255, 255, 0)) # Màu vàng cho bắt mắt
    DISPLAY.blit(shadow_surface, (12, 12))
    DISPLAY.blit(score_surface, (10, 10))

    # 4. Cập nhật màn hình
    pygame.display.update()
    clock.tick(FPS)
