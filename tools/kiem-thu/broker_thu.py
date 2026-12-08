"""Broker MQTT cho kiểm thử: TCP 127.0.0.1:1883 (ESP32 giả, máy chủ) và websocket 127.0.0.1:8090 (trang quản lý).

Bình thường dùng amqtt. Nếu cổng 1883 đã có broker chạy sẵn (ví dụ dịch vụ Windows "Mosquitto Broker" tự bật
sau khi cài Mosquitto), dùng luôn broker đó và bật thêm một mosquitto nhỏ: websocket 8090 bắc cầu sang 1883.
"""
import asyncio, os, shutil, socket, subprocess, sys, tempfile


def cong_dang_dung(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(('127.0.0.1', port)) == 0


def tim_mosquitto():
    for p in (shutil.which('mosquitto'), r'C:\Program Files\mosquitto\mosquitto.exe', '/usr/sbin/mosquitto'):
        if p and os.path.exists(p):
            return p
    return None


if cong_dang_dung(1883):
    exe = tim_mosquitto()
    if not exe:
        sys.exit('Cổng 1883 đã có chương trình khác dùng mà không tìm thấy mosquitto để bắc cầu websocket 8090')
    conf = os.path.join(tempfile.gettempdir(), 'broker_thu_cau_noi.conf')
    with open(conf, 'w') as f:
        f.write('listener 8090 127.0.0.1\nprotocol websockets\nallow_anonymous true\n'
                'connection thu\naddress 127.0.0.1:1883\ntopic # both 0\ncleansession true\n')
    print('broker up (dùng broker sẵn có ở 1883, cầu nối websocket 8090)', flush=True)
    if os.name == 'posix':
        os.execv(exe, [exe, '-c', conf])   # thay hẳn tiến trình: chay_tat_ca dừng broker bằng terminate() là dừng luôn mosquitto
    sys.exit(subprocess.call([exe, '-c', conf]))   # Windows: chay_tat_ca dừng cả cây tiến trình bằng taskkill /T

from amqtt.broker import Broker
cfg = {'listeners': {'default': {'type': 'tcp', 'bind': '127.0.0.1:1883'}, 'ws': {'type': 'ws', 'bind': '127.0.0.1:8090'}},
       'sys_interval': 0, 'auth': {'allow-anonymous': True, 'plugins': ['auth_anonymous']}, 'topic-check': {'enabled': False}}


async def main():
    b = Broker(cfg); await b.start(); print('broker up', flush=True); await asyncio.Event().wait()
asyncio.run(main())
