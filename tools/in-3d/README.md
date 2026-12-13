# Chi tiết in 3D – Moto-Chan

Đây là các chi tiết của mô hình (tỉ lệ 1:10) làm bằng in 3D thay cho cắt mica, ống nhôm và que inox. Chỉ còn đế (Formex/MDF) và kính mica trong là cắt tay. Kích thước lấy theo bản vẽ BV-04, BV-05, BV-06, BV-07 và `tools/ban-ve/geom.py`.

**Phần in 3D này chưa in thử lần nào.** Các khe lắp ghép lấy theo số đo chuẩn của linh kiện. Nên in thử 1 hộp camera và 1 tủ barie, lắp linh kiện thật vào, sửa nếu cần rồi mới in đủ bộ.

## File để gửi tiệm in

Thư mục `stl/`. Xem trước hình từng chi tiết ở thư mục `xem/`.

| File | SL | Kích thước (mm) | Màu gợi ý | Đặt trên bàn in |
| --- | --- | --- | --- | --- |
| `camera_chan_cot.stl` | 2 | 64 × 44 × 58 | xám | đứng, đế xuống bàn; cần support cho tay đỡ và khay đèn |
| `camera_hop.stl` | 2 | 36 × 32 × 50 | trắng | đứng, đáy xuống bàn |
| `camera_mai.stl` | 2 | 40 × 36 × 5 | teal hoặc xám | úp mặt 40 × 36 xuống bàn |
| `tu_barie.stl` | 2 | 50 × 60 × 100 | vàng | đứng, đáy xuống bàn |
| `tu_barie_nap.stl` | 2 | 54 × 64 × 8 | vàng | mặt 54 × 64 xuống bàn |
| `can_barie.stl` | 2 | 184 × 13 × 4 | trắng, độ đặc 15 % | nằm |
| `cot_do_can.stl` | 2 | 8 × 10 × 80 | trắng hoặc xám | **lật ngược, ngàm xuống bàn**, in kèm brim 5 mm (đứng trên đầu chốt Ø4,8 sẽ đổ) |
| `chot_than.stl` | 1 | 98 × 108 × 98 | xám | đứng, đế xuống bàn |
| `chot_vach_sau.stl` | 1 | 90 × 92 × 3 | xám | nằm |
| `chot_khung_kinh.stl` | 1 | 116 × 100 × 101 | xám | đứng, khung dưới xuống bàn, không cần support; 4 trụ 4 × 4 cao 97 đứng tự do nên in chậm phần trên |
| `chot_mai.stl` | 1 | 108 × 118 × 22 | teal | giữ nguyên chiều, mặt dưới mái xuống bàn |
| `xe_may_trai.stl`, `xe_may_phai.stl` | 1 + 1 | xe 186 × 60 × 108 | màu tuỳ ý | nằm, mặt cắt xuống bàn, không cần support |
| `xe_bien_so.stl` | 4 | 44 × 30 × 1,6 | trắng | nằm |

**Cài đặt đề nghị:** PLA, lớp 0,2 mm, độ đặc 20–30 %, tường 3 vòng.

Phần mô hình (19 chi tiết) nặng khoảng 670 g nếu in đặc 100 %, in 20–30 % thì còn khoảng 300 g. Xe mẫu thêm khoảng 360 g đặc, in 15 % thì khoảng 100 g. Thuê tiệm in tính theo gam (thường 1.500–3.000 đ/g), nên **thuê in cả bộ khoảng 450–900 nghìn, đắt hơn số mica và nhôm được bỏ (khoảng 225 nghìn)**. Bù lại không phải cắt, khoan, căn góc bằng tay. Nếu có máy in sẵn thì chỉ tốn khoảng 1/3 cuộn nhựa.

Muốn tiết kiệm thì in phần khó cắt (cụm camera, tủ barie, cột đỡ cần, khung kính chốt) và cắt mica phần phẳng (vách sau chốt, mái chốt) theo rập như cũ.

Mỗi bộ (camera, tủ barie, cột đỡ) gồm 2 cái **giống hệt nhau**. Bộ ở làn ra đặt xoay 180° so với bộ ở làn vào.

## Chi tiết in thay cho món nào trong bảng mua sắm

