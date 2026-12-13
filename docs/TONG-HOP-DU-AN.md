# Tổng hợp dự án Moto-Chan – Bãi giữ xe máy thông minh

Cập nhật: 10/12/2026. File này tóm tắt mọi thứ đã làm, cấu trúc repo, cách chạy, những lưu ý và việc còn lại, để người mới (hoặc Claude trên máy khác) đọc là nắm được dự án mà không cần lịch sử trò chuyện.

## 1. Dự án là gì

**Đồ án 2**, HCMUTE, Khoa Điện – Điện tử.

- **Sinh viên:** Nguyễn Tấn Huy (23161021), Võ Trương Thùy Dương (23161013).
- **GVHD:** ThS. Nguyễn Văn Phúc.

**Ý tưởng:** bãi giữ xe máy xác thực kép bằng **thẻ RFID và biển số**. Hai làn vào/ra dùng chung một trụ điều khiển ESP32. Mỗi làn có:

- 1 đầu đọc thẻ RC522;
- 1 servo SG90 nâng cần barie;
- 2 cảm biến IR: một báo "xe tới", một an toàn dưới cần;
- 1 ESP32-CAM chụp biển số.

Laptop ở chốt chạy broker Mosquitto, máy chủ nhận dạng biển số và trang quản lý.

**Lúc ra, xe chỉ qua được khi thẻ và biển số khớp với lúc vào.** Không khớp thì còi kêu và trang quản lý báo đánh tráo.

**Mô hình** tỉ lệ 1:10, đế 560 × 450 mm: chốt nhân viên trên đảo giữa, tủ barie, cột camera, khoang điện dưới đế.

**Thương hiệu:** Moto-Chan, khẩu hiệu "Chan lo trọn gói, bạn yên tâm đi". Bộ nhận diện nằm ở `assets/brand/`.

**Liên kết:**

- Repo: https://github.com/nguyentanhuy698-maker/bai-giu-xe-thong-minh
- Trang web (GitHub Pages): https://nguyentanhuy698-maker.github.io/bai-giu-xe-thong-minh/

## 2. Trạng thái hiện tại

| Hạng mục | Trạng thái | Ở đâu |
| --- | --- | --- |
| Tổng quan tài liệu, research gap, chỉ tiêu | Xong | Báo cáo Claude Doc (mục 9) |
| Thiết kế hệ thống, lưu đồ, sơ đồ nối dây, mặt bằng | Xong | Báo cáo, `docs/ban-ve-ky-thuat.pdf` |
| Trang mô phỏng 3D có tương tác | Xong | `index.html` |
| Trang quản lý: vận hành, nhân sự, tài chính, máy giữ xe | Xong | `quan-ly.html` |
| Phối cảnh 3D và phối cảnh lắp ráp từ linh kiện thật | Xong | `phoi-canh-3d.html`, `lap-rap-3d.html` |
| Bản vẽ kỹ thuật 11 tờ A3 (TCVN) | Xong | `docs/ban-ve-ky-thuat.pdf` |
| Rập cắt 1:1, 10 tờ A4 | Xong | `docs/rap-cat-1-1-A4.pdf` |
| Chi tiết in 3D: cụm camera, tủ barie, cần, cột đỡ cần, toàn bộ chốt, xe máy mẫu có biển trống | Có file STL, **chưa in thử** | `tools/in-3d/` |
| Firmware Wokwi (nút nhấn thay RC522) | Chạy được trên Wokwi | `wokwi/` |
| Firmware mạch thật (trụ điều khiển) | Viết xong, kiểm cú pháp, **chưa nạp mạch thật** | `firmware/tru_dieu_khien/` |
| Firmware ESP32-CAM | Viết xong, kiểm cú pháp, **chưa nạp** | `firmware/camera_bien_so/` |
| Máy chủ nhận dạng biển số thật | Xong phần mềm; đọc đúng 36/40 ảnh tổng hợp; **chưa đo trên camera thật** | `server/` |
| Kiểm thử phần mềm | 126 tình huống trong báo cáo, cộng các bài tự động ở `tools/kiem-thu/` | `docs/bao-cao-kiem-thu.pdf` |
| Bộ nhận diện thương hiệu Moto-Chan | Đã áp cho 4 trang web và mô hình 3D | `assets/brand/` |
| Mua linh kiện, lắp mô hình, nối mạch | **Chưa làm** | Bảng mua sắm (mục 9) |
| Đo testcase trên mô hình thật cho Chương 4 | **Chưa làm** | Quy trình 9 bước trong `firmware/README.md` |

