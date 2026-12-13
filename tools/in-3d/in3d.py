# Dựng các chi tiết in 3D của mô hình Moto-Chan (tỉ lệ 1:10, đơn vị mm) và xuất STL.
# Chạy:  python tools/in-3d/in3d.py        → tools/in-3d/stl/*.stl  và ảnh xem trước tools/in-3d/xem/*.png
# Cần:   pip install manifold3d trimesh matplotlib
#
# Kích thước lấy theo bản vẽ (tools/ban-ve/geom.py, BV-04, BV-06, BV-07). Gốc toạ độ mỗi chi tiết ở
# chính giữa đáy, Z = 0 là mặt đảo / mặt vỉa hè nơi chi tiết đứng. Chi tiết nào sửa ở đây thì xem lại
# bản vẽ tương ứng cho khớp.
import math, os, sys
import numpy as np
import trimesh
from manifold3d import Manifold

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'stl'); VIEW = os.path.join(HERE, 'xem')
SEG = 96          # số cạnh của hình tròn

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl(cx, cy, r, z0, z1):
    return Manifold.cylinder(z1 - z0, r, r, SEG).translate([cx, cy, z0])

def cyl_y(cx, cz, r, y0, y1):          # trụ nằm dọc trục Y
    return Manifold.cylinder(y1 - y0, r, r, SEG).rotate([-90, 0, 0]).translate([cx, y0, cz])

def union(*ms):
    out = ms[0]
    for m in ms[1:]: out = out + m
    return out

# =====================================================================================
# 1. CỤM CỘT CAMERA (BV-07) – in 2 bộ giống hệt; bộ làn ra đặt xoay 180°.
#    Toạ độ chi tiết trùng toạ độ bãi của camera làn VÀO: +X là phía làn (mép đảo X = 340 cách tâm 10),
#    +Y là phía bãi. Trục ống kính nhìn về biển số: lệch 35,8° từ +Y sang +X, chúc 15°.
# =====================================================================================
YAW = math.degrees(math.atan2(85, 118))      # 35,8°
TILT = 15.0
POLE_TOP = 50.0      # đỉnh cột so với mặt đảo (đế 3 + ống 47)
BLOCK_TOP = 57.0     # tâm mặt vát của khối nối

def chan_cot():
    """Đế + cột Ø12 + khối nối vát 15° + tay đỡ đèn + khay đèn, in liền một khối."""
    # đế tròn Ø24 cắt phẳng ở X = +10: áp mặt phẳng này vào mép đảo là đúng vị trí và đúng hướng
    base = cyl(0, 0, 12, 0, 3) - box(10, 20, -20, 20, -1, 5)
    pole = cyl(0, 0, 6, 3, POLE_TOP)
    # khối nối 8 × 8, cạnh thẳng hàng với trục camera, mặt trên vát 15° hạ về phía trước
    blk = box(-4, 4, -4, 4, POLE_TOP - 1, BLOCK_TOP + 4)
    cutter = box(-50, 50, -50, 50, 0, 50).rotate([-TILT, 0, 0]).translate([0, 0, BLOCK_TOP])
    blk = (blk - cutter).rotate([0, 0, -YAW])
    # tay đỡ đèn 4 × 4 lùi về phía đường 30, tâm cao 44 (như BV-07)
    arm = box(-2, 2, -30, -4, 42, 46)
    # khay đèn: tấm lưng 64 × 16 + 2 gờ, khe cao 13,4 nhận đoạn LED dây 2835 bản 8, dài 50 (hoặc thanh đèn 60 × 13)
    tray = union(box(-32, 32, -32, -30, 36, 52),
                 box(-32, 32, -30, -26, 36, 37.3),
                 box(-32, 32, -30, -26, 50.7, 52))
    part = union(base, pole, blk, arm, tray)
    # lỗ luồn dây: Ø7 trong cột, Ø4 qua khối nối; lỗ Ø3,5 ở chân tay đỡ cho dây đèn chui vào cột
    part = part - cyl(0, 0, 3.5, -1, POLE_TOP - 1) - cyl(0, 0, 2, POLE_TOP - 2, BLOCK_TOP + 6)
    part = part - cyl_y(0, 39.5, 1.75, -8, 0)
    return part

# Hộp camera: ngoài 34 × 28 × 50 như BV-07. Toạ độ riêng: +Y là mặt trước (cửa sổ), Z = 0 là đáy hộp.
HB = dict(W=36, D=32, H=50, wall=2, floor=3)
# Hộp: mặt trước Y = +17 (cửa sổ), mặt sau Y = −15. Lòng X ±16, Y −13 … 15,5. Gốc (0, 0) là tâm khối nối.
# Bo ESP32-CAM (27 × 40,5, PCB dày ≈ 1–1,6) đứng trong rãnh Y 2,2 … 4,2, ngay trước lỗ dây Ø4 ở tâm đáy:
#   – phía trước bo còn ≈ 9 mm tới tấm mica (Y 13,3) cho cụm camera OV2640 nhô ra;
#   – phía sau bo còn ≈ 15 mm cho 2 hàng chân header (nhô ≈ 8,5), mối hàn dây 5V/GND và tụ 470 µF nằm ngang.
# Giữ bo: 2 gân TRƯỚC (bo tì vào, ăn 2 mm mỗi bên) và rãnh định vị dưới sàn. Không làm gân sau vì sẽ chạm hàng
# chân header; chặn phía sau bằng 2 chấm keo nến.

