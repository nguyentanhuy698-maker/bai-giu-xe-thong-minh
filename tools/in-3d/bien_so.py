# Sinh tờ decal biển số để dán lên biển trống 44 × 30 của xe mẫu (tools/in-3d/stl/xe_bien_so.stl).
# Chạy:  python tools/in-3d/bien_so.py          → tools/in-3d/bien-so-dan-xe-A4.pdf
# Cần:   pip install pillow
#
# Trang 1: 28 biển, in A4 tỉ lệ 100 %, có thước 50 mm để kiểm tỉ lệ in. Trang 2: danh sách biển để ghi kết quả thử.
# Biển là số ngẫu nhiên (cố định theo SEED), không phải biển xe thật. Mọi biển khác nhau ít nhất 3 ký tự,
# vì máy chủ cho phép lệch 1 ký tự khi so biển lúc ra (server/may_chu.py), nên ca đánh tráo cần biển khác hẳn.
import os, random, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'bien-so-dan-xe-A4.pdf')
DPI = 600
MM = DPI / 25.4
A4 = (210, 297)
SEED = 2026
N = 28
DECAL = (42.5, 28.5)          # vừa lòng biển trống (44 × 30, viền nổi 0,6 mỗi bên)
TEXT_MM = 9.0                 # cỡ chữ: 9 mm, hở 2,5 tới viền đọc đúng 112/112 ảnh giả lập; chữ 10,2 sát viền thì 5 hay bị đọc thành 9
GAP_MM = 2.5                  # khoảng hở tối thiểu giữa chữ và viền mỗi bên
FONT_FILE = 'C:/Windows/Fonts/arialbd.ttf'
LETTERS = "ABCDEFGHKLMNPSTUVXYZ"   # chữ sê-ri biển VN, khớp SERIES_LETTERS trong server/nhan_dang.py
TINH = [50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 29, 30, 43, 61, 65, 72]

def font(size_mm, path='C:/Windows/Fonts/arialbd.ttf'):
    for p in (path, '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/Library/Fonts/Arial Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, int(size_mm * MM))
    return ImageFont.load_default()

def key(l1, l2):
    return (l1 + l2).replace('-', '').replace('.', '').replace(' ', '')

def sinh_bien():
    rnd = random.Random(SEED)
    out = []
    while len(out) < N:
        l1 = f"{rnd.choice(TINH)}-{rnd.choice(LETTERS)}{rnd.randint(1, 9)}"
        l2 = f"{rnd.randint(100, 999)}.{rnd.randint(0, 99):02d}" if len(out) < N - 4 else f"{rnd.randint(1000, 9999)}"
        k = key(l1, l2)
        if all(len(k) != len(key(*o)) or sum(a != b for a, b in zip(k, key(*o))) >= 3 for o in out):
            out.append((l1, l2))
    return out

def ve_bien(l1, l2, w_mm=DECAL[0], h_mm=DECAL[1], dpi_mm=MM):
    """Một decal: nền trắng, viền đen 0,9, chữ đen đậm 2 dòng, mép ngoài là đường cắt."""
    W, H = int(w_mm * dpi_mm), int(h_mm * dpi_mm)
    im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im)
    b = int(1.4 * dpi_mm); lw = max(1, int(0.9 * dpi_mm))
    d.rounded_rectangle((b, b, W - b, H - b), int(1.5 * dpi_mm), outline=0, width=lw)
    f = ImageFont.truetype(font(1, FONT_FILE).path, int(TEXT_MM * dpi_mm))
    for t, cy in ((l1, 0.30), (l2, 0.71)):
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
        tw, th = x1 - x0, y1 - y0
        if tw > W - 2 * b - 2 * lw - 2 * GAP_MM * dpi_mm:            # biển 5 số dài: thu ngang chữ cho vừa
            f2 = ImageFont.truetype(f.path, int(f.size * (W - 2 * b - 2 * lw - 2 * GAP_MM * dpi_mm) / tw))
            x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f2); tw, th = x1 - x0, y1 - y0
        else:
            f2 = f
        d.text(((W - tw) / 2 - x0, H * cy - th / 2 - y0), t, font=f2, fill=0)
    return im