## 3. Các file trong repo

```
bai-giu-xe-thong-minh/
├── CLAUDE.md                  Hướng dẫn cho Claude Code (tự đọc khi mở thư mục)
├── README.md                  Giới thiệu, tài khoản mẫu, mô tả chức năng trang quản lý
├── index.html                 Trang mô phỏng 3D tương tác (một file, đã đóng gói)
├── quan-ly.html               Trang quản lý (một file, JS thuần, dữ liệu trong localStorage)
├── phoi-canh-3d.html          Phối cảnh 3D, hình chiếu kỹ thuật (một file, đã đóng gói)
├── lap-rap-3d.html            Phối cảnh lắp ráp từ linh kiện thật (đóng gói từ src3d/)
├── assets/brand/              Logo, icon, favicon Moto-Chan + PDF hướng dẫn thương hiệu
├── docs/
│   ├── TONG-HOP-DU-AN.md      File này
│   ├── ban-ve-ky-thuat.pdf    11 tờ A3: BV-01 lắp chung … BV-11 vật tư, nguồn, quy trình lắp
│   ├── rap-cat-1-1-A4.pdf     Rập cắt 1:1 in A4, có khung 50 mm kiểm tỉ lệ in
│   └── bao-cao-kiem-thu.pdf   Báo cáo kiểm thử 28 trang, 126 tình huống
├── firmware/
│   ├── README.md              Nối chân, cài thư viện, nạp, lệnh Serial, quy trình test 9 bước
│   ├── tru_dieu_khien/        Firmware ESP32 trụ điều khiển (mạch thật)
│   ├── camera_bien_so/        Firmware ESP32-CAM: /capture, :81/stream, /status
│   ├── kiem_tra/chup_thu_camera.py Chụp thử 2 camera từ laptop
│   └── mosquitto/mosquitto.conf    Broker: cổng 1883 (ESP32) và 9001 websocket (trang quản lý)
├── server/
│   ├── README.md              Cài đặt, chạy, biến môi trường, cách nhận dạng, mẹo
│   ├── may_chu.py             Máy chủ MQTT thật: chụp → nhận dạng → mở/từ chối, lưu ảnh và xe trong bãi
│   ├── nhan_dang.py           Tìm vùng biển (OpenCV/YOLO), đọc chữ (EasyOCR/Tesseract), chuẩn hoá biển VN
│   └── requirements.txt
├── wokwi/                     Mô phỏng trên wokwi.com: sketch.ino, diagram.json, server_mock.py (giả lập)
├── src3d/                     Mã nguồn lap-rap-3d.html (lap_rap.js + lap_rap_shell.html)
└── tools/
    ├── ban-ve/                Python sinh bản vẽ (bv.py, render.py) và rập (rap.py)
    ├── in-3d/                 Python dựng chi tiết in 3D (in3d.py) → stl/, ảnh xem trước xem/, hướng dẫn README.md
    └── kiem-thu/              Kiểm thử tự động (Playwright + MQTT), chạy bằng chay_tat_ca.py
```

## 4. Hệ thống hoạt động thế nào

### Một lượt xe

1. IR "xe tới" thấy xe → ESP32 gửi `…/lane/in/arrive`. Máy chủ chụp sẵn 1 ảnh.
2. Khách quẹt thẻ → ESP32 gửi `…/lane/in/card` `{"uid":…}`.
3. **Máy chủ đọc biển số.** Chụp tối đa 3 ảnh trong 3 giây và lấy biển số được nhiều ảnh đọc ra nhất.
   - **Làn vào:** ghép cặp thẻ với biển số.
   - **Làn ra:** so biển đọc được với biển lúc vào; lệch quá 1 ký tự thì từ chối.
4. **Máy chủ gửi lệnh** `…/lane/in/cmd` `{"action":"open|deny","sound":…,"plate":…,"img":…}`. ESP32 nâng cần, đổi màu LED WS2812 và cho còi kêu theo mã `sound` (mô hình không dùng loa).
5. **Hạ cần:** IR an toàn thấy xe qua thì hạ cần, hoặc tự hạ sau 15 s. Đang hạ mà có vật dưới cần thì nâng lại.
6. **Khi máy chủ không trả lời:** ESP32 chờ tối đa **5 s**, sau đó giữ barie đóng và báo "Hệ thống đang bận".

