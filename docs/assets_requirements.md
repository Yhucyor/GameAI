# Hướng Dẫn & Yêu Cầu Về Tài Nguyên (Assets Requirements)

Tài liệu này tổng hợp các tiêu chuẩn về định dạng, độ phân giải và cách đặt tên cho toàn bộ file hình ảnh, âm thanh trong thư mục `Assets/` nhằm đảm bảo tính đồng bộ (chuẩn Pixel Art) và giúp Game Engine tự động nạp tài nguyên mà không bị lỗi.

---

## 1. Các Ảnh Nền (Backgrounds) Cần Bổ Sung
Đây là các file ảnh tĩnh dùng làm background cho các màn hình Menu mà bạn dự định vẽ thêm. Hệ thống đã được lập trình sẵn để tự động nạp các ảnh này nếu chúng tồn tại trong thư mục `Assets/`.

| Thành phần | Tên file bắt buộc | Định dạng | Kích thước khuyên dùng | Mô tả |
| :--- | :--- | :--- | :--- | :--- |
| **Nền Menu Chính** | `main_menu_bg.png` | `.png` | **800 x 600** px | Nền tĩnh mô tả cảnh Tom đuổi Jerry, dùng cho màn hình có chữ NEW GAME, CHOOSE MAP. Khớp hoàn toàn với kích thước cửa sổ game. |
| **Nền Chọn Màn** | `map_select_bg.png` | `.png` | **800 x 600** px | Nền tĩnh cho màn hình lưới Chọn Map. Nên dùng màu tối hoặc ít chi tiết ở giữa để làm nổi bật 6 ô map preview. |
| **Ảnh Preview Map 1** | `map_preview_1.png` | `.png` | **180 x 90** px | Hình ảnh phác thảo thu nhỏ của Level 1 (Nhà bếp). Tỷ lệ khung là 2:1. |
| **Ảnh Preview Map 2** | `map_preview_2.png` | `.png` | **180 x 90** px | Hình ảnh phác thảo thu nhỏ của Level 2 (Phòng khách). |
| **Ảnh Preview Map 3** | `map_preview_3.png` | `.png` | **180 x 90** px | Hình ảnh phác thảo thu nhỏ của Level 3 (Ống khói / Mái nhà). |
| **Ảnh Preview Map 4-6**| `map_preview_4.png` ... | `.png` | **180 x 90** px | Dùng cho các map sẽ phát triển trong tương lai. |

> **Lưu ý:** Nếu bạn vẽ ảnh pixel ở kích thước cực nhỏ (VD: 400x300 hay 200x150), hãy export ảnh ra (scale up không nội suy/Nearest Neighbor) lên đúng độ phân giải 800x600 để giữ độ sắc nét "răng cưa" cổ điển thay vì bị mờ.

---

## 2. Các Assets Đã Có Sẵn (Characters & Tiles)
Dưới đây là thống kê đặc điểm của các tài nguyên hệ thống đang sử dụng, bạn có thể dựa vào đây làm quy chuẩn nếu muốn thiết kế lại hoặc vẽ thêm nhân vật/chướng ngại vật.

### 2.1 Hình Ảnh Nhân Vật (Sprites)
Tất cả ảnh nhân vật đều nằm trong các thư mục tương ứng `Assets/Tom`, `Assets/Jerry`, `Assets/Spike`.

- **Cấu trúc thư mục:** Được chia nhỏ theo hành động: `Running/`, `Standing/`, `Attacking/`, `Defeated/`, `Hurt/`.
- **Cách đặt tên:** `[TênNhânVật]_[HànhĐộng]_[Hướng]_[KhungHình].png`
  - Ví dụ: `Tom_Running_East_1.png`, `Jeery_Running_1.png`, `Spike_Standing_0.png`.
- **Định dạng:** `.png` (Bắt buộc phải có nền trong suốt - Transparent Background).
- **Kích thước:** Các sprite đơn lẻ không bị gò bó chuẩn chung vì Engine có code tự động Scale. Tuy nhiên, nên vẽ khung canvas hình vuông (VD: 32x32 hoặc 64x64) để khi Game Engine đưa vào lưới (ô vuông 40x40) nhân vật không bị lệch tâm.

### 2.2 Tiles (Gạch lát nền/Tường)
- **Tên file hiện tại:** `GrassField.png`
- **Chức năng:** Dùng làm gạch lát nền fallback khi game không tìm thấy ảnh background menu, và dùng trong các file Map Loader nếu cần.
- **Kích thước:** Thường là hình vuông tỷ lệ chẵn (32x32, 64x64, 80x80 px). Khi lên màn hình, `main.py` đang dùng hàm scale thành `80x80` px để lát kín theo cơ chế lặp (tiling).

---

## 3. Hiệu Ứng Âm Thanh (Sound Effects / SFX)
Nằm trong thư mục `Assets/sounds/`. Hệ thống âm thanh của game yêu cầu file phải có đuôi `.wav` để tương thích tốt nhất với thư viện `pygame.mixer` mà không bị lỗi độ trễ (latency).

| Tên file hiện tại | Định dạng | Chức năng trong game |
| :--- | :--- | :--- |
| `scan.wav` | `.wav` | Âm thanh tiếng bíp (sonar) nhịp độ cao, phát liên tục khi Agent AI đang duyệt qua từng ô vuông đồ thị. |
| `success.wav` | `.wav` | Tiếng reo hò / tiếng chuông khi Jerry chạm vào đích (Phô mai / Cánh cửa). |
| `fail.wav` | `.wav` | Âm thanh báo hiệu màn hình Game Over khi Tom bắt được Jerry hoặc Agent không tìm ra lối đi. |

> **Mẹo:** Nếu bạn muốn thêm nhạc nền (Background Music), nên sử dụng định dạng `.mp3` hoặc `.ogg` để tối ưu dung lượng file, và lưu vào một thư mục như `Assets/music/`. (Tính năng này chưa được kích hoạt trong `main.py` hiện tại).