def trang_bien(plates):
    page = Image.new('L', (int(A4[0] * MM), int(A4[1] * MM)), 255); d = ImageDraw.Draw(page)
    d.text((15 * MM, 10 * MM), 'Moto-Chan – decal biển số cho xe mẫu (biển trống 44 × 30)', font=font(4.2), fill=0)
    d.text((15 * MM, 16.5 * MM), 'In A4 tỉ lệ 100 %, tắt "Vừa trang". Đo thước 50 mm ở dưới cho đúng rồi mới cắt. '
           'Cắt theo đường mảnh ngoài cùng, dán vào lòng biển.', font=font(2.6, 'C:/Windows/Fonts/arial.ttf'), fill=60)
    cols, rows, gx, gy = 4, 7, 5.0, 5.5
    x0 = (A4[0] - cols * DECAL[0] - (cols - 1) * gx) / 2; y0 = 25
    for i, (l1, l2) in enumerate(plates):
        r, c = divmod(i, cols)
        x, y = x0 + c * (DECAL[0] + gx), y0 + r * (DECAL[1] + gy)
        page.paste(ve_bien(l1, l2), (int(x * MM), int(y * MM)))
        d.rectangle((int(x * MM), int(y * MM), int((x + DECAL[0]) * MM), int((y + DECAL[1]) * MM)), outline=150, width=2)
        d.text((x * MM, (y + DECAL[1] + 0.6) * MM), f'{i + 1:02d}', font=font(2.2, 'C:/Windows/Fonts/arial.ttf'), fill=120)
    # thước 50 mm kiểm tỉ lệ in
    yb = y0 + rows * (DECAL[1] + gy) + 3
    d.rectangle((int(15 * MM), int(yb * MM), int(65 * MM), int((yb + 3) * MM)), fill=0)
    for k in range(6):
        d.line((int((15 + 10 * k) * MM), int((yb + 3) * MM), int((15 + 10 * k) * MM), int((yb + 5) * MM)), fill=0, width=4)
    d.text((68 * MM, (yb - 0.5) * MM), 'thước 50 mm – in đúng thì đo được đúng 50 mm', font=font(2.6, 'C:/Windows/Fonts/arial.ttf'), fill=0)
    return page

def trang_danh_sach(plates):
    page = Image.new('L', (int(A4[0] * MM), int(A4[1] * MM)), 255); d = ImageDraw.Draw(page)
    d.text((15 * MM, 12 * MM), 'Danh sách biển số – ghi kết quả thử nhận dạng', font=font(4.6), fill=0)
    d.text((15 * MM, 20 * MM), 'Các biển khác nhau ít nhất 3 ký tự: dùng 2 biển bất kỳ để thử ca đánh tráo (thẻ vào bằng biển A, ra bằng biển B).',
           font=font(2.6, 'C:/Windows/Fonts/arial.ttf'), fill=60)
    hdr = ['STT', 'Biển số', 'Làn vào đọc ra', 'Làn ra đọc ra', 'Ghi chú']
    xs = [15, 28, 62, 105, 148, 195]; y = 28; rh = 8.6
    f = font(3.2, 'C:/Windows/Fonts/arial.ttf'); fb = font(3.2)
    def row(cells, yy, fnt):
        for k, t in enumerate(cells):
            d.text(((xs[k] + 2) * MM, (yy + 2.3) * MM), t, font=fnt, fill=0)
        d.line((int(xs[0] * MM), int((yy + rh) * MM), int(xs[-1] * MM), int((yy + rh) * MM)), fill=120, width=3)
    row(hdr, y, fb)
    for i, (l1, l2) in enumerate(plates):
        row([f'{i + 1:02d}', f'{l1} {l2}', '', '', ''], y + (i + 1) * rh, f)
    for x in xs:
        d.line((int(x * MM), int(y * MM), int(x * MM), int((y + (len(plates) + 1) * rh) * MM)), fill=120, width=3)
    d.line((int(xs[0] * MM), int(y * MM), int(xs[-1] * MM), int(y * MM)), fill=120, width=3)
    return page

def main():
    plates = sinh_bien()
    p1, p2 = trang_bien(plates), trang_danh_sach(plates)
    p1.save(OUT, 'PDF', resolution=DPI, save_all=True, append_images=[p2])
    for i, (l1, l2) in enumerate(plates):
        print(f'{i + 1:02d}  {l1} {l2}')
    print('->', OUT)
    return plates

if __name__ == '__main__':
    main()