### Topic và lệnh MQTT

- **Topic gốc:** `hcmute-da2-baigiuxe`. Firmware, máy chủ và trang quản lý phải dùng trùng nhau.
- **Topic:**
  - `lane/{in|out}/card`, `/arrive`, `/ir`: ESP32 gửi lên.
  - `lane/{in|out}/cmd`: máy chủ hoặc trang quản lý (mở tay) gửi xuống.
  - `pillar/status`: nhịp tim của ESP32.
  - `config` (bản tin giữ lại, trang quản lý gửi máy chủ): `{"cap", "monthly":[UID], "locked":[UID], "watch":[{"plate","reason"}]}`. Trang là nơi quản lý sức chứa, thẻ tháng, thẻ báo mất, xe cần chú ý; gửi lại khi nối broker và khi nội dung đổi. `watch` chỉ gồm xe báo mất cắp và cấm gửi (xe nợ phí trang tự nhắc, không chặn ở làn). Trang **không gửi** `config` lên broker công cộng (HiveMQ, EMQX, mosquitto.org…) vì ai cũng đọc được; khi đó máy chủ dùng `SUC_CHUA` và `the_thang.txt`.
  - `parked/close`, `parked/add` (trang gửi máy chủ): trang đã đóng lượt bằng tay (mở tay làn ra, khách mất thẻ) hoặc tạo lượt không thẻ (mở tay làn vào). `{"uid","plate","reason","t_in","by"}`. Lúc trang chưa nối broker thì xếp hàng đợi, nối lại mới gửi.
  - ESP32 chỉ nghe `lane/{in|out}/cmd`, nên 3 topic trên không làm đổi firmware.
- **Phí gửi xe** do trang quản lý tính theo biểu giá của trang (giá lúc xe vào, phụ thu qua đêm); số `fee` máy chủ gửi kèm chỉ để tham khảo.
- **Mã âm báo** (`sound`) gửi kèm lệnh: `moi_qua` (còi 1 tiếng ngắn), `bai_day` (2 tiếng ngắn), `gap_bao_ve` (1 tiếng dài), `khong_khop` (3 tiếng dài), `loi_ket_noi` (3 tiếng ngắn). **Mô hình không dùng loa**: không có DFPlayer, thẻ nhớ, file mp3.
- **Mã kết quả** (`code`) trong lệnh: `in`, `out`, `full`, `dup`, `dup_plate`, `ocr_fail`, `no_entry`, `mismatch`, `timeout` (máy chủ xử lý quá `HAN_CHOT_MS` = 4,3 s: không ghi lượt, còi báo hệ thống bận), `watch` (xe trong danh sách cần chú ý ở làn ra: giữ lại), `locked` (thẻ đã báo mất).

### Nối chân ESP32 DevKit V1

| Chức năng | Chân |
| --- | --- |
| SPI chung cho 2 RC522 | SCK 18, MISO 19, MOSI 23; RST chung 27 |
| SS RC522 làn vào / ra | GPIO5 / GPIO4 |
| Servo làn vào / ra | GPIO25 / GPIO26 |
| IR xe tới vào / ra (LOW = có xe) | GPIO34 / GPIO36 |
| IR an toàn vào / ra (LOW = có vật) | GPIO35 / GPIO39 |
| Còi (module 3 chân, kêu khi LOW) | GPIO14 |
| LED WS2812 ×2 | GPIO13 |

### Nguồn

- **Adapter 12 V 3 A** qua công tắc và cầu chì tự phục hồi 4 A vào mạch hạ áp XY-3606 (ra 5 V 5 A).
- **Nhánh 5 V:** 2 servo SG90, 2 ESP32-CAM, đèn LED chiếu biển, WS2812. Dòng thường khoảng 1,1 A, lớn nhất khoảng 1,7 A (BV-11).
- **RC522, IR, còi** lấy 3,3 V từ ESP32.

### Kích thước chính của mô hình

Đơn vị mm. Gốc toạ độ ở góc đế phía đường, bên trái.