def hop_camera():
    W, D, H = HB['W'], HB['D'], HB['H']
    body = box(-W / 2, W / 2, -15, 17, 0, H)
    body = body - box(-16, 16, -13, 15.5, 3, H + 1)                 # lòng hộp, hở nắp
    body = body - box(-13, 13, 15, 18, 6, 46)                        # cửa sổ trước 26 × 40
    body = body - box(-16.6, 16.6, 13.3, 15.5, 3, H + 1)             # rãnh trượt tấm mica trong 2 mm (33 × 46)
    for s in (-1, 1):                                                # 2 gân trước: X 11,5 … 16
        x0, x1 = (11.5, 16) if s > 0 else (-16, -11.5)
        body = body + box(x0, x1, 4.2, 5.6, 3, 46)
    body = body - box(-13.8, 13.8, 2.2, 4.2, 2, 3.01)                # rãnh định vị mép dưới bo, sâu 1
    body = body - cyl(0, 0, 2, -1, 4)                                # lỗ dây Ø4 ở đáy, sau bo
    body = body - box(-4.5, 4.5, -4.5, 4.5, -1, 1.5)                 # hốc 9 × 9 ôm khối nối
    body = body - cyl_y(0, 6, 2, -16, -12)                           # lỗ Ø4 mặt sau (dự phòng)
    return body

def mai_camera():
    """Mái che 40 × 36 × 2 kiêm nắp, có chốt cắm vào lòng hộp. In úp mặt lớn xuống bàn."""
    plate = box(-20, 20, -17, 19, 0, 2)
    plug = box(-15.8, 15.8, -12.8, 13.1, 2, 5) - box(-12, 12, -9, 9, 2.5, 6)   # chốt rỗng cho nhẹ
    return plate + plug

# =====================================================================================
# 2. TỦ BARIE (BV-06) – in 2 cái giống hệt; tủ làn ra là tủ làn vào xoay 180°.
#    u (X): + về phía làn; w (Y): + về phía vách sau C4 (bắt servo); h (Z) từ mặt đảo.
# =====================================================================================
def tu_barie():
    body = box(-25, 25, -30, 30, 0, 100)
    body = body - box(-22, 22, -27, 27, 3, 101)                      # lòng tủ, vách 3, đáy 3, hở nắp
    body = body - cyl(0, 0, 6, -1, 4)                                # lỗ dây Ø12 ở đáy
    body = body - box(21, 26, 10.5, 25.5, 8.5, 15.5)                 # khe IR an toàn 15 × 7 ở vách phía làn C1
    # vách sau C4: khoét 12,8 × 23,4 cho SG90 và 2 lỗ tai Ø2,2 cách 27,5 (trục servo ở u = 12, h = 70)
    # lỗ khoét 13,2 × 24 (thân SG90 ≈ 12,2–12,5 × 22,8–23,1, chừa co ngót khi in); lỗ tai là rãnh Ø2,4 dài 1,5
    # theo chiều đứng vì khoảng cách 2 lỗ tai SG90 mỗi hãng lệch 27,5–28
    body = body - box(12 - 6.6, 12 + 6.6, 26, 31, 64.6 - 12, 64.6 + 12)
    for h in (50.85, 78.35):
        body = body - Manifold.batch_hull([cyl_y(12, h - 0.75, 1.2, 26, 31), cyl_y(12, h + 0.75, 1.2, 26, 31)])
    # bệ kê FC-51 (IR an toàn) cao 5,5 sát vách phía làn: LED của cảm biến nằm đúng khe
    body = body + box(-9, 22, 11, 25, 3, 8.5)
    return body

def nap_tu():
    return box(-27, 27, -32, 32, 0, 5) + box(-21.7, 21.7, -26.7, 26.7, 5, 8)

# =====================================================================================
# 3. CỘT ĐỠ ĐẦU CẦN (BV-06, CĐ) – thay que inox Ø5 + ngàm. Chốt Ø4,8 cắm vào lỗ Ø5 sâu 8 trên vỉa hè.
# =====================================================================================
def cot_do():
    pin = cyl(0, 0, 2.4, -7, 0.5)
    post = cyl(0, 0, 3.5, 0, 64.5)
    fork = box(-4, 4, -5, 5, 64, 73) - box(-5, 5, -2.5, 2.5, 68, 74)   # ngàm 8 × 10, rãnh rộng 5 sâu 5
    return union(pin, post, fork)

# =====================================================================================
# 4. CHỐT NHÂN VIÊN (BV-04, BV-05) – in 4 phần: thân dưới, vách sau, khung kính, mái + biển tên.
#    X dọc đường, +Y về phía bãi (vách sau), Z từ mặt đảo. Kính vẫn là mica trong 2 mm cắt rời.
# =====================================================================================
RC_Z = 68            # tâm RC522 trên vách bên
LED_Z = 94           # tâm lỗ LED WS2812
GLASS_Z0 = 100       # đáy tấm kính (đáy rãnh ở khung dưới)
ROOF_Z = 196         # mặt dưới mái

