# CLAUDE.md – Moto-Chan · Bãi giữ xe máy thông minh (Đồ án 2, HCMUTE)

Đọc toàn bộ bối cảnh dự án trong file tổng hợp trước khi làm bất cứ việc gì:

@docs/TONG-HOP-DU-AN.md

## Cách làm việc với chủ dự án (Huy)

- Luôn trả lời bằng **tiếng Việt**.
- Huy là sinh viên Điện tử – Viễn thông, quen ESP32, MQTT, Python, làm được cả phần cứng lẫn web. Không cần giải thích kiến thức cơ bản.
- **Nói thẳng chỗ chưa kiểm được.** Ví dụ: firmware chưa nạp mạch thật, tỉ lệ nhận dạng mới đo trên ảnh tổng hợp. Đừng làm như đã kiểm.
- Sửa xong thì chạy lại kiểm thử liên quan (`python tools/kiem-thu/chay_tat_ca.py <tên bài>`). Sửa giao diện thì chụp màn hình xem lại.

## Quy tắc khi sửa code

- **Topic MQTT và định dạng lệnh** dùng chung giữa `firmware/`, `wokwi/`, `server/` và `quan-ly.html`. Đổi ở một nơi thì phải đổi đủ ở các nơi còn lại.
- **Một lượt quẹt thẻ phải xong trong khoảng 3 s.** ESP32 chỉ chờ máy chủ 5 s.
- Giữ `holdRfidRst()` trong firmware: 2 RC522 dùng chung chân RST. Giữ `setBufferSize(512)` cho PubSubClient.
- `index.html` và `phoi-canh-3d.html` là file đã đóng gói, không có mã nguồn trong repo: chỉ sửa nhỏ, sửa thẳng trong file. `lap-rap-3d.html` sửa ở `src3d/` rồi đóng gói lại (cách làm ở mục 5 của file tổng hợp).
- `quan-ly.html` là một file JS thuần, sửa trực tiếp. Sửa xong chạy các bài `pw_test`, `gate_test`, `extra_test`.
- **Bản vẽ và rập** sinh bằng Python trong `tools/ban-ve/`. Sửa ở mã nguồn rồi chạy lại `render.py` hoặc `rap.py`, không sửa PDF bằng tay.
- **Màu thương hiệu:** teal `#0F7C8C`, navy `#0B3C49`, cam `#FF9F1C` (chỉ làm điểm nhấn, không làm chữ trên nền sáng), Mist `#E8F4F5`. Font Nunito cho tiêu đề, Be Vietnam Pro cho nội dung.
- **Dữ liệu mẫu:** CCCD và số tài khoản trong dữ liệu mẫu là số giả. Không đưa thông tin cá nhân thật vào repo.
- **Commit:** message bằng tiếng Việt, nói rõ đã đổi gì.