- **Làn:**
  - Làn RA: X 90–240.
  - Làn VÀO: X 340–490.
  - Đảo giữa: X 240–340, Y 60–390.
- **Chốt:** tâm (290, 215), kích thước 90 × 100.
- **Tủ barie:**
  - Tủ VÀO: tâm (309, 340); trục servo (321; 382,5), cột đỡ cần (495; 382,5).
  - Tủ RA: tâm (271, 110); trục servo (259; 67,5), cột đỡ cần (85; 67,5).
  - Trục servo cao 85, chĩa theo hướng xe chạy, qua vách sau C4 của tủ. Cần barie dài 176, quay lên trong mặt phẳng song song vách C4.
- **Camera:**
  - Đặt cách biển số 145 mm, xoay 35,8°, chúc 15°.
  - Biển số mô hình cỡ **44 × 30 mm** (gấp đôi tỉ lệ 1:10 cho dễ đọc), tâm cao 58. Phối cảnh `lap-rap-3d.html` vẫn vẽ biển 22 × 16.
- Các toạ độ còn lại có đủ trong BV-02.

## 5. Cách chạy

### Trang web (không cần cài gì)

Mở trực tiếp file `.html` bằng trình duyệt, hoặc dùng link GitHub Pages.

**Muốn trang quản lý hiện ảnh thật từ camera** thì phải mở qua http:

1. Chạy `python -m http.server 8000` trong thư mục repo.
2. Mở http://localhost:8000/quan-ly.html

**Tài khoản mẫu:**

- Quản lý: `nguyentanhuy` hoặc `votruongthuyduong`, mật khẩu `admin123`.
- Nhân viên: `phanquochuy`, `nguyenthanhphat`…, mật khẩu `123456`.

### Hệ thống thật trên laptop (Windows)

```
mosquitto -c firmware/mosquitto/mosquitto.conf -v
pip install -r server/requirements.txt
$env:CAM_IN="http://<IP cam vào>/capture"; $env:CAM_OUT="http://<IP cam ra>/capture"; python server/may_chu.py
python -m http.server 8000
```

**Chưa có camera:** chạy `$env:GIA_LAP_CAMERA="1"` trước, máy chủ sẽ lấy biển số ngẫu nhiên. Các bước còn lại như trên.

**Thử bộ nhận dạng trên ảnh:** `python server/nhan_dang.py anh.jpg` hoặc `python server/nhan_dang.py http://<IP>/capture`.

### Firmware

Arduino IDE, gói esp32 của Espressif bản 3.x. Thư viện: MFRC522, PubSubClient, ArduinoJson 7, ESP32Servo 3.x, Adafruit NeoPixel.

**Trụ điều khiển** (`firmware/tru_dieu_khien`):

1. Sửa Wi-Fi, IP laptop (`MQTT_HOST`), `TOPIC_ROOT`.
2. Nạp code, mở Serial 115200.
3. Thử từng khối bằng lệnh Serial:

| Lệnh | Thử gì |
| --- | --- |
| `i` | Trạng thái các khối |
| `v`, `r` | Giả lập quẹt thẻ ở làn vào, làn ra |
| `mv`, `mr` | Mở tay barie làn vào, làn ra |
| `s1`…`s5` | Còi kêu thử 5 kiểu âm báo |
| `b` | Còi kêu 3 tiếng |

**Camera** (`firmware/camera_bien_so`):

- Board **AI Thinker ESP32-CAM**, nạp qua đế ESP32-CAM-MB.
- Nạp 2 lần: lần đầu `CAM_NAME = "cam-vao"`, lần sau `"cam-ra"`.

**Wokwi:** mở wokwi.com, dán nội dung `wokwi/sketch.ino` và `wokwi/diagram.json`, rồi chạy `wokwi/server_mock.py` trên máy.

### Bản vẽ và rập

```
python tools/ban-ve/render.py    # ra out/…pdf (cần playwright + Chrome)
python tools/ban-ve/rap.py       # ra out_rap/rap-cat-1-1-A4.pdf
```

In rập ở **tỉ lệ 100 %**, tắt "Vừa trang", rồi đo khung 50 mm ở góc mỗi tờ để kiểm tra.

### Kiểm thử tự động