def chot_than():
    base = box(-49, 49, -54, 54, 0, 6)
    walls = box(-45, 45, -50, 47, 6, 98) - box(-42, 42, -47, 48, 6, 99)
    # ke bắt vách sau: 4 khối 6 × 6 ở góc sau, lỗ mồi Ø2,6 cho vít M3 tự ren
    # chân ke vát 45° xuống vách bên để in không cần support
    tabs = [Manifold.batch_hull([box(x0, x0 + 6, 41, 47, z - 3, z + 3),
                                 box(-42 if x0 < 0 else 41.5, -41.5 if x0 < 0 else 42, 41, 47, z - 9, z - 3)])
            for x0 in (-42, 36) for z in (11, 93)]
    parts = [base, walls] + tabs
    for s in (-1, 1):
        w = 42 * s                      # mặt trong vách bên
        inward = lambda d0, d1: (w - d1, w - d0) if s > 0 else (w + d0, w + d1)
        # gá RC522 60 × 40: 2 ray đứng + 1 gờ đáy cao 3, bo trượt từ trên xuống, tâm cao 68
        xa, xb = inward(0, 3)
        parts += [box(xa, xb, -32.4, -30.4, RC_Z - 22, RC_Z + 20), box(xa, xb, 30.4, 32.4, RC_Z - 22, RC_Z + 20),
                  box(xa, xb, -20, 20, RC_Z - 22.3, RC_Z - 20.3)]
        # 4 chốt Ø2 quanh lỗ LED giữ bo WS2812 Ø10 đúng tâm
        xa, xb = inward(0, 2)
        for a in (20, 160, 200, 340):          # tránh vượt mép trên vách (98)
            yy, zz = 6.6 * math.cos(math.radians(a)), LED_Z + 6.6 * math.sin(math.radians(a))   # hở 0,6 quanh bo Ø10
            parts.append(Manifold.cylinder(xb - xa, 1, 1, 32).rotate([0, 90, 0]).translate([xa, yy, zz]))
        # bệ kê FC-51 (IR xe tới) cao 3: LED của cảm biến nằm đúng khe 15 × 7
        xa, xb = inward(0, 31)
        parts.append(box(xa, xb, -7, 7, 6, 9))
    # vòng định vị còi Ø12 quanh lỗ Ø6 ở vách trước
    ring = Manifold.cylinder(2, 7.8, 7.8, SEG) - Manifold.cylinder(2, 6.5, 6.5, SEG)   # còi Ø12, hở 0,5
    parts.append(ring.rotate([-90, 0, 0]).translate([-25, -47, 78]))
    body = union(*parts)
    for x in (-40, 40):
        for z in (11, 93):
            body = body - cyl_y(x, z, 1.3, 38, 48)
    body = body - cyl(0, 0, 8, -1, 7)                                # lỗ dây H1 Ø16
    body = body - cyl_y(-25, 78, 3, -51, -44)                        # lỗ còi Ø6 vách trước
    for s in (-1, 1):                                                # 2 vách bên: lỗ LED Ø5, khe IR 15 × 7
        xa, xb = (41, 46) if s > 0 else (-46, -41)
        body = body - Manifold.cylinder(6, 2.5, 2.5, SEG).rotate([0, 90, 0]).translate([xa, 0, LED_Z])
        body = body - box(xa, xb, -7.5, 7.5, 8.5, 15.5)
    return body

def chot_vach_sau():
    """Vách sau 90 × 92 × 3, in nằm. 4 lỗ Ø3,2 cách mép 5 (BV-05, P2)."""
    p = box(-45, 45, 0, 92, 0, 3)
    for x in (-40, 40):
        for y in (5, 87):
            p = p - cyl(x, y, 1.6, -1, 4)
    return p

# Kính dựng phía trong 4 trụ góc (như kẹp giữa 4 trụ), chỉ giữ bằng rãnh ở khung dưới và ở mái:
# kính trước/sau ở |y| 44–46, dài 86 (gối sau trụ 2 mỗi bên); kính bên ở |x| 39–41, mỗi bên 2 tấm,
# chừa cửa đưa thẻ 36 ở giữa.
def _glass_slots(z0, z1, w=2.3):
    g = []
    for s in (-1, 1):
        g.append(box(-43.2, 43.2, s * 45 - w / 2, s * 45 + w / 2, z0, z1))          # trước, sau
        g.append(box(s * 40 - w / 2, s * 40 + w / 2, -44.2, 44.2, z0, z1))          # bên
    return union(*g)

