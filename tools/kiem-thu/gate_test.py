import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, json, time, subprocess, os, threading
import paho.mqtt.client as m
from playwright.async_api import async_playwright
B='http://localhost:8771/quan-ly.html'; ROOT='test-da2'
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:300], flush=True)
got=[]
esp=m.Client(m.CallbackAPIVersion.VERSION2, client_id='fake-esp32'); esp.on_message=lambda c,u,msg: got.append((msg.topic, json.loads(msg.payload))) if msg.payload else None
esp.connect('127.0.0.1',1883); esp.subscribe(f'{ROOT}/lane/+/cmd'); esp.subscribe(f'{ROOT}/config'); esp.subscribe(f'{ROOT}/parked/+'); esp.loop_start()
# bản tin config giữ lại trên broker: xoá trước khi chạy và khi thoát, để không lẫn sang lần chạy sau
def xoa_config(): esp.publish(f'{ROOT}/config', b'', retain=True).wait_for_publish(2)
xoa_config(); import atexit; atexit.register(xoa_config)
srv=subprocess.Popen([__import__('sys').executable,''+_os.path.join(REPO,'wokwi','server_mock.py')+''], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ,'MQTT_BROKER':'127.0.0.1','TOPIC_ROOT':ROOT,'PYTHONUNBUFFERED':'1'})
srvlog=[]; threading.Thread(target=lambda: [srvlog.append(l) for l in srv.stdout], daemon=True).start()
def card(lane, uid): esp.publish(f'{ROOT}/lane/{lane}/card', json.dumps({'uid':uid,'lane':lane,'ms':int(time.time()*1000)}))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    ctx=await b.new_context(viewport={'width':1440,'height':900}); pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.fill('#loginForm [name=user]','nguyentanhuy'); await pg.fill('#loginForm [name=pw]','admin123'); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1300)
    await pg.evaluate("location.hash='#may-giu-xe'"); await pg.wait_for_timeout(1200)
    await pg.screenshot(path=_os.path.join(SHOTS, 'g0_idle.png'), full_page=True)
    # cài đặt kết nối
    await pg.click('[data-act=gate-cfg]'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_url','ws://127.0.0.1:8090'); await pg.fill('#gf_root', ROOT); await pg.click('#gOk'); await pg.wait_for_timeout(500)
    await pg.click('[data-act=gate-on]'); await pg.wait_for_timeout(2500)
    src = await pg.inner_text('.gate-src'); ok('Kết nối broker qua WebSocket từ trình duyệt', 'đã nối broker' in src, src)
    cf = [g[1] for g in got if g[0] == f'{ROOT}/config']
    ws = cf[-1]['watch'] if cf else []
    ok('Nối broker: trang gửi cài đặt cho máy chủ (sức chứa, thẻ tháng, thẻ khoá, chỉ xe mất cắp/cấm gửi)', cf and cf[-1]['cap'] == 50 and len(cf[-1]['monthly']) > 0 and isinstance(cf[-1]['locked'], list) and ws and all(w['reason'] in ('stolen', 'banned') for w in ws) and not any(w['plate'] == '59-K2 888.88' for w in ws), cf[-1:] and {k: (len(v) if isinstance(v, list) else v) for k, v in cf[-1].items()})
    before = await pg.evaluate("document.querySelector('.gstat:nth-child(3) b').innerText")
    esp.publish(f'{ROOT}/pillar/status', json.dumps({'rssi':-58,'uptime':321,'in':'IDLE','out':'IDLE'}))
    gio_vao = time.localtime().tm_hour; card('in','6D:41:3E:C8'); await pg.wait_for_timeout(300)
    wait = await pg.inner_text('.lane.in .lst')
    await pg.wait_for_timeout(2500)
    st = await pg.inner_text('.lane.in .lst'); info = await pg.inner_text('.lane.in .info'); after = await pg.evaluate("document.querySelector('.gstat:nth-child(3) b').innerText")
    pk = json.loads(await pg.evaluate("localStorage.bgx_parked || '[]'"))
    await pg.screenshot(path=_os.path.join(SHOTS, 'g1_in.png'), full_page=True)
    ok('Quẹt thẻ làn vào: hiện "Đang nhận dạng", rồi máy chủ trả biển số và mời vào', 'nhận dạng' in wait and 'Mời xe vào' in st and '6D:41:3E:C8' in info and any(x['uid']=='6D:41:3E:C8' for x in pk), (wait, st, before, after))
    srcp = await pg.inner_text('.gate-src'); ok('Hiện trạng thái chốt ESP32 (Wi-Fi, thời gian chạy)', '-58 dBm' in srcp and '321' in srcp, srcp)
    # xe ra bình thường
    card('out','6D:41:3E:C8'); await pg.wait_for_timeout(3000)
    st2 = await pg.inner_text('.lane.out .lst'); price = await pg.inner_text('.lane.out .price b'); info2 = await pg.inner_text('.lane.out .info')
    await pg.screenshot(path=_os.path.join(SHOTS, 'g2_out.png'), full_page=True)
    ev = json.loads(await pg.evaluate("localStorage.bgx_events")); outs=[e for e in ev if e['type']=='out' and e['uid']=='6D:41:3E:C8']
    gia = 3000 if 6 <= gio_vao < 18 else 5000   # biểu giá mặc định của trang theo giờ vào: ngày 3.000 đ, đêm 5.000 đ
    ok('Quẹt thẻ làn ra: so biển lúc vào và lúc ra, hiện giá vé theo biểu giá của trang, ghi lượt ra', 'Mời xe ra' in st2 and f'{gia:,}đ'.replace(',', '.') in price and 'Khớp' in info2 and len(outs)==1 and outs[0]['fee']==gia, (st2, price, gia))
    # các trang khác dùng dữ liệu từ phần cứng
    await pg.evaluate("location.hash='#lich-su'"); await pg.wait_for_timeout(900); hist = await pg.inner_text('#main')
    banner = await pg.is_visible('#simBanner')
    ok('Lịch sử lấy lượt xe từ phần cứng; thanh báo số liệu hôm nay lấy từ máy giữ xe', '6D:41:3E:C8' in hist and banner, banner)
    await pg.evaluate("location.hash='#may-giu-xe'"); await pg.wait_for_timeout(800)
    # xe vào rồi ra bị đánh tráo
    card('in','EB:75:B7:F2'); await pg.wait_for_timeout(2500)
    srv.stdin.write('s\n'); srv.stdin.flush(); await pg.wait_for_timeout(300)
    card('out','EB:75:B7:F2'); await pg.wait_for_timeout(3000)
    st3 = await pg.inner_text('.lane.out .lst'); info3 = await pg.inner_text('.lane.out .info'); hasBtn = await pg.is_visible('.lane.out [data-act=alert-do]')
    await pg.screenshot(path=_os.path.join(SHOTS, 'g3_mismatch.png'), full_page=True)
    al = [e for e in json.loads(await pg.evaluate("localStorage.bgx_events")) if e['type']=='alert']
    ok('Biển số lúc ra không khớp: tô đỏ, ghi cảnh báo, có nút Xử lý cảnh báo', 'không khớp' in st3.lower() and 'Không khớp' in info3 and len(al)==1 and hasBtn, (st3,))
    # mở barie tay -> lệnh xuống ESP32
    got.clear(); await pg.click('.lane.in [data-act=manual]'); await pg.wait_for_timeout(400)
    await pg.select_option('#gf_reason','rfid'); await pg.fill('#gf_plate','59-X1 123.45'); await pg.click('#gOk'); await pg.wait_for_timeout(1500)
    cmds=[g for g in got if g[0].endswith('/lane/in/cmd') and g[1].get('manual')]
    ok('Bấm Mở barie vào: ESP32 nhận lệnh {"action":"open","manual":true}', len(cmds)==1 and cmds[0][1]['action']=='open', got[-1:] if got else got)
    add = [g[1] for g in got if g[0] == f'{ROOT}/parked/add']
    ok('Mở tay làn vào: báo máy chủ tạo lượt không thẻ (tính vào sức chứa)', len(add)==1 and add[0]['uid'].startswith('KT-') and add[0]['plate']=='59-X1 123.45' and 'tao luot khong the' in ''.join(srvlog), add)
    # mở tay làn ra cho một xe quẹt thẻ: máy chủ phải bỏ thẻ khỏi bãi, quẹt lại thẻ đó ở làn vào thì được vào (trước đây báo dup)
    card('in','C0:FF:EE:01'); await pg.wait_for_timeout(2500)
    got.clear(); await pg.click('.lane.out [data-act=manual]'); await pg.wait_for_timeout(400)
    await pg.select_option('#gf_reason','rfid')
    await pg.evaluate("(() => { const s = document.querySelector('#gf_key'); s.value = [...s.options].find(o => o.text.includes('C0:FF:EE:01')).value; s.dispatchEvent(new Event('change')); })()")
    await pg.click('#gOk'); await pg.wait_for_timeout(1500)
    cl = [g[1] for g in got if g[0] == f'{ROOT}/parked/close']; oc = [g[1] for g in got if g[0].endswith('/lane/out/cmd') and g[1].get('manual')]
    card('in','C0:FF:EE:01'); await pg.wait_for_timeout(2500); st5 = await pg.inner_text('.lane.in .lst')
    ok('Mở tay làn ra: lệnh kèm mã thẻ, máy chủ đóng lượt; quẹt lại thẻ đó ở làn vào được mời vào', len(cl)==1 and cl[0]['uid']=='C0:FF:EE:01' and oc and oc[0].get('uid')=='C0:FF:EE:01' and 'Mời xe vào' in st5, (cl, st5))
    # phím tắt F2
    await pg.keyboard.press('F2'); await pg.wait_for_timeout(400); t2 = await pg.inner_text('#gTitle') if await pg.evaluate("document.querySelector('#gDlg').open") else ''
    if t2: await pg.click('#gCancel')
    ok('Phím F2 mở hộp mở barie làn ra', 'ra' in t2.lower(), t2)
    # toàn màn hình
    await pg.click('[data-act=gate-kiosk]'); await pg.wait_for_timeout(400); navh = await pg.evaluate("getComputedStyle(document.querySelector('nav')).display")
    await pg.screenshot(path=_os.path.join(SHOTS, 'g4_kiosk.png'))
    await pg.click('[data-act=gate-kiosk]'); await pg.wait_for_timeout(300)
    ok('Chế độ toàn màn hình ẩn thanh bên', navh=='none', navh)
    # nhân viên: thử nhanh khi không nối phần cứng
    await pg.click('[data-act=gate-off]'); await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(500)
    await pg.fill('#loginForm [name=user]','phanquochuy'); await pg.fill('#loginForm [name=pw]','123456'); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1200)
    await pg.fill('#gf_openCash','0'); await pg.click('#gOk'); await pg.wait_for_timeout(1000)
    navok = await pg.is_visible('nav a[data-tab=may-giu-xe]')
    await pg.evaluate("location.hash='#may-giu-xe'"); await pg.wait_for_timeout(900)
    n0 = await pg.evaluate("document.querySelector('.gstat:nth-child(3) b').innerText")
    await pg.click('[data-act=gate-try][data-lane=in]'); await pg.wait_for_timeout(600); n1 = await pg.evaluate("document.querySelector('.gstat:nth-child(3) b').innerText")
    await pg.click('[data-act=gate-try][data-lane=out]'); await pg.wait_for_timeout(600); st4 = await pg.inner_text('.lane.out .lst')
    ok('Nhân viên dùng được máy giữ xe; nút thử nhanh tạo lượt vào/ra', navok and int(n1.split('/')[0]) == int(n0.split('/')[0]) + 1 and 'Mời xe ra' in st4, (n0, n1, st4))
    await pg.set_viewport_size({'width':390,'height':844}); await pg.wait_for_timeout(500)
    ov = await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"); await pg.screenshot(path=_os.path.join(SHOTS, 'g5_mobile.png'), full_page=True)
    ok('Điện thoại không tràn ngang', not ov, ov)
    ok('Không lỗi JS', not errs, errs)
    print(sum(res),'/',len(res)); await b.close()
asyncio.run(main())
srv.terminate(); print('SERVER LOG:', ''.join(srvlog[-8:]))
