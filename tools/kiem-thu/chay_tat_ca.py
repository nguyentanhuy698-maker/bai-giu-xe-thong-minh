"""Chạy toàn bộ kiểm thử tự động của dự án trên máy của bạn.

Cài một lần:
    pip install playwright amqtt paho-mqtt opencv-python numpy pillow pytesseract
    python -m playwright install chromium
    (bài nhận dạng dùng Tesseract-OCR: Windows tải bản cài từ github.com/UB-Mannheim/tesseract)

Chạy:   python tools/kiem-thu/chay_tat_ca.py            # tất cả
        python tools/kiem-thu/chay_tat_ca.py gate_test  # một bài

Script tự bật web server cổng 8771 (phục vụ thư mục repo) và broker MQTT thử (1883, websocket 8090).
Máy đã có Mosquitto chạy ở 1883 (dịch vụ Windows) thì dùng luôn broker đó, websocket 8090 bắc cầu sang.
Ảnh chụp màn hình lưu ở tools/kiem-thu/anh_chup/.
"""
import os, sys, subprocess, time, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
TESTS = [  # (file, nội dung)
    ('pw_test.py', 'Trang quản lý: đăng nhập, ca trực, xe trong bãi, lịch sử'),
    ('sc_test.py', 'Đăng ký ca và xếp ca tự động'),
    ('ux_test.py', 'Giao diện máy tính và điện thoại'),
    ('fin_test.py', 'Tài chính'),
    ('fin_test2.py', 'Tài chính, chốt tháng'),
    ('gate_test.py', 'Máy giữ xe nối MQTT với server_mock'),
    ('extra_test.py', 'Tình huống bổ sung: bãi đầy, thẻ hết hạn, mất kết nối'),
    ('may_chu_e2e.py', 'Máy chủ nhận dạng thật: 12 tình huống (cần Tesseract)'),
    ('may_giu_xe_anh_that.py', 'Trang quản lý hiện ảnh thật từ máy chủ (cần Tesseract)'),
    ('do_nhan_dang.py', 'Đo nhận dạng trên 40 ảnh biển số tổng hợp (cần Tesseract)'),
]
# Windows tiếng Việt dùng bảng mã cp1258 khi xuất ra file/ống: không có đủ chữ dựng sẵn (ả, ủ…) nên print() sập.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
ENV = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1'}   # tiến trình con cũng in UTF-8
only = sys.argv[1:]
procs = [subprocess.Popen([sys.executable, '-m', 'http.server', '8771'], cwd=REPO, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
         subprocess.Popen([sys.executable, str(HERE / 'broker_thu.py')], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
time.sleep(3)
tong = []
try:
    for f, mo_ta in TESTS:
        if only and not any(o in f for o in only):
            continue
        print(f'== {f}: {mo_ta}', flush=True)
        r = subprocess.run([sys.executable, str(HERE / f)], cwd=HERE, env=ENV, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600)
        out = r.stdout + r.stderr
        for l in out.splitlines():
            if l.startswith('LỖI'):
                print('   ' + l)
        m = re.findall(r'^(\d+)\s*/\s*(\d+)\s*(?:đạt)?\s*$', out, re.M)
        if m:
            a, b = map(int, m[-1]); tong.append((f, a, b)); print(f'   {a}/{b} đạt')
        elif r.returncode == 0 and 'LỖI' not in out and 'Traceback' not in out:
            tong.append((f, 1, 1)); print('   chạy xong, không lỗi')
        else:
            tong.append((f, 0, 1)); print('   không chạy hết, 30 dòng cuối:\n' + '\n'.join(out.splitlines()[-30:]))
finally:
    for p in procs:   # dừng cả tiến trình con (mosquitto cầu nối do broker_thu.py bật)
        if os.name == 'nt':
            subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True)
        else:
            p.terminate()
print('\nTỔNG: ' + ', '.join(f'{f} {a}/{b}' for f, a, b in tong))