def chot_khung_kinh():
    """Khung dưới (đặt trên mép vách, cao 98–102) + 2 quầy + 4 trụ góc 4 × 4."""
    rim = box(-45, 45, -50, 50, 98, 102) - box(-37, 37, -42, 42, 97, 103)
    counters = box(-58, -40, -22, 22, 98, 102) + box(40, 58, -22, 22, 98, 102)
    posts = union(*[box(x0, x0 + 4, y0, y0 + 4, 102, ROOF_Z + 3) for x0 in (-45, 41) for y0 in (-50, 46)])
    frame = union(rim, counters, posts)
    frame = frame - _glass_slots(GLASS_Z0, 103)                  # rãnh kính sâu 2 ở khung dưới
    # không làm gờ định vị bên dưới: gờ sẽ phải in treo. Khung có mép ngoài trùng mép vách, dán keo 502.
    return frame

def chot_mai():
    """Mái 106 × 116 dày 6 + viền biển tên 108 × 118 cao 22 (mái 6 + biển 16), có hốc ôm trụ và rãnh kính."""
    plate = box(-53, 53, -58, 58, ROOF_Z, ROOF_Z + 6)
    band = box(-54, 54, -59, 59, ROOF_Z, ROOF_Z + 22) - box(-51, 51, -56, 56, ROOF_Z + 6, ROOF_Z + 23)
    roof = plate + band
    roof = roof - _glass_slots(ROOF_Z - 1, ROOF_Z + 3)
    for x0 in (-45.2, 40.8):
        for y0 in (-50.2, 45.8):
            roof = roof - box(x0, x0 + 4.4, y0, y0 + 4.4, ROOF_Z - 1, ROOF_Z + 3.4)
    return roof

# =====================================================================================
# 5. CẦN BARIE (BV-06, CB) – 176 × 8 dày 4, lỗ Ø5 tâm trục, 2 lỗ Ø1,5 bắt tay servo, đầu chặn 8 × 10 × 6.
#    In nằm, độ đặc 15 %: nhẹ hơn cần mica (~7 g) nên SG90 càng dư lực.
# =====================================================================================
def can_barie():
    # Cần 176 × 8 dày 4 (từ tâm trục lùi 6 đến trước 170), thêm đầu 8 dài, thòng xuống 5 để nằm trong rãnh
    # ngàm cột đỡ (đáy rãnh cao 76, cần đóng có mép dưới cao 81). Đầu cần dày 4, rãnh rộng 5.
    arm = box(0, 184, 0, 8, 0, 4) + box(176, 184, -5, 8, 0, 4)
    arm = arm - cyl(6, 4, 2.5, -1, 5) - cyl(14, 4, 0.75, -1, 5) - cyl(20, 4, 0.75, -1, 5)
    for i in range(1, 9):                     # rãnh nông 0,4 đánh dấu chỗ dán 8 sọc decal 10 × 8
        arm = arm - box(20 * i + 6, 20 * i + 16, -1, 9, 3.6, 5)
    return arm


# =====================================================================================
# 5b. XE MÁY MẪU 1:10 – khối đơn giản dáng xe tay ga, để chạy thử trên mô hình. Thứ quan trọng là BIỂN SỐ:
#     biển to 44 × 30 (gấp đôi biển 1:10) cho camera đọc dễ. Camera nhìn xéo 35,8° nên biển trông còn tỉ lệ
#     ≈ 1,2, vẫn nằm trong khoảng 1,05–2,0 mà server/nhan_dang.py lọc. Tâm biển cao 58 như BV-07.
#     Toạ độ xe: +X về phía trước, X = 0 là mặt biển số sau, Y = 0 giữa xe, Z = 0 mặt đường.
#     In: tách 2 nửa trái/phải theo mặt Y = 0, úp mặt cắt xuống bàn, không cần support; 2 lỗ Ø1,8 cắm
#     đoạn nhựa 1,75 để ghép đúng rồi dán keo 502. Biển in rời màu trắng, KHÔNG in số: dán decal biển lên.
# =====================================================================================
PLATE_W, PLATE_H, PLATE_ZC = 44.0, 30.0, 58.0
WB_R, WB_X0, WB_X1 = 28.0, 34.0, 158.0          # bán kính bánh, tâm bánh sau, tâm bánh trước

def _sph(x, y, z, r):
    return Manifold.sphere(r, 32).translate([x, y, z])

def _hull(*pts):                    # bao lồi của các quả cầu (x, y, z, r)
    return Manifold.batch_hull([_sph(*p) for p in pts])

def _rbox(x0, x1, y, z0, z1, r=4):  # khối bo tròn, rộng ±y
    return _hull(*[(x, sy * (y - r), z, r) for x in (x0 + r, x1 - r) for sy in (-1, 1) for z in (z0 + r, z1 - r)])

def _wheel(cx, w):
    return Manifold.cylinder(w, WB_R, WB_R, SEG, True).rotate([90, 0, 0]).translate([cx, 0, WB_R])