```
pip install playwright amqtt paho-mqtt opencv-python numpy pillow pytesseract
python -m playwright install chromium
python tools/kiem-thu/chay_tat_ca.py
```

Script tự bật web server (cổng 8771) và broker thử (1883, websocket 8090).

**Kết quả lần chạy gần nhất (03/12/2026):**

| Bài kiểm thử | Kết quả |
| --- | --- |
| `pw_test` | 14/14 |
| `sc_test` | 18/18 |
| `ux_test` | 12/12 |
| `fin_test` | chạy hết, không lỗi |
| `fin_test2` | 18/18 |
| `gate_test` | 12/12 |
| `extra_test` | 14/15 (X14 lúc đạt lúc không, xem mục 6) |
| Máy chủ end-to-end | 12/12 |
| Ảnh thật trên trang quản lý | 7/7 |

Các bài nhận dạng cần cài Tesseract-OCR.

### Sửa trang 3D

- **`lap-rap-3d.html`:** sửa `src3d/lap_rap.js`, rồi đóng gói lại:
  ```
  npm i three esbuild
  npx esbuild src3d/lap_rap.js --bundle --minify --format=iife --outfile=bundle.js
  ```
  Sau đó thay chuỗi `/*BUNDLE*/` trong `src3d/lap_rap_shell.html` bằng nội dung `bundle.js`. Trong nội dung đó, đổi `</script` thành `<\/script`.
  Dùng `three@0.187.0` (bản đang đóng gói) và build ở thư mục ngoài repo. Nếu `package.json` có dòng `"type": "commonjs"` (do `npm init -y` thêm) thì xoá đi, không thì esbuild bọc thêm lớp CommonJS và bundle khác bản cũ.
- **`index.html`, `phoi-canh-3d.html`:** là file đã đóng gói, **mã nguồn gốc không có trong repo**. Muốn sửa thì sửa thẳng trong file và chỉ sửa nhỏ, vì phần JS đã bị nén.

## 6. Lưu ý quan trọng

### Phần cứng

- **2 RC522 dùng chung chân RST (GPIO27).** Firmware luôn giữ chân này ở mức HIGH. Đừng bỏ đoạn `holdRfidRst()`: thiếu nó thì cả 2 đầu đọc có thể tắt, đọc thẻ lúc được lúc không.
- **ESP32-CAM cần nguồn 5 V khỏe**, đặt tụ 470 µF ngay chân 5V. Báo "Brownout detector was triggered" là nguồn yếu.
- **WS2812** chạy 5 V nhưng tín hiệu từ ESP32 chỉ 3,3 V. Nếu LED nháy sai màu hoặc không sáng, cấp chân 5V của WS2812 qua 1 diode 1N4007.
- **GPIO34–39 không có điện trở kéo lên bên trong.** Cảm biến FC-51 đã có sẵn kéo lên trên bo nên nối thẳng được. Cấp 3,3 V cho FC-51, **không cấp 5 V**.
- **Còi** là module 3 chân, kêu khi chân điều khiển LOW (`BUZZER_ACTIVE_LOW 1`). Còi kêu liên tục ngay khi bật nguồn thì đổi thành 0.
- **Lắp servo:** đặt servo về 0° trước rồi mới gắn cần nằm ngang.
- **Servo là SG90** (TS90M cùng cỡ), không phải MG996R. SG90 chỉ kéo khoảng 1,8 kg·cm nên cần barie phải nhẹ: cần mica 176 × 8 × 4 nặng khoảng 7 g là đủ, đừng thay bằng thanh gỗ hay nhôm.
- **Servo bắt vào vách sau C4 của tủ**, trục chĩa theo hướng xe chạy (làn vào: về phía bãi; làn ra: về phía đường). Khoét C4 lỗ 12,8 × 23,4, 2 lỗ tai cách 27,5 theo chiều đứng, trục cách vách phía làn 13; lấy dấu lại theo servo thật trước khi khoan. Trước 10/12/2026 bản vẽ đặt trục servo ngang qua làn, lắp như vậy servo không nâng được cần.
- **Hai servo cùng kẹt** (khoảng 0,7 A mỗi chiếc) thì nhánh 5 V vẫn chỉ khoảng 2,6 A, dưới mức 5 A của mạch hạ áp. Cầu chì 4 A chỉ ngắt khi chập.

### Phần mềm

