import time
from ui.renderer import Renderer
from core.game_state import GameState
from ui.sound_manager import SoundManager

class Visualizer:
    """Lớp điều phối Animation, kết hợp giữa dữ liệu của AI và khả năng vẽ của Renderer và âm thanh."""
    
    def __init__(self, renderer: Renderer):
        # Lưu trữ đối tượng Renderer để có thể sử dụng các hàm vẽ
        self.renderer = renderer
        # Lấy instance SoundManager và tải các hiệu ứng mặc định
        self.sound_manager = SoundManager.get_instance()
        self.sound_manager.load_sfx("scan", "scan.wav")
        self.sound_manager.load_sfx("success", "success.wav")
        self.sound_manager.load_sfx("fail", "fail.wav")
        
    def animate_search(self, state: GameState, visited_log: list, path: list = None, speed: float = 0.03):
        """
        Diễn hoạt (animate) quá trình AI tìm kiếm theo cơ chế frame-by-frame kết hợp âm thanh.
        
        :param state: Trạng thái hiện tại của game (Tường, Vị trí ban đầu).
        :param visited_log: Danh sách tọa độ các ô mà AI đã duyệt qua (lấy từ get_visited_log() của thuật toán).
        :param path: Con đường ngắn nhất nối đến đích (sẽ vẽ cuối cùng).
        :param speed: Tốc độ chạy (thời gian sleep tính bằng giây). Càng nhỏ càng nhanh.
        """
        # Bắt đầu phát nhạc nền (nếu có file bgm.mp3)
        self.sound_manager.play_music("bgm.mp3", loops=-1, volume=0.25)

        # Mảng tạm để lưu những ô đã hiển thị trên màn hình cho đến thời điểm hiện tại
        drawn_visited = []
        
        # Tính toán tần suất phát âm thanh scan dựa trên speed để không bị rè/gối âm thanh
        # Nếu tốc độ quá nhanh (speed nhỏ), ta chỉ phát sfx scan mỗi n ô một lần
        sound_throttle = max(1, int(0.08 / speed))

        # Duyệt qua từng ô trong mảng log lịch sử để diễn hoạt từ từ
        for idx, pos in enumerate(visited_log):
            # 1. Liên tục hỏi Renderer lắng nghe sự kiện. 
            # Dù đang chạy thuật toán, nếu người dùng bấm X thì phải dừng ngay, không bị treo.
            if not self.renderer.handle_events():
                self.sound_manager.stop_music()
                return False 
                
            # Đưa ô đang xét vào mảng vẽ
            drawn_visited.append(pos)
            
            # Phát âm thanh quét ô định kỳ
            if idx % sound_throttle == 0:
                self.sound_manager.play_sfx("scan", volume=0.1)

            # 2. Xóa màn hình và vẽ lại bản đồ gốc tĩnh (Tường, Nhân vật). 
            # Dùng flip=False để KHÔNG ép hình ảnh ra màn hình vội.
            self.renderer.draw_state(state, flip=False)
            
            # 3. Vẽ đè các lớp màu của các ô đã quét lên trên lưới trống. 
            # Vẫn dùng flip=False để vẽ nháp.
            self.renderer.draw_visited_cells(drawn_visited, flip=False)
            
            # 4. Lúc này mọi thứ đã vẽ nháp xong ở RAM, lật 1 phát ra màn hình để tránh hiện tượng nhấp nháy.
            __import__('pygame').display.flip()
            
            # 5. Dừng luồng xử lý lại một chút (ví dụ 0.03 giây) để mắt người nhìn thấy hiệu ứng chuyển động
            time.sleep(speed)
            
        # Vòng lặp kết thúc => loang màu xong. 
        # Nếu AI tìm được đích (có đường đi path), thì vẽ đường kẻ nổi bật đó lên.
        if path:
            # Phát âm thanh thành công
            self.sound_manager.play_sfx("success", volume=0.4)
            # Vẽ nháp bản đồ nền
            self.renderer.draw_state(state, flip=False)
            # Vẽ nháp toàn bộ màu loang
            self.renderer.draw_visited_cells(visited_log, flip=False)
            # Vẽ đường đi màu đỏ lên trên cùng VÀ ra lệnh lật khung hình (flip=True)
            self.renderer.draw_path(path, flip=True)
            
            # Giữ khung hình sáng đèn đường đi trong 1.5 giây để khán giả ngắm nghía
            time.sleep(1.5)
        else:
            # Phát âm thanh thất bại nếu không tìm thấy đường đi
            self.sound_manager.play_sfx("fail", volume=0.4)
            time.sleep(1.5)
            
        return True