def xe_may_full():
    parts = [_wheel(WB_X0, 12), _wheel(WB_X1, 10),
             _rbox(6, 96, 18, 32, 72, 5),                     # thân sau
             _rbox(12, 90, 16, 68, 80, 5),                    # yên
             _rbox(86, 132, 17, 20, 34, 4),                   # sàn để chân
             _hull((128, -18, 26, 4), (128, 18, 26, 4), (142, -18, 30, 4), (142, 18, 30, 4),
                   (130, -17, 100, 4), (130, 17, 100, 4), (146, -15, 102, 4), (146, 15, 102, 4)),   # yếm trước + đầu
             _hull((146, 0, 96, 5), (WB_X1, 0, WB_R, 4)),     # càng trước
             Manifold.cylinder(60, 2.5, 2.5, 32, True).rotate([90, 0, 0]).translate([138, 0, 105]),  # tay lái
             box(0, 6, -PLATE_W / 2 - 2, PLATE_W / 2 + 2, PLATE_ZC - PLATE_H / 2 - 2, PLATE_ZC + PLATE_H / 2 + 2)]  # bảng gắn biển
    bike = union(*parts)
    # hốc đặt biển sâu 1,2, rộng hơn biển 0,4
    bike = bike - box(-1, 1.2, -PLATE_W / 2 - 0.2, PLATE_W / 2 + 0.2, PLATE_ZC - PLATE_H / 2 - 0.2, PLATE_ZC + PLATE_H / 2 + 0.2)
    return bike

_PINS = ((50, 52), (110, 27))      # (x, z) 2 lỗ chốt ghép trên mặt cắt

def xe_may_trai():
    half = xe_may_full() ^ box(-5, 200, 0, 50, -1, 140)
    for x, z in _PINS:
        half = half - cyl_y(x, z, 0.9, -1, 4)
    return half.rotate([90, 0, 0])            # mặt cắt Y = 0 úp xuống bàn

def xe_may_phai():
    half = xe_may_full() ^ box(-5, 200, -50, 0, -1, 140)
    for x, z in _PINS:
        half = half - cyl_y(x, z, 0.9, -4, 1)
    return half.rotate([-90, 0, 0])

def xe_bien_so():
    """Biển số trống 44 × 30 dày 1,2, bo góc 2, viền nổi 0,4 – không in số, dán decal biển lên lòng biển."""
    r = 2.0
    plate = Manifold.batch_hull([cyl(sx * (PLATE_W / 2 - r), sy * (PLATE_H / 2 - r), r, 0, 1.2) for sx in (-1, 1) for sy in (-1, 1)])
    rim = plate.translate([0, 0, 1.2]) - Manifold.batch_hull([cyl(sx * (PLATE_W / 2 - r - 0.6), sy * (PLATE_H / 2 - r - 0.6), r, 1.1, 1.7) for sx in (-1, 1) for sy in (-1, 1)])
    rim = rim ^ box(-30, 30, -30, 30, 0, 1.6)
    return plate + rim

# =====================================================================================
PARTS = [
    # tên file, hàm, số lượng, vật liệu/màu gợi ý, cách đặt trên bàn in
    ('camera_chan_cot', chan_cot, 2, 'PLA/PETG xám', 'đứng, đế xuống bàn; cần support cho tay đỡ và khay đèn'),
    ('camera_hop', hop_camera, 2, 'PLA trắng', 'đứng, đáy xuống bàn'),
    ('camera_mai', mai_camera, 2, 'PLA teal', 'úp, mặt 40 × 38 xuống bàn'),
    ('tu_barie', tu_barie, 2, 'PLA vàng', 'đứng, đáy xuống bàn'),
    ('tu_barie_nap', nap_tu, 2, 'PLA vàng', 'mặt 54 × 64 xuống bàn'),
    ('can_barie', can_barie, 2, 'PLA trắng, độ đặc 15 %', 'nằm, mặt 184 × 8 xuống bàn'),
    ('cot_do_can', cot_do, 2, 'PETG hoặc PLA', 'lật ngược, ngàm xuống bàn, in kèm brim'),
    ('chot_than', chot_than, 1, 'PLA xám', 'đứng, đế xuống bàn'),
    ('chot_vach_sau', chot_vach_sau, 1, 'PLA xám', 'nằm'),
    ('chot_khung_kinh', chot_khung_kinh, 1, 'PLA xám', 'đứng, khung dưới xuống bàn; cần support dưới 2 quầy'),
    ('chot_mai', chot_mai, 1, 'PLA teal', 'giữ nguyên chiều, mặt dưới mái xuống bàn'),
    ('xe_may_trai', xe_may_trai, 1, 'PLA màu tuỳ ý', 'mặt cắt xuống bàn'),
    ('xe_may_phai', xe_may_phai, 1, 'PLA cùng màu nửa trái', 'mặt cắt xuống bàn'),
    ('xe_bien_so', xe_bien_so, 4, 'PLA trắng', 'nằm, mặt sau xuống bàn'),
]

def to_trimesh(m):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(vertices=v, faces=f, process=True)

