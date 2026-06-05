import os
import pygame

class SoundManager:
    """
    Lớp quản lý âm thanh (Background Music - BGM và Sound Effects - SFX) cho dự án.
    Hỗ trợ chế độ chạy im lặng (silent mode) nếu không tìm thấy file hoặc lỗi phần cứng âm thanh.
    """
    _instance = None

    @classmethod
    def get_instance(cls):
        """Mẫu thiết kế Singleton để dùng chung một SoundManager ở mọi nơi."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        # Đảm bảo hàm khởi tạo chỉ chạy một lần ngay cả khi gọi trực tiếp
        if hasattr(self, "_initialized") and self._initialized:
            return
        
        self.enabled = False
        self.sfx = {}
        self._initialized = True
        
        # Lấy đường dẫn gốc của project để load file âm thanh chính xác bất kể chạy file test từ đâu
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.sounds_dir = os.path.join(self.project_root, "assets", "sounds")

        # Khởi tạo pygame mixer
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.enabled = True
            print("[SoundManager] He thong am thanh da duoc khoi tao thanh cong.")
        except Exception as e:
            print(f"[SoundManager Warning] Khong the khoi tao pygame.mixer: {e}")
            print("[SoundManager] Chuong trinh se tiep tuc chay o che do KHONG AM THANH.")

    def _get_absolute_path(self, relative_path: str) -> str:
        """Chuyển đổi đường dẫn tương đối (hoặc chỉ tên file) thành đường dẫn tuyệt đối trong project."""
        if os.path.isabs(relative_path):
            return relative_path
        
        # Tìm trong assets/sounds trước
        path_in_sounds = os.path.join(self.sounds_dir, relative_path)
        if os.path.exists(path_in_sounds):
            return path_in_sounds
            
        # Nếu không thấy, tìm tương đối so với project root
        return os.path.join(self.project_root, relative_path)

    def play_music(self, file_name: str, loops: int = -1, volume: float = 0.4):
        """Phát nhạc nền (BGM). Hỗ trợ định dạng .mp3, .ogg."""
        if not self.enabled:
            return
            
        abs_path = self._get_absolute_path(file_name)
        if not os.path.exists(abs_path):
            print(f"[SoundManager Hint] Ban co the them file nhac nen tai: '{abs_path}'")
            return
            
        try:
            pygame.mixer.music.load(abs_path)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(loops)
            print(f"[SoundManager] Dang phat nhac nen: {os.path.basename(abs_path)}")
        except Exception as e:
            print(f"[SoundManager Error] Khong the phat nhac nen '{file_name}': {e}")

    def stop_music(self):
        """Dừng nhạc nền."""
        if self.enabled:
            try:
                pygame.mixer.music.stop()
            except Exception as e:
                print(f"[SoundManager Error] Khong the dung nhac nen: {e}")

    def load_sfx(self, key: str, file_name: str):
        """Tải trước (preload) hiệu ứng âm thanh (SFX). Hỗ trợ .wav."""
        if not self.enabled:
            return
            
        abs_path = self._get_absolute_path(file_name)
        if not os.path.exists(abs_path):
            # Không báo lỗi crash, chỉ in gợi ý vị trí đặt file âm thanh
            print(f"[SoundManager Hint] Ban co the them file SFX '{key}' tai: '{abs_path}'")
            return
            
        try:
            self.sfx[key] = pygame.mixer.Sound(abs_path)
            print(f"[SoundManager] Da tai hieu ung '{key}': {os.path.basename(abs_path)}")
        except Exception as e:
            print(f"[SoundManager Error] Khong the tai hieu ung '{key}' tu '{file_name}': {e}")

    def play_sfx(self, key: str, volume: float = 0.5):
        """Phát hiệu ứng âm thanh đã tải trước."""
        if not self.enabled or key not in self.sfx:
            return
            
        try:
            sound = self.sfx[key]
            sound.set_volume(volume)
            sound.play()
        except Exception as e:
            print(f"[SoundManager Error] Khong the phat hieu ung '{key}': {e}")