| In 3D | Thay cho |
| --- | --- |
| Cụm camera: chân cột, hộp, mái | Ống nhôm Ø12, mica trắng + xám 2 mm (hộp camera), đoạn nhôm hộp 4 × 4 làm tay đỡ đèn |
| Tủ barie + nắp | Mica vàng 3 mm, đế tủ |
| Cột đỡ đầu cần | Que inox Ø5 + ngàm |
| Thân chốt, vách sau, khung kính (liền 4 trụ góc, 2 quầy), mái liền biển tên | Mica xám 3 mm, nhôm hộp 4 × 4 làm trụ chốt |
| Cần barie | Mica trắng 4 mm |

Trong bảng mua sắm, các dòng mica xám, mica vàng, mica trắng 4 mm, mica hộp camera, ống nhôm, nhôm hộp và que inox đã đặt số lượng 0 (giữ dòng để đối chiếu). Có thêm dòng "In 3D chi tiết mô hình".

**Vẫn làm bằng vật liệu cũ:**
- **Đế 560 × 450:** lớn hơn bàn in.
- **Kính mica trong 2 mm** (1 tấm A4 là đủ):
  - kính chốt trước và sau: 2 tấm **85,5 × 97,5**;
  - kính chốt 2 bên: 4 tấm **25,5 × 97,5**, chừa cửa đưa thẻ rộng 36 ở giữa mỗi bên;
  - cửa sổ hộp camera: 2 tấm **32,7 × 46**.
- **Chữ biển tên và sọc cần barie:** decal dán.

## Lắp ráp

### Cụm camera

1. Đế cột tròn Ø24 có **một cạnh phẳng**. Áp cạnh phẳng vào **mép đảo** phía làn rồi dán. Cạnh phẳng này cách tâm cột 10 mm, đúng vị trí K1 (330; 73) trên BV-02. Khi áp đúng, camera tự quay 35,8° về phía biển số, không phải căn bằng thước góc nữa. Camera làn ra áp vào mép đảo phía làn ra, tức đặt xoay 180°.
2. Luồn dây từ dưới đảo lên qua lỗ Ø7 trong cột, rồi qua lỗ Ø4 ở khối nối.
3. Đấu dây cho ESP32-CAM (xem lưu ý dưới), rồi thả bo đứng vào hộp, mặt có camera hướng ra cửa sổ: mép dưới bo vào rãnh trên sàn, mặt trước bo tì vào 2 gân trước. Chặn phía sau bo bằng 2 chấm keo nến (không làm gân sau vì sẽ chạm hàng chân header). Trượt tấm mica trong 32,7 × 46 vào rãnh phía trước.
4. Úp hốc 9 × 9 ở đáy hộp vào khối nối. Mặt vát 15° làm camera chúc xuống. Dán bằng keo 502 hoặc keo nến.
5. Đậy mái: chốt dưới mái cắm vào miệng hộp, không cần dán để còn mở ra được.
6. Đèn chiếu biển số là **1 đoạn LED dây 2835 5 V**, loại 120 bóng/m, cắt 50 mm (6 bóng, khoảng 100 mA). Dán đoạn LED vào giữa khay ở cuối tay đỡ bằng băng keo 2 mặt có sẵn sau dải LED (khe khay cao 13,4, dải rộng 8 nên còn dư). Dây đèn đi vào cột qua lỗ Ø3,5 ngay dưới tay đỡ.

Khi ghép thử trên máy, tâm ống kính cao khoảng 98 mm so với mặt đường (BV-07: 97), cách tâm biển khoảng 134 mm; biển nằm lệch trục camera khoảng 2,4°, gần giữa ảnh. Ở 13–15 cm phải vặn nhẹ ống kính OV2640 để lấy nét gần.

**Lưu ý khi đấu dây ESP32-CAM:**
- Phía trước bo còn khoảng 9 mm tới tấm mica cho cụm camera nhô ra. Phía sau bo còn khoảng 15 mm: đủ cho 2 hàng chân header (nhô khoảng 8,5 mm), tụ 470 µF nằm ngang và S8050 + điện trở của đèn.
- Không đủ chỗ cho đầu Dupont cái thẳng (dài 14 mm). Dùng **đầu Dupont cái cong 90°** cắm vào chân 5V, GND: vẫn rút ra được để gắn đế nạp ESP32-CAM-MB, vì firmware camera không có nạp qua Wi-Fi. Hàn chết dây vào chân thì mỗi lần nạp lại phải tháo mối hàn.
- Dây lên cột: 4 sợi (5V, GND camera; 2 dây đèn) chui qua lỗ Ø4 ở khối nối. Dùng **dây 26 AWG** (bọc ngoài khoảng 1 mm); dây 22 AWG thì 4 sợi không lọt Ø4.
- Đèn chiếu biển được firmware bật suốt qua GPIO13 → điện trở 1 kΩ → S8050 (trước 13/12/2026 firmware không điều khiển chân này nên đèn không sáng). Dòng gốc khoảng 2,6 mA, đủ cho S8050 mở hết với đoạn LED khoảng 100 mA. Đừng thay bằng đèn USB nhiều bóng (khoảng 500 mA): S8050 không mở hết, đèn yếu và transistor nóng.

