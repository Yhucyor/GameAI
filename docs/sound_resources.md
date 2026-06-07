# Tài nguyên Âm thanh & Nguồn tải (Sound Resources & Sources)

Tài liệu này cung cấp danh sách các nguồn tải âm thanh miễn phí phù hợp với chủ đề **Tom & Jerry: AI Escape**, giúp bạn dễ dàng tải về, đổi tên và đưa vào dự án để nghe được âm thanh trực tiếp.

---

## 1. Hướng dẫn thiết lập thư mục
Để `SoundManager` tự động nhận dạng được âm thanh, bạn hãy tạo thư mục và lưu các file tải về theo đúng cấu trúc sau ở thư mục gốc của dự án:
```text
GameAI/
├── assets/
│   └── sounds/
│       ├── bgm.mp3      <-- Nhạc nền chính (MP3 hoặc OGG)
│       ├── scan.wav     <-- Hiệu ứng quét ô (WAV)
│       ├── success.wav  <-- Hiệu ứng tìm thấy đường đi (WAV)
│       └── fail.wav     <-- Hiệu ứng không tìm thấy đường đi (WAV)
```

---

## 2. Danh sách tài nguyên đề xuất & Nguồn tải

### 🅰️ Nhạc nền (BGM) - Lưu tên file thành `bgm.mp3`
Nhạc nền mang tiết tấu vui nhộn, hài hước, dồn dập đúng chất rượt đuổi Tom & Jerry hoặc nhạc game retro 8-bit.

*   **Đề xuất 1: Classic Comical Chase (Kevin MacLeod)**
    *   **Tên bản nhạc:** *Fluffing a Duck* hoặc *Run Amok* hoặc *Spinbelly Cargo*
    *   **Đặc điểm:** Nhạc cụ thổi vui nhộn, nhịp điệu nhanh cực kỳ hợp với Tom & Jerry.
    *   **Nguồn tải & Giấy phép:** [Incompetech Royalty-Free Music](https://incompetech.com/music/royalty-free/music.html?query=cartoon) (Bản quyền miễn phí dưới giấy phép CC-BY 4.0 - ghi công tác giả).
    *   **Link tải trực tiếp:**
        *   [Tải Fluffing a Duck - Incompetech](https://incompetech.com/music/royalty-free/mp3-royaltyfree/Fluffing%20a%20Duck.mp3)
        *   [Tải Run Amok - Incompetech](https://incompetech.com/music/royalty-free/mp3-royaltyfree/Run%20Amok.mp3)

*   **Đề xuất 2: Chiptune Game BGM (Pixabay Music)**
    *   **Đặc điểm:** Nhạc game retro vui nhộn.
    *   **Nguồn tải & Giấy phép:** [Pixabay Music - Cartoon/Retro](https://pixabay.com/music/search/cartoon%20chase/) (Miễn phí hoàn toàn cho sử dụng phi thương mại và thương mại, không bắt buộc ghi nguồn).

---

### 🅱️ Hiệu ứng âm thanh (SFX) - Lưu dưới dạng file `.wav`

#### 1. Âm thanh quét ô: `scan.wav`
Cần âm thanh cực ngắn, nhỏ và có tần số cao để biểu diễn thuật toán chạy mà không làm chói tai.
*   **Đề xuất:** Tiếng "click" hoặc "tick" retro 8-bit.
*   **Nguồn tải đề xuất:**
    *   [Pack âm thanh retro của Kenney (Digital Audio)](https://kenney.nl/assets/digital-audio) (Giấy phép CC0 - Miễn phí hoàn toàn, khuyên dùng gói này vì có sẵn hàng trăm tiếng SFX nhỏ gọn).
    *   [Tiếng Click / Beep ngắn trên Pixabay](https://pixabay.com/sound-effects/search/click/) hoặc [Freesound.org](https://freesound.org/search/?q=8-bit+click).

#### 2. Âm thanh thành công (Đạt mục tiêu): `success.wav`
Tiếng nhạc ngắn vui tươi, báo hiệu Jerry đã tìm được pho mát.
*   **Đề xuất:** Tiếng "Level Up", "Win" hoặc "Chime/Ta-da".
*   **Nguồn tải đề xuất:**
    *   [Tải tiếng Retro Win trên Pixabay](https://pixabay.com/sound-effects/search/retro-win/)
    *   [Tải tiếng Win/Success trên Freesound.org](https://freesound.org/search/?q=success+chime) (Tìm các file có giấy phép CC0 hoặc CC-BY).

#### 3. Âm thanh thất bại (Bị chặn/Không có đường đi): `fail.wav`
Tiếng kêu buồn bã báo hiệu không tìm thấy đường đi.
*   **Đề xuất:** Tiếng "Game Over", "Buzzer" hoặc tiếng "Slide Whistle" giảm dần tông.
*   **Nguồn tải đề xuất:**
    *   [Tải tiếng Game Over trên Pixabay](https://pixabay.com/sound-effects/search/game-over/)
    *   [Tiếng còi buồn bã (Sad Trombone/Slide Whistle) trên Freesound.org](https://freesound.org/search/?q=sad-trombone)

---

## 3. Điều khoản & Ghi công (Attribution)
Khi bạn đóng gói hoặc xuất bản dự án, nếu sử dụng nhạc của **Kevin MacLeod (Incompetech)**, hãy nhớ ghi nguồn ở file README của bạn như sau:
> "Fluffing a Duck" / "Run Amok" Kevin MacLeod (incompetech.com)
> Licensed under Creative Commons: By Attribution 4.0 License
> http://creativecommons.org/licenses/by/4.0/