- **ESP32 chỉ chờ server 5 s.** Máy chủ nhận dạng giữ cả lượt trong khoảng 3 s. Đừng tăng số lần chụp hay thời gian chờ mà không xem lại giới hạn này.
- **Bộ đệm MQTT của ESP32** phải đặt `setBufferSize(512)`. Lệnh từ server dài 250–280 byte; bộ đệm mặc định 256 byte sẽ làm rơi lệnh.
- **Ảnh chụp sẵn lúc xe tới** chỉ dùng 1 lần và trong 4 s. Trước đây từng có lỗi lượt sau dùng nhầm ảnh xe trước.
- **Gọi camera trong mạng LAN không qua proxy hệ thống** (`ProxyHandler({})`). Laptop có cài proxy sẽ làm hỏng nếu đi qua proxy.
- **Trang quản lý lưu dữ liệu trong localStorage** của trình duyệt; đăng nhập chỉ là mô hình. Hệ thống thật nên có máy chủ FastAPI + SQLite. Đây là một hạn chế đã ghi trong báo cáo.
- **Broker công cộng không mật khẩu** chỉ dùng để thử. Khi làm thật, dùng Mosquitto trên laptop.
- **Ngày làm việc** tính từ 6:00 đến 6:00 hôm sau. Ca sáng 6–14, ca chiều 14–22, ca đêm 22–6.
- **Kiểm thử X14** ("khách mất thẻ" với xe từ trang mô phỏng) lúc đạt lúc không vì phụ thuộc thời điểm. Chạy lại thường đạt.

### Số liệu

- **Tỉ lệ nhận dạng 90 %** là đo trên **ảnh tổng hợp**, chưa phải số đo thật. Chương 4 phải dùng số đo trên ESP32-CAM thật.
- **Giá linh kiện** trong bảng mua sắm là ước tính, phải hỏi lại khi mua.
- **CCCD và số tài khoản** trong dữ liệu mẫu của trang quản lý đều là số giả.

### Thương hiệu

| Màu | Mã | Dùng cho |
| --- | --- | --- |
| Chan Teal | `#0F7C8C` | Nút chính, nhấn |
| Deep Navy | `#0B3C49` | Nền tối, chữ |
| Safety Orange | `#FF9F1C` | Chỉ làm điểm nhấn; **không dùng làm chữ trên nền sáng** |
| Mist | `#E8F4F5` | Nền nhạt |

- **Font:** tiêu đề Nunito Black/ExtraBold, nội dung Be Vietnam Pro.
- **Mô hình 3D:** biển tên chốt nền teal chữ trắng, cần barie sọc cam–trắng.
- **Giữ nguyên màu:** tủ barie vàng và vạch vàng–đen trên đảo là màu vật liệu thật và vạch an toàn.

## 7. Việc còn lại

1. Mua linh kiện theo bảng mua sắm, khoảng 2,2 triệu đồng (gồm khoảng 800 nghìn thuê in 3D cả xe mẫu, giá ước tính).
2. In thử 1 hộp camera và 1 tủ barie (`tools/in-3d/`), lắp linh kiện thật vào để kiểm khe, rồi in đủ bộ. Cắt đế và kính mica trong theo rập và kích thước trong `tools/in-3d/README.md`, hàn bo chính theo BV-08.
3. Nạp firmware, thử từng khối theo quy trình 9 bước (`firmware/README.md`), ghi lại kết quả.
4. Nạp 2 ESP32-CAM, căn góc camera bằng thước góc trên rập tờ 7 (dùng chân cột in 3D thì áp cạnh phẳng của đế vào mép đảo là đúng góc).
5. **Đo nhận dạng trên camera thật.** Nếu dưới chỉ tiêu, chụp khoảng 300 ảnh biển trên mô hình để huấn luyện YOLOv8n. Đặt file đã huấn luyện ở `server/models/bien_so.pt`, máy chủ sẽ tự dùng.
6. Đo các testcase 1–12 trên mô hình thật, đưa số liệu vào Chương 4 của báo cáo.
7. **Tuỳ chọn:**
   - Thêm nút Tiền mặt / Chuyển khoản ở làn ra.
   - Chuyển MQTT sang QoS 1 kèm mã sự kiện.
   - Máy chủ FastAPI + SQLite cho trang quản lý.
   - In logo Moto-Chan lên khung tên bản vẽ và rập.

