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
    # khay đèn: tấm lưng 64 × 16 + 2 gờ, khe cao 13,4 nhận thanh đèn LED USB 60 × 13 hoặc đoạn LED dây
    tray = union(box(-32, 32, -32, -30, 36, 52),
                 box(-32, 32, -30, -26, 36, 37.3),
                 box(-32, 32, -30, -26, 50.7, 52))
    part = union(base, pole, blk, arm, tray)
    # lỗ luồn dây: Ø7 trong cột, Ø4 qua khối nối; lỗ Ø3,5 ở chân tay đỡ cho dây đèn chui vào cột
    part = part - cyl(0, 0, 3.5, -1, POLE_TOP - 1) - cyl(0, 0, 2, POLE_TOP - 2, BLOCK_TOP + 6)
    part = part - cyl_y(0, 39.5, 1.75, -8, 0)
    return part

# Hộp camera: ngoài 34 × 28 × 50 như BV-07. Toạ độ riêng: +Y là mặt trước (cửa sổ), Z = 0 là đáy hộp.
HB = dict(W=34, D=28, H=50, wall=2, floor=3)

def hop_camera():
    W, D, H = HB['W'], HB['D'], HB['H']
    body = box(-W / 2, W / 2, -D / 2, D / 2, 0, H)
    body = body - box(-15, 15, -12, 12.5, 3, H + 1)                 # lòng hộp, hở nắp
    body = body - box(-13, 13, 12, 15, 6, 46)                        # cửa sổ trước 26 × 40
    body = body - box(-16, 16, 10.3, 12.5, 3, H + 1)                 # rãnh trượt tấm mica trong 2 mm
    # 2 cặp gân giữ bo ESP32-CAM (bo 27 × 40,5 dày 1,6 cắm đứng, mặt camera hướng ra trước)
    for s in (-1, 1):
        x0, x1 = (13, 15) if s > 0 else (-15, -13)
        body = body + box(x0, x1, 0.0, 1.2, 3, 46) + box(x0, x1, 3.2, 4.4, 3, 46)
    body = body - cyl(0, 0, 2, -1, 4)                                # lỗ dây Ø4 ở đáy
    body = body - box(-4.5, 4.5, -4.5, 4.5, -1, 1.5)                 # hốc 9 × 9 ôm khối nối
    body = body - cyl_y(0, 6, 2, -15, -11)                           # lỗ Ø4 mặt sau (dự phòng)
    return body

def mai_camera():
    """Mái che 40 × 38 × 2 kiêm nắp, có chốt cắm vào lòng hộp. In úp mặt lớn xuống bàn."""
    plate = box(-20, 20, -19, 19, 0, 2)
    plug = box(-14.8, 14.8, -11.8, 10.1, 2, 5)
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
    body = body - box(12 - 6.4, 12 + 6.4, 26, 31, 64.6 - 11.7, 64.6 + 11.7)
    for h in (50.85, 78.35):
        body = body - cyl_y(12, h, 1.1, 26, 31)
    return body

def nap_tu():
    return box(-27, 27, -32, 32, 0, 5) + box(-21.8, 21.8, -26.8, 26.8, 5, 8)

# =====================================================================================
# 3. CỘT ĐỠ ĐẦU CẦN (BV-06, CĐ) – thay que inox Ø5 + ngàm. Chốt Ø4,8 cắm vào lỗ Ø5 sâu 8 trên vỉa hè.
# =====================================================================================
def cot_do():
    pin = cyl(0, 0, 2.4, -7, 0.5)
    post = cyl(0, 0, 3.5, 0, 64.5)
    fork = box(-4, 4, -5, 5, 64, 73) - box(-5, 5, -2.5, 2.5, 68, 74)   # ngàm 8 × 10, rãnh rộng 5 sâu 5
    return union(pin, post, fork)

# =====================================================================================
# 4. PHẦN DƯỚI CHỐT (BV-04, BV-05): đế + 3 vách + quầy, in liền; vách sau in rời để tháo bảo trì.
#    X dọc đường, +Y về phía bãi (vách sau), Z từ mặt đảo.
# =====================================================================================
def chot_than():
    base = box(-49, 49, -54, 54, 0, 6)
    walls = box(-45, 45, -50, 47, 6, 98) - box(-42, 42, -47, 48, 6, 99)
    counters = box(-58, -42, -22, 22, 98, 102) + box(42, 58, -22, 22, 98, 102)
    # ke bắt vách sau: 4 khối 6 × 6 ở góc sau, lỗ mồi Ø2,6 cho vít M3 tự ren
    tabs = [box(x0, x0 + 6, 41, 47, z - 3, z + 3) for x0 in (-42, 36) for z in (11, 93)]
    body = union(base, walls, counters, *tabs)
    for x in (-40, 40):
        for z in (11, 93):
            body = body - cyl_y(x, z, 1.3, 38, 48)
    body = body - cyl(0, 0, 8, -1, 7)                                # lỗ dây H1 Ø16
    body = body - cyl_y(-25, 78, 3, -51, -46)                        # lỗ còi Ø6 vách trước
    for s in (-1, 1):                                                # 2 vách bên: lỗ LED Ø5, khe IR 15 × 7
        xa, xb = (41, 46) if s > 0 else (-46, -41)
        body = body - Manifold.cylinder(6, 2.5, 2.5, SEG).rotate([0, 90, 0]).translate([xa, 0, 94])
        body = body - box(xa, xb, -7.5, 7.5, 8.5, 15.5)
    return body

def chot_vach_sau():
    """Vách sau 90 × 92 × 3, in nằm. 4 lỗ Ø3,2 cách mép 5 (BV-05, P2)."""
    p = box(-45, 45, 0, 92, 0, 3)
    for x in (-40, 40):
        for y in (5, 87):
            p = p - cyl(x, y, 1.6, -1, 4)
    return p

# =====================================================================================
PARTS = [
    # tên file, hàm, số lượng, vật liệu/màu gợi ý, cách đặt trên bàn in
    ('camera_chan_cot', chan_cot, 2, 'PLA/PETG xám', 'đứng, đế xuống bàn; cần support cho tay đỡ và khay đèn'),
    ('camera_hop', hop_camera, 2, 'PLA trắng', 'đứng, đáy xuống bàn'),
    ('camera_mai', mai_camera, 2, 'PLA xám', 'úp, mặt 40 × 38 xuống bàn'),
    ('tu_barie', tu_barie, 2, 'PLA vàng', 'đứng, đáy xuống bàn'),
    ('tu_barie_nap', nap_tu, 2, 'PLA vàng', 'mặt 54 × 64 xuống bàn'),
    ('cot_do_can', cot_do, 2, 'PETG hoặc PLA', 'đứng, chốt xuống dưới (in kèm brim)'),
    ('chot_than', chot_than, 1, 'PLA xám', 'đứng, đế xuống bàn; cần support dưới 2 quầy'),
    ('chot_vach_sau', chot_vach_sau, 1, 'PLA xám', 'nằm'),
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
    return rows

if __name__ == '__main__':
    main()
