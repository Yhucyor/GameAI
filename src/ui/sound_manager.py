import os
import pygame
from paths import ASSETS_DIR, PROJECT_ROOT

class SoundManager:
    """
    Lớp quản lý âm thanh (Background Music - BGM và Sound Effects - SFX) cho dự án.
    Hỗ trợ chế độ chạy im lặng (silent mode) nếu không tìm thấy file hoặc lỗi phần cứng âm thanh.
    """
    # Biến tĩnh (class variable) dùng để lưu trữ bản sao (instance) duy nhất của class này.
    _instance = None

    @classmethod
    def get_instance(cls):
        """
        Mẫu thiết kế Singleton: Đảm bảo rằng trong toàn bộ chương trình chỉ có DUY NHẤT một 
        bản sao (instance) của SoundManager được tạo ra. Dù bạn có gọi get_instance() bao nhiêu lần
        hay ở bao nhiêu file khác nhau, nó đều trả về cùng một bộ quản lý âm thanh.
        Điều này giúp nhạc nền không bị phát chồng chéo lên nhau.
        """
        # Nếu chưa có ai tạo SoundManager nào, thì ta tạo mới
        if cls._instance is None:
            cls._instance = cls()
        # Nếu có rồi thì cứ lấy cái cũ ra dùng luôn
        return cls._instance

    def __init__(self):
        # Đảm bảo hàm khởi tạo (setup) chỉ chạy đúng một lần duy nhất.
        if hasattr(self, "_initialized") and self._initialized:
            return
        
        # Biến cờ (flag) để biết hệ thống âm thanh (loa/tai nghe) có hoạt động hay không
        self.enabled = False
        # Một cuốn từ điển (dictionary) để lưu trữ các hiệu ứng âm thanh tải sẵn vào RAM (tiếng bước chân, tiếng bíp...)
        self.sfx = {}
        # Đánh dấu là class đã được khởi tạo xong
        self._initialized = True
        
        # Lấy đường dẫn gốc của project để load file âm thanh chính xác bất kể bạn chạy file code từ thư mục nào
        self.project_root = str(PROJECT_ROOT)
        self.sounds_dir = str(ASSETS_DIR / "sounds")

        # Khởi tạo bộ trộn âm thanh (mixer) của Pygame
        try:
            # Nếu mixer chưa được bật, thì bật nó lên
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            # Bật cờ cho phép phát nhạc
            self.enabled = True
            print("[SoundManager] He thong am thanh da duoc khoi tao thanh cong.")
        except Exception as e:
            # Nếu máy tính không có card âm thanh, hoặc bị lỗi driver, game sẽ nhảy vào đây
            # Game sẽ không bị sập (crash), mà chỉ chuyển sang chế độ chơi không có tiếng (im lặng).
            print(f"[SoundManager Warning] Khong the khoi tao pygame.mixer: {e}")
            print("[SoundManager] Chuong trinh se tiep tuc chay o che do KHONG AM THANH.")

    def _get_absolute_path(self, relative_path: str) -> str:
        """
        Hàm ẩn (dùng nội bộ): Chuyển đổi đường dẫn ngắn (ví dụ: 'music.mp3') 
        thành đường dẫn đầy đủ tuyệt đối trong ổ cứng (ví dụ: 'D:/Tom_and_Jerry/.../sounds/music.mp3').
        """
        # Nếu người dùng đã truyền vào đường dẫn đầy đủ rồi thì trả về luôn
        if os.path.isabs(relative_path):
            return relative_path
        
        # Ưu tiên tìm file âm thanh trong thư mục mặc định 'assets/sounds' trước
        path_in_sounds = os.path.join(self.sounds_dir, relative_path)
        if os.path.exists(path_in_sounds):
            return path_in_sounds
            
        # Nếu không thấy trong thư mục sounds, thì tìm tính từ thư mục gốc của project
        return os.path.join(self.project_root, relative_path)

    def play_music(self, file_name: str, loops: int = -1, volume: float = 0.4):
        """
        Phát nhạc nền (Background Music - BGM). 
        - loops = -1: Nhạc sẽ lặp lại vô tận (hết bài tự phát lại).
        - volume = 0.4: Âm lượng mặc định là 40% (để không lấn át tiếng hiệu ứng).
        """
        # Nếu hệ thống âm thanh bị lỗi từ trước, thì bỏ qua không phát gì cả
        if not self.enabled:
            return
            
        abs_path = self._get_absolute_path(file_name)
        # Nếu không tìm thấy file nhạc trong máy, in ra gợi ý thay vì làm sập game
        if not os.path.exists(abs_path):
            print(f"[SoundManager Hint] Ban co the them file nhac nen tai: '{abs_path}'")
            return
            
        try:
            # Nạp bài hát vào bộ nhớ
            pygame.mixer.music.load(abs_path)
            # Chỉnh âm lượng
            pygame.mixer.music.set_volume(volume)
            # Bắt đầu phát
            pygame.mixer.music.play(loops)
            print(f"[SoundManager] Dang phat nhac nen: {os.path.basename(abs_path)}")
        except Exception as e:
            # Nếu file nhạc bị lỗi định dạng (không phải mp3/ogg), in ra lỗi
            print(f"[SoundManager Error] Khong the phat nhac nen '{file_name}': {e}")

    def stop_music(self):
        """Dừng phát bản nhạc nền hiện tại."""
        if self.enabled:
            try:
                pygame.mixer.music.stop()
            except Exception as e:
                print(f"[SoundManager Error] Khong the dung nhac nen: {e}")

    def load_sfx(self, key: str, file_name: str):
        """
        Tải trước một hiệu ứng âm thanh (như tiếng nhảy, tiếng ăn đồ) vào RAM (bộ nhớ trong).
        Khác với nhạc nền (vừa tải vừa phát), hiệu ứng SFX cần phát rất nhanh nên phải nạp sẵn vào RAM.
        - key: Tên khóa gợi nhớ (vd: 'jump', 'eat') để sau này gọi ra dùng cho nhanh.
        - file_name: Tên file âm thanh (thường là định dạng .wav vì nó phản hồi nhanh)
        """
        if not self.enabled:
            return
            
        abs_path = self._get_absolute_path(file_name)
        if not os.path.exists(abs_path):
            # Không tìm thấy file cũng không báo lỗi crash, chỉ in ra gợi ý vị trí để người dùng tự bỏ file vào
            print(f"[SoundManager Hint] Ban co the them file SFX '{key}' tai: '{abs_path}'")
            return
            
        try:
            # Đọc file âm thanh và lưu vào từ điển (dictionary) 'sfx' với chìa khóa là 'key'
            self.sfx[key] = pygame.mixer.Sound(abs_path)
            print(f"[SoundManager] Da tai hieu ung '{key}': {os.path.basename(abs_path)}")
        except Exception as e:
            print(f"[SoundManager Error] Khong the tai hieu ung '{key}' tu '{file_name}': {e}")

    def play_sfx(self, key: str, volume: float = 0.5):
        """
        Phát hiệu ứng âm thanh đã được tải trước đó (thông qua hàm load_sfx).
        - key: Tên gợi nhớ của hiệu ứng (vd: 'jump').
        - volume = 0.5: Âm lượng 50%.
        """
        # Nếu hệ thống lỗi, hoặc hiệu ứng chưa được tải (không có trong từ điển sfx), thì bỏ qua
        if not self.enabled or key not in self.sfx:
            return
            
        try:
            # Lấy âm thanh ra từ bộ nhớ
            sound = self.sfx[key]
            # Cài đặt âm lượng
            sound.set_volume(volume)
            # Phát âm thanh ngay lập tức
            sound.play()
        except Exception as e:
            print(f"[SoundManager Error] Khong the phat hieu ung '{key}': {e}")