## 8. Lịch sử làm việc (tóm tắt)

1. **Trang web và Wokwi:** trang mô phỏng và phối cảnh 3D, rồi mô phỏng Wokwi trụ điều khiển 2 làn.
2. **Trang quản lý**, làm theo 3 phần:
   - phiên đăng nhập, quyền;
   - vận hành bãi xe;
   - nhân sự.
   
   Sau đó thêm tài chính, đăng ký và xếp ca, mục Máy giữ xe nối MQTT.
3. **Kiểm thử và firmware:** báo cáo kiểm thử 126 tình huống, firmware mạch thật, sửa bộ đệm MQTT.
4. **Phối cảnh lắp ráp và bản vẽ:** phối cảnh lắp ráp từ linh kiện thật, bản vẽ kỹ thuật 11 tờ, rập cắt 1:1.
5. **Rà soát trước khi mua linh kiện:**
   - sửa chân RST dùng chung của RC522;
   - viết firmware ESP32-CAM và quy trình test 9 bước;
   - làm máy chủ nhận dạng biển số thật;
   - bỏ camera người lái cho khớp phần cứng.
6. **Thương hiệu:** áp bộ nhận diện Moto-Chan.
7. **Bàn giao:** bảng mua sắm linh kiện, file tổng hợp này, đưa bộ kiểm thử vào repo.
8. **Bỏ loa (12/2026):** mô hình không dùng loa nữa. Bỏ DFPlayer Mini, loa 3 W, thẻ nhớ và điện trở 1 kΩ ở chân TX2; GPIO16, GPIO17 để trống. Còi kêu theo 5 kiểu thay giọng nói (định dạng lệnh MQTT giữ nguyên). Đã sửa firmware, Wokwi, bản vẽ, rập, phối cảnh lắp ráp và tài liệu.
9. **Đổi servo MG996R sang SG90 (09/12/2026):** sửa lỗ khoét vách tủ barie (BV-06, rập tờ 5–6), kích thước servo (BV-10), vật tư và ngân sách nguồn (BV-11), sơ đồ nối dây (BV-08), phối cảnh lắp ráp, chú thích firmware. Mạch điện, chân cắm J2, J3 và code điều khiển giữ nguyên.
10. **Sửa hướng trục servo (10/12/2026):** trục servo trước đây chĩa ngang qua làn, trong khi cần barie quay quanh trục dọc đường, nên servo không nâng được cần. Nay servo bắt vào vách sau C4, trục chĩa theo hướng xe chạy, cần dài 176 áp song song vách. Hai tủ dời 15 mm về phía chốt để cột đỡ cần vẫn nằm trên vỉa hè; khe IR an toàn lệch 18 về phía cần. Đã sửa `geom.py`, BV-01, BV-02, BV-06, rập tờ 5, 6, 8, 9, 10 và phối cảnh lắp ráp. `index.html`, `phoi-canh-3d.html` và ảnh minh hoạ trên BV-01 là bản đóng gói cũ, vẫn vẽ tủ ở vị trí cũ (chỉ để minh hoạ).
11. **Chi tiết in 3D (13/12/2026):** dựng bằng Python (`tools/in-3d/in3d.py`, thư viện manifold3d) các chi tiết in thay mica và ống nhôm: cụm camera (chân cột liền tay đỡ đèn và khối vát 15°, hộp có khe giữ ESP32-CAM, mái), tủ barie có sẵn lỗ servo SG90 và khe IR, cột đỡ đầu cần, thân chốt và vách sau. Đế cột camera có cạnh phẳng áp vào mép đảo để tự đúng góc 35,8°. Ghép thử trên máy không chồng lấn, tâm ống kính cao 97 mm như BV-07. Chưa in thử. Bản vẽ BV-04 đến BV-07 vẫn vẽ theo phương án mica.
    Cùng ngày, in 3D thêm khung kính chốt (liền 4 trụ góc, 2 quầy), mái liền biển tên và cần barie; thân chốt có sẵn gá RC522, WS2812, còi, FC-51; tủ barie có bệ FC-51. Bảng mua sắm: các món mica màu, nhôm, inox về 0, thêm dòng in 3D 600 nghìn (tổng thành 2,01 triệu). Chỉ còn đế và kính mica trong là cắt tay.
    Cùng ngày, rà độ khớp với `geom.py`: chốt, tủ, trục servo, cụm camera khớp; sửa đầu cần barie (trước đây đầu chặn dày 6 không lọt rãnh 5 của ngàm và chồng 1 mm lên ngàm, nay thòng xuống nằm trong rãnh); bỏ gờ dưới khung kính (phải in treo). Thêm xe máy mẫu 1:10 dạng khối đơn giản, in 2 nửa, và biển số trống phóng to 44 × 30 (dán decal; ước tính khoảng 207 × 168 px trong ảnh 800 × 600, gấp 4 lần diện tích biển cũ). Tờ decal 28 biển `tools/in-3d/bien-so-dan-xe-A4.pdf` (sinh bằng `bien_so.py`), thử trên ảnh giả lập đọc đúng 28/28; ghép thử cả làn vào trên máy: xe không chạm gì, camera thấy trọn biển, 2 tia IR gặp xe ở khoảng 75 mm.
    Cùng ngày, chốt đèn chiếu biển là đoạn LED dây 2835 5 V (120 bóng/m, cắt 50 mm, 6 bóng ≈ 100 mA) qua S8050 như BV-08, thay đèn LED USB 6 bóng; sửa BV-01, BV-08, BV-10, BV-11 và bảng mua sắm.
    Cùng ngày, rà toàn bộ phần mô hình trước khi in: ghép thử cả 2 làn (không va chạm, camera thấy trọn biển, 2 tia IR gặp xe), so khe với thông số chuẩn linh kiện. Sửa hộp camera (bo ESP32-CAM trước chỉ ăn gân 0,5 mm, gân sau chạm chân header; nay hộp 36 × 32, bo tì 2 gân trước, trước bo còn ≈ 9 mm cho ống kính), nới lỗ servo, lỗ tai, chốt WS2812, vòng còi, nắp tủ; vát ke thân chốt; cột đỡ cần in lật ngược. **Firmware camera trước đó không điều khiển GPIO13 nên đèn chiếu biển (qua S8050, BV-08) không sáng**; nay bật suốt khi camera chạy (đã biên dịch thử).
    Cùng ngày: lỗ jack DC ở mặt sau đế đổi Ø8 → Ø11 cho khớp jack bắt panel DC-022 (ren khoảng 11 mm) đã chọn (BV-03, rập tờ 10, bảng mua sắm dòng 18).
    Cùng ngày: ESP32 dùng cổng USB-C nên cáp nối dài bắt panel đổi sang USB-C (BV-03, BV-11, rập tờ 10, bảng mua sắm).