### Tủ barie

1. Đưa servo SG90 từ trong tủ ra qua lỗ khoét 13,2 × 24 ở vách sau (vách C4, phía có lỗ chữ nhật đứng). Lỗ tai là rãnh đứng dài 1,5 để vừa servo mỗi hãng (khoảng cách 2 lỗ tai 27,5–28). Tai servo áp vào mặt trong vách, bắt 2 vít M2 × 8 + đai ốc.
2. Cảm biến IR an toàn dán ở mặt trong vách phía làn, LED thò ra khe 15 × 7.
3. Dây xuống đế qua lỗ Ø12 ở đáy tủ.
4. Nắp đậy bằng chốt, mở ra được để bảo trì servo.

Tủ in liền đế nên **cao đúng 100 mm**, bằng tổng đế 6 mm + vỏ 94 mm trên BV-06. Trục servo vẫn cao 70 mm so với mặt đảo.

### Cần barie

In nằm, độ đặc 15 %, nặng khoảng 3–4 g, nhẹ hơn cần mica 7 g. Đầu cần thòng xuống 5 mm: khi cần đóng, đầu này nằm trong rãnh ngàm của cột đỡ (đáy rãnh cao 76, đúng mép dưới đầu cần), nên cần không lệch ngang. Lỗ Ø5 ở đầu ôm trục servo; 2 lỗ Ø1,5 để bắt vít tay servo (tay thẳng đi kèm SG90). Đặt servo về 0° rồi mới bắt cần nằm ngang. 8 rãnh nông trên mặt cần là chỗ dán 8 sọc decal cam 10 × 8.

### Cột đỡ đầu cần

Xoay cột cho rãnh ngàm chạy dọc theo cần barie.

Cắm chốt Ø4,8 vào lỗ Ø5 sâu 8 trên vỉa hè (rập tờ 10), dán keo. Rãnh ngàm rộng 5 mm hướng theo chiều cần barie.

### Thân chốt

Chốt in thành 4 phần: thân dưới, vách sau, khung kính và mái.

1. Thân dưới gồm đế, vách trước và 2 vách bên, in liền. Lỗ còi Ø6, 2 lỗ LED Ø5, 2 khe IR 15 × 7 và lỗ dây Ø16 ở sàn đều có sẵn. Bên trong có sẵn gá cho linh kiện:
   - **RC522:** 2 ray đứng và 1 gờ đáy ở mỗi vách bên. Trượt bo 60 × 40 từ trên xuống là bo nằm đúng tâm cao 68 (BV-04). Nhựa dày 3 mm không cản sóng 13,56 MHz, giống mica.
   - **WS2812 bo tròn Ø10:** 4 chốt nhỏ quanh lỗ LED (hở 0,6 quanh bo) giữ bo đúng tâm, dán thêm 1 giọt keo nến. Bo mua về Ø12 thì cắt bớt 2 chốt.
   - **Còi:** vòng định vị Ø13 quanh lỗ còi ở vách trước. Đặt module còi (34 × 13) **dựng đứng**: nằm ngang thì đầu bo chạm vách bên.
   - **IR xe tới (FC-51):** bệ kê cao 3 ở sàn sát mỗi vách bên, đặt cảm biến lên là LED nằm đúng khe.
3. Vách sau bắt 4 vít **M3 tự ren** vào 4 ke có sẵn lỗ mồi Ø2,6 (chân ke vát 45° để in không cần support). Mua thêm 4 vít M3 × 8 đầu tự ren, hoặc dùng vít M3 × 8 thường vặn thẳng vào nhựa.
4. **Khung kính** đặt lên miệng thân dưới, mép ngoài khung trùng mép ngoài vách. Khung liền 4 trụ góc và 2 quầy.
5. Cắm 6 tấm kính vào rãnh sâu 2 trên khung, rồi úp **mái** xuống: 4 hốc ở mặt dưới mái ôm đầu 4 trụ, rãnh mái kẹp mép trên kính. Mái có viền cao 16 làm biển tên, dán decal chữ "Moto-Chan".
6. Dán khung vào thân dưới bằng keo 502. Mái chỉ cần đặt lên, mở ra được khi cần sửa bên trong.