def render(tm, size=520, elev=28, azim=-55, colors=None):
    """Vẽ ảnh chiếu trục đo có z-buffer (không cần card đồ hoạ). colors: màu RGB 0–1 cho từng mặt."""
    e, a = math.radians(elev), math.radians(azim)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a) * math.sin(e), math.cos(a) * math.sin(e), math.cos(e)],
                  [-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]])
    v = tm.vertices @ R.T                                   # x phải, y lên, z về phía người xem
    lo, hi = v.min(0), v.max(0); s = (size - 40) / max(hi[0] - lo[0], hi[1] - lo[1])
    px = (v[:, 0] - (lo[0] + hi[0]) / 2) * s + size / 2; py = size / 2 - (v[:, 1] - (lo[1] + hi[1]) / 2) * s
    img = np.ones((size, size, 3)); zb = np.full((size, size), -1e9)
    n = tm.face_normals @ R.T; L = np.array([-0.35, 0.55, 0.76]); L /= np.linalg.norm(L)
    shade = 0.32 + 0.68 * np.clip(n @ L, 0, 1)
    base = np.array([0.06, 0.49, 0.55]) if colors is None else None
    for i, f in enumerate(tm.faces):
        if n[i, 2] <= 0: continue
        x, y, z = px[f], py[f], v[f, 2]
        x0, x1 = int(max(min(x.min(), size - 1), 0)), int(min(math.ceil(x.max()), size - 1))
        y0, y1 = int(max(min(y.min(), size - 1), 0)), int(min(math.ceil(y.max()), size - 1))
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-12: continue
        w0 = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / d
        w1 = ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any(): continue
        Z = w0 * z[0] + w1 * z[1] + w2 * z[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]; m &= Z > sub
        sub[m] = Z[m]
        c = (colors[i] if colors is not None else base) * shade[i] + 0.04
        img[y0:y1 + 1, x0:x1 + 1][m] = np.clip(c, 0, 1)
    # viền: điểm ảnh có độ sâu nhảy lớn
    g = np.zeros_like(zb); g[1:-1, 1:-1] = np.maximum(abs(zb[1:-1, 2:] - zb[1:-1, :-2]), abs(zb[2:, 1:-1] - zb[:-2, 1:-1]))
    edge = g > 2.0; img[edge] *= 0.35
    return img

def preview(tm, path, title, colors=None, views=((28, -55), (28, 125))):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(views), figsize=(5.2 * len(views), 5.4))
    for ax, (el, az) in zip(np.atleast_1d(axs), views):
        ax.imshow(render(tm, elev=el, azim=az, colors=colors)); ax.set_axis_off()
    ext = tm.bounds[1] - tm.bounds[0]
    fig.suptitle(f'{title}   {ext[0]:.1f} × {ext[1]:.1f} × {ext[2]:.1f} mm', fontsize=11)
    fig.savefig(path, dpi=90, bbox_inches='tight'); plt.close(fig)

def camera_lap_rap():
    """Ghép thử cụm camera đúng vị trí lắp: hộp đặt lên mặt vát, mái đậy trên hộp."""
    foot = chan_cot()
    def place(m):   # toạ độ hộp → toạ độ cột: trần hốc 9 × 9 (cao 1,5) tì lên mặt vát, chúc 15°, xoay theo trục camera
        return m.translate([0, 0, -1.5]).rotate([-TILT, 0, 0]).rotate([0, 0, -YAW]).translate([0, 0, BLOCK_TOP])
    box_ = place(hop_camera())
    roof = place(mai_camera().rotate([0, 180, 0]).translate([0, 0, HB['H'] + 2]))
    return foot, box_, roof

def chot_lap_rap():
    """Ghép thử chốt: thân, vách sau, khung kính, mái và các tấm kính mica (để kiểm va chạm)."""
    panel = chot_vach_sau().rotate([90, 0, 0]).translate([0, 50, 6])
    gz0, gz1 = GLASS_Z0 + 0.1, ROOF_Z + 2
    glass = union(box(-42.75, 42.75, -46, -44, gz0, gz1), box(-42.75, 42.75, 44, 46, gz0, gz1),
                  *[box(s * 40 - 1, s * 40 + 1, y0, y1, gz0, gz1) for s in (-1, 1) for (y0, y1) in ((-43.9, -18.1), (18.1, 43.9))])
    return dict(than=chot_than(), vach_sau=panel, khung=chot_khung_kinh(), mai=chot_mai(), kinh=glass)


def _ray_dist(tm, o, d):
    """Khoảng cách dọc tia o + t·d tới các mặt của lưới (Möller–Trumbore, không cần rtree)."""
    o = np.asarray(o, float); d = np.asarray(d, float)
    tri = tm.triangles; e1 = tri[:, 1] - tri[:, 0]; e2 = tri[:, 2] - tri[:, 0]
    pv = np.cross(d, e2); det = (e1 * pv).sum(1); ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0); tv = o - tri[:, 0]
    u = (tv * pv).sum(1) * inv; qv = np.cross(tv, e1); v = (qv * d).sum(1) * inv; t = (qv * e2).sum(1) * inv
    m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
    return t[m]

def _lens_box():
    """Ước tâm ống kính trong toạ độ hộp camera: trên trục giữa, trước mặt bo ≈ 6 mm, cao ≈ 31 (gần đầu trên bo)."""
    return np.array([0.0, 4.2 + 6.0, 31.0])

def _place_cam(pt):
    """Điểm trong toạ độ hộp camera → toạ độ cột (giống camera_lap_rap)."""
    m = Manifold.sphere(0.01, 8).translate(list(pt))
    m = m.translate([0, 0, -1.5]).rotate([-TILT, 0, 0]).rotate([0, 0, -YAW]).translate([0, 0, BLOCK_TOP])
    b = m.bounding_box(); return np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2])

