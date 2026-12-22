<div align="center">

# 🎄 Hòa Nhịp Giáng Sinh — Terminal Karaoke & ASCII Show

**Trình phát nhạc karaoke và hoạt cảnh Giáng Sinh (kèm Đội Tàu Astral) chạy trực tiếp trong terminal bằng Python.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Rich](https://img.shields.io/badge/UI-Rich-ff69b4)
![Pygame](https://img.shields.io/badge/Audio-Pygame-00C853)
![Whisper](https://img.shields.io/badge/AI%20Sync-stable--ts-orange)

</div>

---

## ✨ Tính năng nổi bật

- **Đồng bộ lời bài hát tự động:** Sử dụng `stable-ts` (Whisper) để căn chỉnh mốc thời gian từng câu hát và lưu vào `lyrics_synced.json` (chỉ cần chạy AI ở lần đầu).
- **Hỗ trợ tách nhạc nền & giọng hát:** Phát song song file nhạc nền (`BGM`) và giọng hát (`Vocal`), dễ dàng chỉnh âm lượng `VOCAL_VOLUME = 0.0` để chuyển sang chế độ hát karaoke.
- **Hai hiệu ứng chạy lời:** Hỗ trợ `karaoke` (chữ sáng dần theo nhịp) và `typewriter` (chữ hiện dần như máy đánh chữ).
- **Hoạt cảnh ASCII sống động:**
  - Bầu trời sao lấp lánh, trăng khuyết và tuyết rơi theo thời gian thực.
  - **Đội Tàu Astral** (*Honkai: Star Rail*) chạy vòng qua bầu trời với hiệu ứng khói sao và đường ray phát sáng.
  - Ngôi nhà gỗ Giáng Sinh, đèn đường, dây đèn nhấp nháy, chim cánh cụt, người tuyết vẫy tay và bảng gỗ tùy chỉnh.
- **Bùng nổ ở điệp khúc:** Tự động nhận diện điệp khúc qua từ khóa (`CHORUS_KEYWORDS`) để tăng cường vệt sao băng, đường ray đổi màu RGB và bắn pháo hoa dày hơn.
- **Màn kết pháo hoa (Finale):** Khi hết nhạc, hệ thống tự động bắn pháo hoa lớn và hiển thị lời chúc Giáng Sinh.

---

## 🚀 Cài đặt và chạy

### Yêu cầu hệ thống
- **Python 3.10** trở lên.
- **FFmpeg** (chỉ cần khi chưa có sẵn `lyrics_synced.json` và cần chạy căn chỉnh bằng `stable-ts`).
- Cửa sổ terminal nên rộng tối thiểu **93 cột** và cao tối thiểu **26 dòng** để hiển thị trọn vẹn hoạt cảnh.

### Các bước thực hiện

```bash
# 1. Cài đặt thư viện bắt buộc
pip install pygame rich

# 2. Cài đặt stable-ts (chỉ cần nếu muốn tự động căn chỉnh lời từ đầu)
pip install stable-ts

# 3. Chạy chương trình
python main.py
```

> Nhấn `Ctrl + C` bất cứ lúc nào để dừng phát và thoát chương trình.

---

## 📂 Chuẩn bị file tài nguyên

Đặt các file sau **cùng thư mục** với `main.py` và chạy lệnh từ thư mục đó:

| File | Vai trò | Bắt buộc? |
|---|---|---|
| `main.py` | Mã nguồn chính của chương trình | Có |
| `audio [music].wav` | Nhạc nền (instrumental / beat) | Ít nhất 1 trong 2 file âm thanh |
| `audio [vocals].wav` | Giọng hát (ưu tiên dùng để căn lời) | Ít nhất 1 trong 2 file âm thanh |
| `HoaNhipGiangSinh.txt` | Lời bài hát (UTF-8, mỗi câu một dòng) | Có (nếu chưa có JSON) |
| `lyrics_synced.json` | Mốc thời gian từng câu hát | Tự động tạo ở lần chạy đầu |

> Chương trình cũng hỗ trợ nhiều tên file âm thanh phổ biến khác (khai báo trong `BGM_CANDIDATES` và `VOCAL_CANDIDATES`) và sẽ tự động lấy file đầu tiên tìm thấy.

---

## 🕒 Định dạng `lyrics_synced.json`

Bạn có thể chỉnh sửa trực tiếp thời gian (`start`, tính bằng giây) nếu muốn tinh chỉnh độ trễ của lời hát, hoặc xóa file này để chương trình căn chỉnh lại bằng AI.

```json
[
  { "start": 1.25, "text": "Câu hát thứ nhất" },
  { "start": 4.80, "text": "Câu hát thứ hai" }
]
```

---

## ⚙️ Tùy chỉnh cấu hình

Các thông số đều nằm ở đầu file `main.py`:

| Biến | Mặc định | Mô tả |
|---|---|---|
| `BGM_VOLUME` | `0.85` | Âm lượng nhạc nền (`0.0` → `1.0`) |
| `VOCAL_VOLUME` | `1.0` | Âm lượng giọng hát (`0.0` để tắt vocal, hát karaoke) |
| `LYRIC_EFFECT` | `"karaoke"` | Hiệu ứng lời: `"karaoke"` hoặc `"typewriter"` |
| `TRAIN_CAR_COUNT` | `4` | Số toa tàu (tối thiểu `2`) |
| `TRAIN_SPEED` | `14.0` | Tốc độ tàu chạy (cột/giây) |
| `TRAIN_INTERVAL` | `0.07` | Tốc độ cập nhật khung hình tàu (giây) |
| `SIGN_TEXT` | `"Rinka-Mod"` | Dòng chữ hiển thị trên bảng gỗ |
| `FINALE_MESSAGE` | `"Giáng Sinh Vui Vẻ Nhé"` | Lời chúc ở màn kết pháo hoa |
| `FINALE_DURATION` | `7.0` | Thời lượng màn kết (giây) |
| `TEST_FINALE` | `False` | Đặt `True` để xem thử ngay màn kết pháo hoa |
| `BLINK_INTERVAL` | `0.40` | Nhịp vẫy tay và đèn nhấp nháy (giây) |
| `SNOW_INTERVAL` | `0.16` | Nhịp tuyết rơi (giây) |
| `SNOW_SPAWN_RANGE` | `(1, 3)` | Số bông tuyết sinh thêm mỗi nhịp |
| `FIREWORK_INTERVAL` | `0.09` | Tốc độ khung hình pháo hoa (giây) |
| `CHORUS_KEYWORDS` | *(tuple)* | Từ khóa nhận diện điệp khúc để kích hoạt hiệu ứng mạnh |

---

## 🏗️ Luồng hoạt động & Kiến trúc

```text
find_audio_files() ──▶ load_or_align_lyrics() ──▶ play_synced_show() ──▶ run_finale_firework()
```

### Cách dựng hình trên Terminal
- Toàn bộ khung hình được quản lý dưới dạng lưới 2 chiều chứa các cặp `(ký_tự, style_màu)`. Ký tự rỗng `""` đóng vai trò trong suốt, dấu cách `" "` sẽ che lớp nền phía sau.
- Thứ tự vẽ các lớp từ xa tới gần:
  1. Bầu trời sao & mặt trăng
  2. Tuyết rơi
  3. Pháo hoa
  4. Đội Tàu Astral (di chuyển vòng tròn bằng phép chia lấy dư)
  5. Ngôi nhà gỗ, đèn đường, dây đèn, chim cánh cụt, hộp quà, người tuyết & bảng gỗ
  6. Mặt đất phủ tuyết

### Phân nhóm hàm chính

| Nhóm chức năng | Các hàm |
|---|---|
| Âm thanh & lời | `find_audio_files`, `load_or_align_lyrics`, `get_current_lyric_index`, `get_lyric_reveal_count`, `is_chorus_line` |
| Hiệu ứng động | `init_sky_stars`, `init_snowflakes`, `update_snowflakes`, `create_firework`, `create_finale_burst`, `update_fireworks` |
| Vẽ cảnh ASCII | `_draw_starry_sky`, `_draw_fireworks`, `_draw_astral_express_horizontal`, `_draw_christmas_cabin`, `_draw_street_lamp`, `_draw_festive_garland`, `_draw_penguin`, `_draw_snowman`, `_draw_signboard`, `_draw_snowy_ground` |
| Ghép khung hình | `build_christmas_scene`, `build_finale_scene`, `build_lyrics_panel`, `build_finale_panel` |
| Điều khiển chính | `play_synced_show`, `run_finale_firework`, `main` |

---

<div align="center">

Chúc bạn có một mùa Giáng Sinh an lành và ấm áp! ❄️✨

</div>