## Xe máy mẫu

Xe chỉ là vài khối dáng xe tay ga (thân, yên, sàn, yếm, tay lái, 2 bánh), dài 186, rộng 60, cao 108. Thứ quan trọng là **biển số to, dễ đọc**.

- **Biển trống 44 × 30 mm**, gấp đôi biển 1:10 mỗi chiều, có viền nổi, **không in số**. In 4 biển trắng, dán decal biển số in giấy vào lòng biển rồi đặt vào hốc ở đuôi xe. Thay biển để thử ca đánh tráo (thẻ đúng, biển sai).
- **Decal biển số in sẵn:** [`bien-so-dan-xe-A4.pdf`](bien-so-dan-xe-A4.pdf), 1 tờ A4 có 28 biển cỡ 42,5 × 28,5 (vừa lòng biển), trang 2 là danh sách để ghi kết quả thử. In tỉ lệ 100 %, đo thước 50 mm trên tờ rồi mới cắt. In laser trên giấy decal mờ để không loá.
  - Biển là số ngẫu nhiên, không phải biển xe thật. Mọi biển khác nhau ít nhất 3 ký tự, vì máy chủ cho lệch 1 ký tự khi so biển lúc ra; lấy 2 biển bất kỳ là thử được ca đánh tráo.
  - Chữ Arial Bold cao 9 mm, chừa 2,5 mm tới viền. Thử trên ảnh giả lập đúng góc camera (`python tools/in-3d/thu_bien_so.py`): đọc đúng 28/28 ở cả 4 lượt ngẫu nhiên. Chữ to 10,2 mm sát viền thì số 5 đầu biển hay bị đọc thành 9 (21/28), nên đừng phóng chữ to hơn. Chưa thử trên camera thật.
  - Sinh lại hoặc đổi biển: sửa `bien_so.py` (SEED, N) rồi chạy `python tools/in-3d/bien_so.py`.
- **Vì sao 44 × 30:** camera nhìn xéo 35,8° nên biển trông hẹp lại khoảng 0,81 lần. Biển hơi bè thì qua camera trông có tỉ lệ khoảng 1,2, nằm trong khoảng 1,05–2,0 mà `server/nhan_dang.py` lọc vùng biển. Ước tính trong ảnh SVGA 800 × 600, biển rộng khoảng **207 × 168 px, chiếm khoảng 7 % khung** (biển 22 × 16 cũ chỉ khoảng 100 × 90 px, 2 %). Con số dựa trên góc ngang ống kính OV2640 thường khoảng 52°, chưa chụp thật.
- **Tâm biển cao 58**, đúng điểm camera đang ngắm (BV-07), nên không phải chỉnh camera.
- **In:** xe chia 2 nửa trái và phải, úp mặt cắt xuống bàn nên không cần support. Hai lỗ Ø1,8 trên mặt cắt: cắm 2 đoạn sợi nhựa 1,75 dài khoảng 6 mm cho 2 nửa ghép đúng, rồi dán keo 502. Bánh xe in liền thân, không quay; đẩy xe trượt trên mặt đường.
- **Ghép thử cả 2 làn trên máy** (`python tools/in-3d/in3d.py lan_vao lan_ra`, ảnh `xem/lan_vao_lap_rap.png`). Làn ra là làn vào quay 180°, riêng chốt giữ đúng chỗ (tâm 290; 215, lệch 10 so với tâm đế). Xe đứng ở chỗ quẹt thẻ, biển làn vào tại (415; 191):
  - xe không chạm chốt, kính, tủ, cần đang đóng, cột đỡ hay cột camera;
  - tia từ ống kính tới 4 góc và tâm biển đều thông, khoảng cách khoảng 134 mm; kết quả 2 làn như nhau;
  - tia IR xe tới (chốt) và IR an toàn (tủ) đều gặp xe ở khoảng 75 mm. FC-51 chỉnh được tầm 2–30 cm nên đủ, nhưng phải vặn biến trở thử với màu nhựa thật;
  - lúc xe dừng chờ, đầu xe đã che tia IR an toàn. Firmware vẫn đúng: tia bị che thì chuyển sang "xe đang qua", chờ tia thông rồi mới hạ cần.