## 9. Tài liệu nằm ngoài repo

Đây là các tài liệu trên claude.ai, mở được bằng tài khoản của Huy:

- **Báo cáo "ĐA2 – Tổng quan tài liệu & Research gap"** (Claude Doc): https://claude.ai/artifact/JFritMCCbNo87AHH3DowJs
  - Gồm: tổng quan tài liệu, research gap, chỉ tiêu, sơ đồ khối, lưu đồ, nối dây, kiến trúc phần mềm, kịch bản kiểm thử, tiến độ, máy chủ nhận dạng, hạn chế, tài liệu tham khảo IEEE.
  - Ngày 13/12/2026 đã sửa cho khớp phần cứng hiện tại: dự toán 1,64 triệu (gộp theo nhóm, khớp bảng mua sắm), bỏ DFPlayer, loa, camera người lái, đổi MG996R sang SG90, sửa chân còi trong sơ đồ nối dây.
- **Bảng mua sắm "Moto-Chan – Danh sách linh kiện cần mua"** (Claude Sheets): https://claude.ai/artifact/GbPtHeuprtjp8GVSDbfbmW
  - 50 dòng, tổng dự kiến khoảng 2.196.900 đ, có ô tick "Đã mua". Ngày 13/12/2026 các món được thay bằng in 3D đặt số lượng 0, thêm dòng in 3D.
  - Đã sửa ngày 13/12/2026 cho khớp BV-11: bỏ DFPlayer Mini, loa 3 W, thẻ microSD; servo MG996R đổi sang SG90 (hoặc TS90M); điện trở 1 kΩ còn 2; vít tai servo M2 × 8; còi là module 3 chân kích mức thấp.
