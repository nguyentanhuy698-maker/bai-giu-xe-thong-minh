import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, json, re, time, os, subprocess, threading
import paho.mqtt.client as m
from playwright.async_api import async_playwright
B='http://localhost:8771/'; ROOT='x-da2'
CLOCK = """(() => { const RD = Date; const now = () => RD.now() + (+localStorage.getItem('__off') || 0);
  function D(...a) { if (!(this instanceof D)) return new RD(now()).toString(); return a.length ? new RD(...a) : new RD(now()); }
  D.prototype = RD.prototype; D.now = now; D.UTC = RD.UTC; D.parse = RD.parse; window.Date = D; })();"""
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:300], flush=True)
def mny(s):
    s=(s or '').strip(); v=int(re.sub(r'[^\d]','',s.split('\n')[0]) or 0); return -v if s.startswith(('−','-','Lỗ')) else v
XSS = '<img src=x onerror="window.__xss=1">'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME, args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=await b.new_context(viewport={'width':1366,'height':860}, accept_downloads=True); await ctx.add_init_script(CLOCK)
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B+'quan-ly.html'); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    T = lambda: pg.inner_text('#toast')
    async def login(u,pw,cash='0'):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]',pw); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1300)
      if await pg.evaluate("document.querySelector('#gDlg').open && document.querySelector('#gTitle').textContent==='Nhận ca'"): await pg.fill('#gf_openCash',cash); await pg.click('#gOk'); await pg.wait_for_timeout(1100)
    async def logout(): await pg.evaluate("document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(600)
    async def go(h,w=900): await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(w)
    async def closeshift(counted):
      await pg.evaluate("document.querySelector('nav [data-act=close-shift]').click()"); await pg.wait_for_timeout(400)
      await pg.fill('#gf_counted', str(counted)); await pg.fill('#gf_deposit','0'); await pg.check('#gf_ok'); await pg.click('#gOk'); await pg.wait_for_timeout(1000)
    # ===== X01 phân quyền: nhân viên gõ thẳng địa chỉ trang của quản lý =====
    await login('phanquochuy','123456','200000')
    bad=[]
    for h in ['thong-ke','nhan-dang','nhan-vien/ho-so','nhan-vien/bang-luong','nhan-vien/dang-ky','tai-chinh/bao-cao','tai-chinh/thu-chi','nhat-ky','cai-dat']:
      await go('#'+h, 500)
      vis = await pg.evaluate(f"(() => {{ const s=document.querySelector('section:not(.hidden)'); return s ? s.dataset.view : ''; }})()")
      leak = await pg.evaluate("(document.querySelector('#hrBody')||{}).innerText?.length || 0") + await pg.evaluate("(document.querySelector('#finBody')||{}).innerText?.length || 0")
      if vis != 'tong-quan' or leak: bad.append((h, vis, leak))
    ok('X01 Nhân viên gõ địa chỉ 9 trang của quản lý: đều bị chuyển về Tổng quan, không lộ số liệu', not bad, bad)
    # ===== X02 XSS ở ô ghi chú khoản chi của nhân viên =====
    await pg.click('[data-act=fin-staff-exp]:visible'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_amount','15000'); await pg.fill('#gf_note', XSS); await pg.click('#gOk'); await pg.wait_for_timeout(700)
    await logout(); await login('nguyentanhuy','admin123')
    await go('#tong-quan', 900); await go('#tai-chinh/thu-chi', 1000)
    # ===== X03 XSS ở tài sản, danh mục, khoản thu =====
    await go('#tai-chinh/tai-san', 800); await pg.click('[data-act=as-new]'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_name', XSS); await pg.fill('#gf_price','3600000'); await pg.click('#gOk'); await pg.wait_for_timeout(700)
    await go('#tai-chinh/danh-muc', 700); await pg.click('[data-act=cat-new]'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_name', XSS); await pg.click('#gOk'); await pg.wait_for_timeout(700)
    shown = await pg.evaluate("document.querySelector('#finBody').innerText.includes('<img src=x')")
    await go('#tong-quan', 900); await go('#tai-chinh/thu-chi', 900)
    x = await pg.evaluate("window.__xss || 0")
    ok('X02 Chèn mã HTML vào ghi chú chi từ két, tên tài sản, tên danh mục: hiện nguyên văn, không chạy', x == 0 and shown, (x, shown))
    # ===== X04 thuế 10% trong cài đặt tài chính =====
    await go('#tai-chinh/cai-dat', 700); await pg.fill('[name=finTax]','10'); await pg.click('#finSetForm button[type=submit]'); await pg.wait_for_timeout(600)
    await go('#tai-chinh/bao-cao', 1500)
    rows = await pg.eval_on_selector_all('.fin-table tbody tr', "rs=>rs.map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    get = lambda k: [r for r in rows if r[0].startswith(k)][0]
    rev = mny(get('Tổng doanh thu')[1]); tax = mny(get('Thuế')[1]); pbt = mny(get('Lợi nhuận trước thuế')[1]); net = mny(get('Lợi nhuận ròng')[1])
    ok('X04 Đặt thuế 10% doanh thu: dòng thuế = 10% doanh thu, lợi nhuận ròng = trước thuế − thuế', abs(tax - round(rev*0.1)) <= 1 and net == pbt - tax, (rev, tax, pbt, net))
    await go('#tai-chinh/cai-dat', 600); await pg.fill('[name=finTax]','0'); await pg.click('#finSetForm button[type=submit]'); await pg.wait_for_timeout(500)
    # ===== X05 chi tiền mặt két rồi kết ca: không xóa được khoản chi =====
    await go('#tai-chinh/thu-chi', 900); await pg.click('[data-act=fin-new][data-kind=expense]'); await pg.wait_for_timeout(300)
    await pg.select_option('#gf_cat','misc'); await pg.select_option('#gf_src','cash'); await pg.fill('#gf_amount','40000'); await pg.fill('#gf_note','Mua dây rút'); await pg.click('#gOk'); await pg.wait_for_timeout(800)
    await logout(); await login('phanquochuy','123456')
    await go('#tong-quan', 900); s = await pg.inner_text('#mySum'); must = mny(re.search(r'Tiền mặt phải có trong két\s*\n?\s*([\d\.]+đ)', s).group(1))
    await closeshift(must); await logout(); await login('nguyentanhuy','admin123'); await go('#tai-chinh/thu-chi', 1000)
    await pg.evaluate("[...document.querySelectorAll('#finBody tr')].find(r=>r.innerText.includes('Mua dây rút')).querySelector('[data-act=fin-del]').click()"); await pg.wait_for_timeout(500)
    t5 = await T(); still = await pg.evaluate("[...document.querySelectorAll('#finBody tr')].some(r=>r.innerText.includes('Mua dây rút'))")
    ok('X05 Khoản chi tiền mặt két đã qua kết ca: không cho xóa, giữ đúng số tiền két của ca cũ', 'không xóa được' in t5 and still, t5)
    # ===== X06 thẻ tháng hết hạn: khách mất thẻ phải trả phí gửi như vãng lai =====
    await go('#may-giu-xe', 900); await pg.evaluate("window.__rnd = Math.random; Math.random = () => 0.1"); await pg.click('[data-act=gate-try][data-lane=in]'); await pg.wait_for_timeout(600); await pg.evaluate("Math.random = window.__rnd")
    await go('#trong-bai', 900)
    uid = await pg.evaluate("(() => { const r=[...document.querySelectorAll('#t-park tr')].find(r=>r.innerText.includes('Thẻ tháng')); return r ? r.cells[1].innerText.trim() : ''; })()")
    if uid:
      await pg.evaluate(f"(() => {{ const c=JSON.parse(localStorage.bgx_cards); const k=c.find(x=>x.uid==='{uid}'); if (k) k.expires=Date.now()-86400000*3; localStorage.bgx_cards=JSON.stringify(c); }})()")
      await pg.reload(); await pg.wait_for_timeout(2500); await go('#trong-bai', 900)
      await pg.evaluate(f"[...document.querySelectorAll('#t-park tr')].find(r=>r.innerText.includes('{uid}')).querySelector('[data-act=lost]').click()"); await pg.wait_for_timeout(500)
      lt = await pg.inner_text('#gDlg'); pf = mny(re.search(r'Phí gửi xe\s*\n?\s*([\d\.]+đ)', lt).group(1)); await pg.screenshot(path=_os.path.join(SHOTS, 'x06_expired.png')); await pg.click('#gCancel')
      ok('X06 Thẻ tháng đã hết hạn, khách báo mất thẻ: tính phí gửi như xe vãng lai', pf > 0 and 'vãng lai' in lt, (uid, pf))
    else: ok('X06 Thẻ tháng đã hết hạn, khách báo mất thẻ: tính phí gửi như xe vãng lai', False, 'không có xe thẻ tháng trong bãi')
    # ===== X07 ranh giới ngày làm việc 6:00 =====
    await pg.evaluate("""(() => { const real=performance.timeOrigin+performance.now(); const t=new (Object.getPrototypeOf(new Date()).constructor)(real); t.setHours(5,50,0,0); if (t.getTime()>real) t.setDate(t.getDate()-1); localStorage.__off=String(t.getTime()-real); })()""")
    await pg.reload(); await pg.wait_for_timeout(2500)
    if await pg.evaluate("document.body.classList.contains('locked')"): await login('nguyentanhuy','admin123')
    await go('#tong-quan', 900); a = await pg.inner_text('#dutyText'); d1 = await pg.inner_text('#today')
    await pg.evaluate("localStorage.__off = String(+localStorage.__off + 20*60000)"); await pg.reload(); await pg.wait_for_timeout(2500)
    if await pg.evaluate("document.body.classList.contains('locked')"): await login('nguyentanhuy','admin123')
    await go('#tong-quan', 900); b2 = await pg.inner_text('#dutyText'); d2 = await pg.inner_text('#today')
    ok('X07 Ranh giới 6:00: lúc 05:50 vẫn là ca đêm của ngày hôm trước, 06:10 sang ca sáng ngày mới', 'Ca đêm' in a and 'Ca sáng' in b2 and d1 != d2, (a, b2, d1, d2))
    await pg.evaluate("localStorage.removeItem('__off')"); await pg.reload(); await pg.wait_for_timeout(2500)
    if await pg.evaluate("document.body.classList.contains('locked')"): await login('nguyentanhuy','admin123')
    # ===== X08 bãi đầy ở máy giữ xe =====
    await go('#may-giu-xe', 900); n = int((await pg.inner_text('.gstat:nth-child(3) b')).split('/')[0])
    await go('#cai-dat', 700); await pg.fill('#settingsForm [name=cap]', str(n)); await pg.click('#settingsForm button[type=submit]'); await pg.wait_for_timeout(700)
    if await pg.evaluate("document.querySelector('#cDlg').open"): await pg.click('#cOk'); await pg.wait_for_timeout(600)
    await go('#may-giu-xe', 900); await pg.click('[data-act=gate-try][data-lane=in]'); await pg.wait_for_timeout(600)
    st = await pg.inner_text('.lane.in .lst'); n2 = await pg.inner_text('.gstat:nth-child(3) b')
    await pg.screenshot(path=_os.path.join(SHOTS, 'x08_full.png'))
    ok('X08 Bãi đầy (sức chứa = số xe đang gửi): làn vào từ chối, số xe không tăng', 'Bãi đầy' in st and n2.startswith(f'{n}/'), (st, n2))
    await go('#cai-dat', 700); await pg.fill('#settingsForm [name=cap]', '50'); await pg.click('#settingsForm button[type=submit]'); await pg.wait_for_timeout(600)
    if await pg.evaluate("document.querySelector('#cDlg').open"): await pg.click('#cOk'); await pg.wait_for_timeout(600)
    # ===== X09 sai địa chỉ broker =====
    await go('#may-giu-xe', 800); await pg.click('[data-act=gate-cfg]'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_url','ws://127.0.0.1:1'); await pg.fill('#gf_root', ROOT); await pg.click('#gOk'); await pg.wait_for_timeout(400)
    await pg.click('[data-act=gate-on]'); await pg.wait_for_timeout(2500); e9 = await pg.inner_text('.gate-src')
    ok('X09 Sai địa chỉ broker: báo lỗi kết nối rõ ràng, không treo trang', 'Lỗi kết nối' in e9, e9.split('\n')[0])
    # ===== X10 MQTT: thẻ quẹt vào 2 lần, thẻ ra không có lượt vào, thẻ tháng ra =====
    srv=subprocess.Popen([__import__('sys').executable,''+_os.path.join(REPO,'wokwi','server_mock.py')+''], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, env={**os.environ,'MQTT_BROKER':'127.0.0.1','TOPIC_ROOT':ROOT})
    esp=m.Client(m.CallbackAPIVersion.VERSION2, client_id='x-esp'); esp.connect('127.0.0.1',1883); esp.loop_start()
    card = lambda lane, uid: esp.publish(f'{ROOT}/lane/{lane}/card', json.dumps({'uid':uid,'lane':lane,'ms':1}))
    await pg.click('[data-act=gate-cfg]'); await pg.wait_for_timeout(300); await pg.fill('#gf_url','ws://127.0.0.1:8090'); await pg.click('#gOk'); await pg.wait_for_timeout(300)
    await pg.click('[data-act=gate-on]'); await pg.wait_for_timeout(2000)
    # tab thứ hai cùng nối broker (kiểm tra không ghi trùng)
    pg2 = await ctx.new_page(); await pg2.goto(B+'quan-ly.html'); await pg2.wait_for_timeout(2500)
    if await pg2.evaluate("document.body.classList.contains('locked')"):
      await pg2.fill('#loginForm [name=user]','votruongthuyduong'); await pg2.fill('#loginForm [name=pw]','admin123'); await pg2.click('#loginForm button[type=submit]'); await pg2.wait_for_timeout(1200)
    await pg2.evaluate("location.hash='#may-giu-xe'"); await pg2.wait_for_timeout(800); await pg2.click('[data-act=gate-on]'); await pg2.wait_for_timeout(2000)
    ev0 = len(json.loads(await pg.evaluate("localStorage.bgx_events || '[]'")))
    card('in','A3:4F:19:7C'); await pg.wait_for_timeout(2200); card('in','A3:4F:19:7C'); await pg.wait_for_timeout(2200)
    st_dup = await pg.inner_text('.lane.in .lst')
    card('out','FF:FF:FF:01'); await pg.wait_for_timeout(2200); st_no = await pg.inner_text('.lane.out .lst')
    card('out','A3:4F:19:7C'); await pg.wait_for_timeout(2200); st_m = await pg.inner_text('.lane.out .lst'); pr_m = await pg.inner_text('.lane.out .price b')
    await pg.screenshot(path=_os.path.join(SHOTS, 'x10_mqtt.png'), full_page=True)
    ev = json.loads(await pg.evaluate("localStorage.bgx_events || '[]'"))[ev0:]
    ok('X10 Phần cứng: thẻ quẹt vào lần 2 khi xe còn trong bãi bị từ chối', 'Thẻ đang có xe' in st_dup, st_dup)
    ok('X11 Phần cứng: thẻ không có lượt vào quẹt ở làn ra bị từ chối', 'không có lượt vào' in st_no, st_no)
    ok('X12 Phần cứng: thẻ tháng ra không thu tiền', 'Mời xe ra' in st_m and 'Thẻ tháng' in pr_m, (st_m, pr_m))
    kinds = [e['type'] for e in ev]
    ok('X13 Hai thẻ trình duyệt cùng nối phần cứng: mỗi lượt chỉ ghi một lần', kinds.count('in') == 1 and kinds.count('out') == 1, kinds)
    await pg2.close(); esp.loop_stop(); srv.terminate()
    await pg.click('[data-act=gate-off]'); await pg.wait_for_timeout(300)
    # ===== X14 mô phỏng + nhân viên đóng lượt "khách mất thẻ" cho xe của mô phỏng: xe không hiện lại =====
    await pg.evaluate("localStorage.removeItem('bgx_events'); localStorage.removeItem('bgx_parked')")
    sim = await ctx.new_page(); await sim.goto(B+'index.html'); await sim.wait_for_timeout(6000)
    await pg.reload(); await pg.wait_for_timeout(2500)
    if await pg.evaluate("document.body.classList.contains('locked')"): await login('nguyentanhuy','admin123')
    await go('#trong-bai', 1200)
    r0 = await pg.evaluate("(() => { const r=document.querySelector('#t-park tr'); return r ? [r.cells[1].innerText.trim(), document.querySelectorAll('#t-park tr').length] : null; })()")
    await pg.evaluate("document.querySelector('#t-park [data-act=lost]').click()"); await pg.wait_for_timeout(500)
    await pg.check('#gf_checked'); await pg.click('#gOk'); await pg.wait_for_timeout(900)
    await sim.wait_for_timeout(9000); await go('#tong-quan', 500); await go('#trong-bai', 1200)
    back = await pg.evaluate(f"[...document.querySelectorAll('#t-park tr')].some(r=>r.innerText.includes('{r0[0]}'))")
    ok('X14 Đóng lượt "khách mất thẻ" cho xe của trang mô phỏng: xe không hiện lại trong bãi', r0 and not back, (r0, back))
    await sim.close()
    # ===== X16 cùng tài khoản đăng nhập ở thẻ thứ hai: thẻ cũ tự đăng xuất, thẻ mới vẫn dùng được =====
    p3 = await ctx.new_page(); await p3.goto(B+'quan-ly.html'); await p3.wait_for_timeout(2500)
    await p3.fill('#loginForm [name=user]','nguyentanhuy'); await p3.fill('#loginForm [name=pw]','admin123'); await p3.click('#loginForm button[type=submit]'); await p3.wait_for_timeout(1200)
    await pg.evaluate("location.hash='#tong-quan'"); await pg.wait_for_timeout(1500); await p3.wait_for_timeout(1500)
    old_locked = await pg.evaluate("document.body.classList.contains('locked')"); new_ok = not await p3.evaluate("document.body.classList.contains('locked')")
    await p3.evaluate("location.hash='#nhat-ky'"); await p3.wait_for_timeout(800); still = not await p3.evaluate("document.body.classList.contains('locked')")
    ok('X16 Cùng tài khoản đăng nhập ở thẻ khác: thẻ cũ đăng xuất một lần, thẻ mới vẫn dùng được', old_locked and new_ok and still, (old_locked, new_ok, still))
    await p3.close()
    ok('X15 Không lỗi JavaScript trong toàn bộ các tình huống trên', not errs, errs)
    print(sum(res),'/',len(res)); await b.close()
asyncio.run(main())