## Sửa và xuất lại

```
pip install manifold3d trimesh matplotlib
python tools/in-3d/in3d.py                 # xuất tất cả
python tools/in-3d/in3d.py tu_barie        # chỉ một chi tiết
python tools/in-3d/in3d.py lap_rap         # chỉ ghép thử cụm camera và chốt
python tools/in-3d/in3d.py lan_vao lan_ra  # ghép thử 2 làn với xe mẫu, kiểm va chạm, tầm nhìn camera, tia IR
```

Script in ra kích thước, khối lượng ước tính và kết quả kiểm tra chồng lấn khi ghép thử cụm camera và chốt (phải gần 0 mm³). Ảnh ghép thử ở `xem/camera_lap_rap.png` và `xem/chot_lap_rap.png`.

Đổi kích thước ở đây thì sửa luôn bản vẽ tương ứng trong `tools/ban-ve/` cho khớp.

## Kiểm tra trước khi in (13/12/2026)

Đã ghép thử trên máy và đối chiếu với thông số chuẩn của linh kiện (bảng trên BV-10):

| Chỗ lắp | Linh kiện (chuẩn) | Khe / gá in | Hở |
| --- | --- | --- | --- |
| Lỗ khoét servo tủ barie | SG90 22,6–23,1 × 12–12,5 | 24 × 13,2 | ≥ 0,35 mỗi bên |
| Lỗ tai servo | cách 27,5–28, vít M2 | rãnh Ø2,4 dài 1,5 | vừa cả 2 cỡ |
| Gá RC522 (2 ray + gờ) | 59,9 × 39,7 | 60,8 giữa 2 ray | 0,45 mỗi bên |
| Bệ FC-51 | 31,3 × 14,2 | bệ 31 × 14, khe 15 × 7 | LED cao ≈ 12,6, giữa khe |
| Chốt giữ WS2812 | bo Ø10 | vòng chốt trong Ø11,2 | 0,6 |
| Vòng còi | Ø12 | Ø13 | 0,5 |
| Bo ESP32-CAM | 27 × 40,5 × 4,5 | 2 gân trước ăn 2 mm mỗi bên, rãnh sàn 27,6 × 2 | trước bo ≈ 9, sau bo ≈ 15 |
| Nắp tủ | lòng 44 × 54 | chốt 43,4 × 53,4 | 0,3 |
| Biển số | lòng biển 42,8 × 28,8 | decal 42,5 × 28,5 | 0,15 |

Đã sửa trong lần rà này: hộp camera (bo trước chỉ ăn gân 0,5 mm và gân sau chạm chân header; nay đổi cách giữ bo, hộp 36 × 32), nới lỗ servo, lỗ tai, chốt WS2812, vòng còi, nắp tủ; vát chân ke thân chốt; đổi hướng in cột đỡ cần; firmware camera bật đèn chiếu biển qua GPIO13.

## Chưa kiểm được

- **Chưa in thử:** dung sai khe lắp ghép tuỳ máy in, có thể phải nới 0,2–0,3 mm.
- **Vị trí ống kính trong hộp camera:** datasheet chỉ ghi bo dày 4,5 mm, không ghi ống kính nhô bao nhiêu. Khe giữ bo đặt sao cho mặt trước bo cách tấm mica khoảng 9 mm, chừa chỗ cho cụm camera OV2640 nhô ra. Số này ước theo ESP32-CAM AI-Thinker thông thường, phải thử với con thật.
- **Kích thước gá linh kiện:** gá RC522 theo bo 60 × 40 dày 1,6; bệ FC-51 theo bo 31 × 14. Bo mua về lệch thì sửa số trong `in3d.py`.
- **Mái chốt in đặc khá nặng** (khoảng 120 g nếu 100 %). In 20 % thì khoảng 40 g, khung kính vẫn đỡ được, nhưng chưa thử.
- **Bản vẽ BV-04 đến BV-07 và rập vẫn vẽ theo phương án mica**, chưa vẽ lại theo chi tiết in.
- **Lỗ servo và lỗ tai:** theo kích thước chuẩn SG90. Hàng mỗi hãng lệch nhau khoảng 0,5 mm, cần thử servo thật trước khi in tủ thứ hai.
