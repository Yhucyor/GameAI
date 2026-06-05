import os
import wave
import struct
import math
import urllib.request

def create_synth_sfx(file_path, note_freqs, note_duration=0.1, is_square=True):
    """Tạo file WAV chứa âm thanh retro tổng hợp từ danh sách tần số nốt nhạc."""
    sample_rate = 22050
    samples = []
    
    for freq in note_freqs:
        num_samples = int(note_duration * sample_rate)
        for i in range(num_samples):
            t = i / sample_rate
            # Tạo đường bao biên độ (amplitude envelope) giảm dần
            env = 1.0 - (t / note_duration)
            sin_val = math.sin(2 * math.pi * freq * t)
            
            # Nếu là sóng vuông (is_square=True), cho ra âm thanh retro 8-bit đặc trưng
            if is_square:
                val = (0.2 if sin_val > 0 else -0.2) * env
            else:
                val = sin_val * 0.3 * env
                
            samples.append(val)
            
    # Ghi ra file WAV 16-bit Mono
    with wave.open(file_path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        for s in samples:
            val = max(-32768, min(32767, int(s * 32767)))
            w.writeframesraw(struct.pack('<h', val))
            
    print(f"-> Da tao xong: {os.path.basename(file_path)}")

def download_bgm(dest_path):
    """Tải nhạc nền từ Incompetech."""
    url = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Fluffing%20a%20Duck.mp3"
    print(f"Dang tai nhạc nen BGM tu: {url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response:
            with open(dest_path, 'wb') as f:
                f.write(response.read())
        print(f"-> Tai nhac nen BGM thanh cong: {os.path.basename(dest_path)}")
    except Exception as e:
        print(f"[Warning] Khong the tai nhac nen BGM truc tiep: {e}")
        print("Ban co the tai bang tay va dat vao thu muc: assets/sounds/bgm.mp3")

def main():
    # Khởi tạo thư mục assets/sounds
    project_root = os.path.dirname(os.path.abspath(__file__))
    sounds_dir = os.path.join(project_root, "assets", "sounds")
    os.makedirs(sounds_dir, exist_ok=True)
    
    # 1. Tải BGM
    bgm_path = os.path.join(sounds_dir, "bgm.mp3")
    download_bgm(bgm_path)
    
    # 2. Tạo scan.wav (Tiếng click/tick cực ngắn, tần số cao 1200Hz)
    scan_path = os.path.join(sounds_dir, "scan.wav")
    create_synth_sfx(scan_path, [1200], note_duration=0.03, is_square=True)
    
    # 3. Tạo success.wav (Tiếng Level Up: C5 -> E5 -> G5 -> C6)
    success_path = os.path.join(sounds_dir, "success.wav")
    create_synth_sfx(success_path, [523.25, 659.25, 783.99, 1046.50], note_duration=0.08, is_square=True)
    
    # 4. Tạo fail.wav (Tiếng Game Over buồn: G4 -> F4 -> E4 -> Eb4 kéo dài hơn)
    fail_path = os.path.join(sounds_dir, "fail.wav")
    create_synth_sfx(fail_path, [392.00, 349.23, 329.63, 311.13], note_duration=0.15, is_square=True)

    print("\nHoan thanh! Tat ca cac file am thanh da duoc thiet lap tai: assets/sounds/")

if __name__ == "__main__":
    main()
