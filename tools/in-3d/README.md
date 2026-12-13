# Chi tiết in 3D – Moto-Chan

Đây là các chi tiết của mô hình (tỉ lệ 1:10) làm bằng in 3D thay cho cắt mica và ống nhôm. Kích thước lấy theo bản vẽ BV-04, BV-06, BV-07 và `tools/ban-ve/geom.py`.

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
| `cot_do_can.stl` | 2 | 8 × 10 × 80 | trắng hoặc xám | đứng, chốt xuống dưới, in kèm brim |
| `chot_than.stl` | 1 | 116 × 108 × 102 | xám | đứng, đế xuống bàn; cần support dưới 2 quầy |
| `chot_vach_sau.stl` | 1 | 90 × 92 × 3 | xám | nằm |

**Cài đặt đề nghị:** PLA, lớp 0,2 mm, độ đặc 20–30 %, tường 3 vòng.

Cả bộ nặng khoảng 500 g nếu in đặc 100 %. In 20–30 % thì còn khoảng 250–300 g.

Mỗi bộ (camera, tủ barie, cột đỡ) gồm 2 cái **giống hệt nhau**. Bộ ở làn ra đặt xoay 180° so với bộ ở làn vào.

## Chi tiết in thay cho món nào trong bảng mua sắm

| In 3D | Thay cho |
| --- | --- |
| Cụm camera: chân cột, hộp, mái | Ống nhôm Ø12, mica trắng + xám 2 mm (hộp camera), đoạn nhôm hộp 4 × 4 làm tay đỡ đèn |
| Tủ barie + nắp | Mica vàng 3 mm, đế tủ |
| Cột đỡ đầu cần | Que inox Ø5 + ngàm |
| Thân chốt + vách sau | Phần mica xám 3 mm làm vách dưới chốt, quầy, đế chốt |

**Vẫn làm bằng vật liệu cũ:**
- **Đế 560 × 450:** lớn hơn bàn in.
- **Kính chốt:** mica trong 2 mm.
- **4 trụ góc chốt:** nhôm hộp 4 × 4.
- **Mái và biển tên chốt.**
- **Cần barie:** mica trắng 4 mm, cần nhẹ để servo SG90 kéo nổi.
- **Tấm mica trong 2 mm ở cửa sổ hộp camera:** cắt cỡ **31,5 × 46 mm**.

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

### Cột đỡ đầu cần

Cắm chốt Ø4,8 vào lỗ Ø5 sâu 8 trên vỉa hè (rập tờ 10), dán keo. Rãnh ngàm rộng 5 mm hướng theo chiều cần barie.

### Thân chốt

1. Thân gồm đế, vách trước, 2 vách bên và 2 quầy, in liền một khối. Lỗ còi Ø6, 2 lỗ LED Ø5, 2 khe IR 15 × 7 và lỗ dây Ø16 ở sàn đều có sẵn.
2. RC522 dán mặt trong vách bên, tâm cao 68 mm (BV-04). Nhựa in dày 3 mm không cản sóng 13,56 MHz, giống mica.
3. Vách sau bắt 4 vít **M3 tự ren** vào 4 ke có sẵn lỗ mồi Ø2,6. Mua thêm 4 vít M3 × 8 đầu tự ren, hoặc dùng vít M3 × 8 thường vặn thẳng vào nhựa.
4. Phần kính và trụ nhôm phía trên dựng trên mép vách ở độ cao 98 mm như cũ.

## Sửa và xuất lại

```
pip install manifold3d trimesh matplotlib
python tools/in-3d/in3d.py                 # xuất tất cả
python tools/in-3d/in3d.py tu_barie        # chỉ một chi tiết
python tools/in-3d/in3d.py lap_rap         # chỉ ghép thử cụm camera
```

Script in ra kích thước, khối lượng ước tính và kết quả kiểm tra chồng lấn của cụm camera (phải là 0 mm³).

Đổi kích thước ở đây thì sửa luôn bản vẽ tương ứng trong `tools/ban-ve/` cho khớp.

## Chưa kiểm được

- **Chưa in thử:** dung sai khe lắp ghép tuỳ máy in, có thể phải nới 0,2–0,3 mm.
- **Vị trí ống kính trong hộp camera:** khe giữ bo đặt sao cho mặt trước bo cách cửa sổ khoảng 9 mm, chừa chỗ cho cụm camera OV2640 nhô ra. Số này ước theo ESP32-CAM AI-Thinker thông thường, phải thử với con thật.
- **Lỗ servo và lỗ tai:** theo kích thước chuẩn SG90. Hàng mỗi hãng lệch nhau khoảng 0,5 mm, cần thử servo thật trước khi in tủ thứ hai.
