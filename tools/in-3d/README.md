# Chi tiết in 3D – Moto-Chan

Đây là các chi tiết của mô hình (tỉ lệ 1:10) làm bằng in 3D thay cho cắt mica, ống nhôm và que inox. Chỉ còn đế (Formex/MDF) và kính mica trong là cắt tay. Kích thước lấy theo bản vẽ BV-04, BV-05, BV-06, BV-07 và `tools/ban-ve/geom.py`.

**Phần in 3D này chưa in thử lần nào.** Các khe lắp ghép lấy theo số đo chuẩn của linh kiện. Nên in thử 1 hộp camera và 1 tủ barie, lắp linh kiện thật vào, sửa nếu cần rồi mới in đủ bộ.

## File để gửi tiệm in

Thư mục `stl/`. Xem trước hình từng chi tiết ở thư mục `xem/`.

| File | SL | Kích thước (mm) | Màu gợi ý | Đặt trên bàn in |
| --- | --- | --- | --- | --- |
| `camera_chan_cot.stl` | 2 | 64 × 44 × 58 | xám | đứng, đế xuống bàn; cần support cho tay đỡ và khay đèn |
| `camera_hop.stl` | 2 | 34 × 28 × 50 | trắng | đứng, đáy xuống bàn |
| `camera_mai.stl` | 2 | 40 × 38 × 5 | teal hoặc xám | úp mặt 40 × 38 xuống bàn |
| `tu_barie.stl` | 2 | 50 × 60 × 100 | vàng | đứng, đáy xuống bàn |
| `tu_barie_nap.stl` | 2 | 54 × 64 × 8 | vàng | mặt 54 × 64 xuống bàn |
| `can_barie.stl` | 2 | 184 × 13 × 4 | trắng, độ đặc 15 % | nằm |
| `cot_do_can.stl` | 2 | 8 × 10 × 80 | trắng hoặc xám | đứng, chốt xuống dưới, in kèm brim |
| `chot_than.stl` | 1 | 98 × 108 × 98 | xám | đứng, đế xuống bàn |
| `chot_vach_sau.stl` | 1 | 90 × 92 × 3 | xám | nằm |
| `chot_khung_kinh.stl` | 1 | 116 × 100 × 104 | xám | đứng, khung dưới xuống bàn; cần support dưới 2 quầy |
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
  - cửa sổ hộp camera: 2 tấm **31,5 × 46**.
- **Chữ biển tên và sọc cần barie:** decal dán.

## Lắp ráp

### Cụm camera

1. Đế cột tròn Ø24 có **một cạnh phẳng**. Áp cạnh phẳng vào **mép đảo** phía làn rồi dán. Cạnh phẳng này cách tâm cột 10 mm, đúng vị trí K1 (330; 73) trên BV-02. Khi áp đúng, camera tự quay 35,8° về phía biển số, không phải căn bằng thước góc nữa. Camera làn ra áp vào mép đảo phía làn ra, tức đặt xoay 180°.
2. Luồn dây từ dưới đảo lên qua lỗ Ø7 trong cột, rồi qua lỗ Ø4 ở khối nối.
3. Cắm ESP32-CAM đứng vào khe giữa 2 cặp gân trong hộp, mặt có camera hướng ra cửa sổ. Trượt tấm mica trong 31,5 × 46 vào rãnh phía trước.
4. Úp hốc 9 × 9 ở đáy hộp vào khối nối. Mặt vát 15° làm camera chúc xuống. Dán bằng keo 502 hoặc keo nến.
5. Đậy mái: chốt dưới mái cắm vào miệng hộp, không cần dán để còn mở ra được.
6. Đèn chiếu biển số (thanh LED USB hoặc đoạn LED dây) dán vào khay ở cuối tay đỡ. Dây đèn đi vào cột qua lỗ Ø3,5 ngay dưới tay đỡ.

Khi ghép thử trên máy, tâm ống kính cao khoảng 97 mm so với mặt đường, khớp với BV-07.

**Lưu ý khi đấu dây ESP32-CAM:** trong hộp chỉ có khoảng 13 mm phía sau bo, không đủ chỗ cho đầu cắm Dupont dài 14 mm. Hàn dây thẳng vào 2 chân 5V và GND, hoặc dùng đầu Dupont cong 90°.