def lan_lap_rap(ra=False):
    """Ghép thử cả một làn theo toạ độ bãi (geom.py). Làn RA = làn VÀO quay 180° quanh tâm đế (290; 225),
    riêng chốt giữ nguyên vị trí thật (tâm 290; 215). Xe dừng ở chỗ quẹt thẻ, biển làn vào tại (415; 191)."""
    ISL = 15
    rot = (lambda m: m.translate([-290, -225, 0]).rotate([0, 0, 180]).translate([290, 225, 0])) if ra else (lambda m: m)
    rp = (lambda v: np.array([580 - v[0], 450 - v[1], v[2]])) if ra else (lambda v: np.array(v, float))
    P = {}
    P['dao'] = box(240, 340, 60, 390, 0, ISL) + rot(box(490, 560, 60, 390, 0, 8))
    ch = chot_lap_rap()
    P['chot'] = union(ch['than'], ch['vach_sau'], ch['khung'], ch['mai']).translate([290, 215, ISL])
    P['kinh'] = ch['kinh'].translate([290, 215, ISL])
    P['tu'] = rot((tu_barie() + nap_tu().rotate([0, 180, 0]).translate([0, 0, 108])).translate([309, 340, ISL]))
    # cần: x dọc cần, y cao, z dày → quay +90° quanh X (y → Z, z → −Y)
    P['can'] = rot(can_barie().rotate([90, 0, 0]).translate([321 - 6, 382.5 + 2, 85 - 4]))
    P['cot_do'] = rot(cot_do().translate([495, 382.5, 8]))
    foot, box_, roof = camera_lap_rap()
    P['camera'] = rot(union(foot, box_, roof).translate([330, 73, ISL]))
    P['xe'] = rot(xe_may_full().rotate([0, 0, 90]).translate([415, 191, 0]))
    P['bien'] = rot(xe_bien_so().rotate([0, -90, 0]).translate([0, 0, PLATE_ZC]).rotate([0, 0, 90]).translate([415, 191, 0]))
    pts = dict(lens=rp(_place_cam(_lens_box()) + np.array([330, 73, ISL])), plate=rp([415, 190.5, PLATE_ZC]),
               ir_chot=np.array([244.5 if ra else 335.5, 215, ISL + 12]), ir_tu=rp([334.5, 358, ISL + 12]),
               ir_dir=np.array([-1.0 if ra else 1.0, 0, 0]), plate_u=np.array([-1.0 if ra else 1.0, 0, 0]))
    return P, pts

def kiem_tra_lan(ra=False):
    P, Q = lan_lap_rap(ra)
    print(f'— Ghép thử làn {"RA" if ra else "VÀO"} —')
    for k in ('dao', 'chot', 'kinh', 'tu', 'can', 'cot_do', 'camera'):
        v = (P["xe"] ^ P[k]).volume()
        print(f'  xe ∩ {k}: {v:.2f} mm³')
    for a, b in (('can', 'cot_do'), ('can', 'tu'), ('cot_do', 'dao'), ('tu', 'dao'), ('camera', 'dao'), ('chot', 'dao'),
                 ('can', 'chot'), ('camera', 'chot'), ('tu', 'chot')):
        print(f'  {a} ∩ {b}: {(P[a] ^ P[b]).volume():.2f} mm³' + ('  (chốt cột đỡ cắm vào lỗ vỉa hè)' if (a, b) == ('cot_do', 'dao') else ''))
    bb = P['can'].bounding_box(); print(f'  cần đóng: đáy đầu cần cao {bb[2]:.1f} (đáy rãnh ngàm 76)')
    tms = {k: to_trimesh(v) for k, v in P.items()}
    lens, pc, u = Q['lens'], Q['plate'], Q['plate_u']
    print(f'  tâm ống kính ước: cao {lens[2]:.1f}, cách tâm biển {np.linalg.norm(pc - lens):.0f} mm')
    hit_total = 0
    hw, hh = PLATE_W / 2 - 1, PLATE_H / 2 - 1
    for dx in (-hw, 0, hw):
        for dz in (-hh, 0, hh):
            tgt = pc + u * dx + np.array([0, 0, dz]); d = tgt - lens; L = np.linalg.norm(d); d /= L
            for k in ('dao', 'chot', 'kinh', 'tu', 'can', 'cot_do', 'xe'):
                if (_ray_dist(tms[k], lens, d) < L - 0.5).any():
                    hit_total += 1; print(f'  tia tới điểm biển ({dx:.0f}, {dz:.0f}) bị {k} chắn')
    print(f'  tầm nhìn tới 9 điểm trên biển: {"thông" if hit_total == 0 else "BỊ CHẮN"}')
    # góc lệch giữa trục camera và hướng tới tâm biển
    ax = np.array([math.sin(math.radians(YAW)) * math.cos(math.radians(TILT)), math.cos(math.radians(YAW)) * math.cos(math.radians(TILT)), -math.sin(math.radians(TILT))])
    if ra: ax = np.array([-ax[0], -ax[1], ax[2]])
    v = (pc - lens) / np.linalg.norm(pc - lens)
    print(f'  biển lệch trục camera {math.degrees(math.acos(np.clip(ax @ v, -1, 1))):.1f}° (nửa góc nhìn dọc ≈ 20°)')
    dist = np.linalg.norm(pc - lens); fpx = 400 / math.tan(math.radians(26))
    wpx = PLATE_W * math.cos(math.radians(YAW)) / dist * fpx; hpx = PLATE_H * math.cos(math.radians(TILT)) / dist * fpx
    print(f'  biển trong ảnh 800 × 600: ≈ {wpx:.0f} × {hpx:.0f} px, tỉ lệ trông thấy {wpx / hpx:.2f}')
    for nm, o in (('IR xe tới (chốt)', Q['ir_chot']), ('IR an toàn (tủ)', Q['ir_tu'])):
        t = _ray_dist(tms['xe'], o, Q['ir_dir'])
        print(f'  {nm}: ' + (f'gặp xe cách {t.min():.0f} mm' if len(t) else 'KHÔNG gặp xe'))
    return P