### Tủ barie

1. Đưa servo SG90 từ trong tủ ra qua lỗ khoét ở vách sau (vách C4, phía có lỗ chữ nhật đứng). Tai servo áp vào mặt trong vách, bắt 2 vít M2 × 8 + đai ốc.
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
   - **WS2812 bo tròn Ø10:** 4 chốt nhỏ quanh lỗ LED giữ bo đúng tâm, dán thêm 1 giọt keo nến.
   - **Còi:** vòng định vị Ø12 quanh lỗ còi ở vách trước.
   - **IR xe tới (FC-51):** bệ kê cao 3 ở sàn sát mỗi vách bên, đặt cảm biến lên là LED nằm đúng khe.
3. Vách sau bắt 4 vít **M3 tự ren** vào 4 ke có sẵn lỗ mồi Ø2,6. Mua thêm 4 vít M3 × 8 đầu tự ren, hoặc dùng vít M3 × 8 thường vặn thẳng vào nhựa.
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
- **Ghép thử cả làn vào trên máy** (`python tools/in-3d/in3d.py lan_vao`, ảnh `xem/lan_vao_lap_rap.png`). Xe đứng ở chỗ quẹt thẻ, biển tại (415; 191):
  - xe không chạm chốt, kính, tủ, cần đang đóng, cột đỡ hay cột camera;
  - tia từ ống kính tới 4 góc và tâm biển đều thông, khoảng cách khoảng 141–145 mm;
  - tia IR xe tới (chốt) và IR an toàn (tủ) đều gặp xe ở khoảng 75 mm. FC-51 chỉnh được tầm 2–30 cm nên đủ, nhưng phải vặn biến trở thử với màu nhựa thật;
  - lúc xe dừng chờ, đầu xe đã che tia IR an toàn. Firmware vẫn đúng: tia bị che thì chuyển sang "xe đang qua", chờ tia thông rồi mới hạ cần.

## Sửa và xuất lại

```
pip install manifold3d trimesh matplotlib
python tools/in-3d/in3d.py                 # xuất tất cả
python tools/in-3d/in3d.py tu_barie        # chỉ một chi tiết
python tools/in-3d/in3d.py lap_rap         # chỉ ghép thử cụm camera và chốt
python tools/in-3d/in3d.py lan_vao         # ghép thử cả làn vào với xe mẫu, kiểm va chạm, tầm nhìn camera, tia IR
```

Script in ra kích thước, khối lượng ước tính và kết quả kiểm tra chồng lấn khi ghép thử cụm camera và chốt (phải gần 0 mm³). Ảnh ghép thử ở `xem/camera_lap_rap.png` và `xem/chot_lap_rap.png`.

Đổi kích thước ở đây thì sửa luôn bản vẽ tương ứng trong `tools/ban-ve/` cho khớp.

## Chưa kiểm được

- **Chưa in thử:** dung sai khe lắp ghép tuỳ máy in, có thể phải nới 0,2–0,3 mm.
- **Vị trí ống kính trong hộp camera:** khe giữ bo đặt sao cho mặt trước bo cách cửa sổ khoảng 9 mm, chừa chỗ cho cụm camera OV2640 nhô ra. Số này ước theo ESP32-CAM AI-Thinker thông thường, phải thử với con thật.
- **Kích thước gá linh kiện:** gá RC522 theo bo 60 × 40 dày 1,6; bệ FC-51 theo bo 31 × 14. Bo mua về lệch thì sửa số trong `in3d.py`.
- **Mái chốt in đặc khá nặng** (khoảng 120 g nếu 100 %). In 20 % thì khoảng 40 g, khung kính vẫn đỡ được, nhưng chưa thử.
- **Bản vẽ BV-04 đến BV-07 và rập vẫn vẽ theo phương án mica**, chưa vẽ lại theo chi tiết in.
- **Lỗ servo và lỗ tai:** theo kích thước chuẩn SG90. Hàng mỗi hãng lệch nhau khoảng 0,5 mm, cần thử servo thật trước khi in tủ thứ hai.