def _show_assembly(parts, colors, path, title, checks):
    for a, b in checks:
        print(f'kiểm tra chồng lấn {a} ∩ {b}: {(parts[a] ^ parts[b]).volume():.2f} mm³')
    tms = [to_trimesh(parts[k]) for k in parts]
    tm = trimesh.util.concatenate(tms)
    fc = np.vstack([np.tile(np.array(colors[k]), (len(t.faces), 1)) for k, t in zip(parts, tms)])
    preview(trimesh.Trimesh(tm.vertices, tm.faces, process=False), path, title, colors=fc)

def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(VIEW, exist_ok=True)
    only = set(sys.argv[1:])
    rows = []
    for name, fn, qty, mat, orient in PARTS:
        if only and name not in only: continue
        m = fn()
        assert m.status().name == 'NoError', (name, m.status())
        tm = to_trimesh(m)
        assert tm.is_watertight, name
        tm.export(os.path.join(OUT, name + '.stl'))
        preview(tm, os.path.join(VIEW, name + '.png'), name)
        ext = tm.bounds[1] - tm.bounds[0]
        grams = tm.volume / 1000 * 1.24       # PLA đặc 1,24 g/cm³ (in 100 % đặc, mức trần)
        rows.append((name, qty, ext, grams, mat, orient))
        print(f'{name:16s} x{qty}  {ext[0]:6.1f} x {ext[1]:6.1f} x {ext[2]:6.1f} mm   ~{grams:5.1f} g đặc   {mat}')
    if not only or 'lap_rap' in only:
        foot, box_, roof = camera_lap_rap()
        for a, b, nm in ((foot, box_, 'chân cột ∩ hộp'), (box_, roof, 'hộp ∩ mái'), (foot, roof, 'chân cột ∩ mái')):
            print(f'kiểm tra chồng lấn {nm}: {(a ^ b).volume():.2f} mm³')
        parts = [to_trimesh(foot), to_trimesh(box_), to_trimesh(roof)]
        cols = [np.array(c) for c in ((0.55, 0.57, 0.6), (0.92, 0.92, 0.9), (0.06, 0.49, 0.55))]
        tm = trimesh.util.concatenate(parts)
        fc = np.vstack([np.tile(c, (len(p.faces), 1)) for p, c in zip(parts, cols)])
        tm2 = trimesh.Trimesh(tm.vertices, tm.faces, process=False)
        preview(tm2, os.path.join(VIEW, 'camera_lap_rap.png'), 'Cụm camera ghép thử (chưa in)', colors=fc)
    if not only or 'lap_rap' in only:
        P = chot_lap_rap()
        C = dict(than=(0.55, 0.57, 0.6), vach_sau=(0.45, 0.47, 0.5), khung=(0.62, 0.64, 0.67), mai=(0.06, 0.49, 0.55), kinh=(0.75, 0.88, 0.95))
        _show_assembly(P, C, os.path.join(VIEW, 'chot_lap_rap.png'), 'Chốt ghép thử (chưa in)',
                       [('than', 'khung'), ('than', 'vach_sau'), ('khung', 'vach_sau'), ('khung', 'mai'), ('kinh', 'khung'), ('kinh', 'mai'), ('kinh', 'than')])
    if not only or 'lan_ra' in only:
        kiem_tra_lan(ra=True)
    if not only or 'lan_vao' in only:
        P = kiem_tra_lan()
        C = dict(dao=(0.78, 0.79, 0.8), chot=(0.45, 0.47, 0.5), kinh=(0.75, 0.88, 0.95), tu=(0.96, 0.78, 0.1),
                 can=(0.97, 0.97, 0.95), cot_do=(0.9, 0.9, 0.9), camera=(0.06, 0.49, 0.55), xe=(0.85, 0.25, 0.2), bien=(1, 1, 1))
        _show_assembly(P, C, os.path.join(VIEW, 'lan_vao_lap_rap.png'), 'Làn vào ghép thử với xe mẫu (chưa in)', [])
    return rows

if __name__ == '__main__':
    main()
