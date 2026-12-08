import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, json
from playwright.async_api import async_playwright
exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'sc_test.py'),encoding='utf-8').read().split('res=[]')[0])
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:300])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    ctx=await b.new_context(viewport={'width':1366,'height':860}); await ctx.add_init_script(CLOCK); pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    T = lambda: pg.inner_text('#toast')
    async def login(u,pw,cash=True):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]',pw); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1300)
      if await pg.evaluate("document.querySelector('#gDlg').open"): await pg.fill('#gf_openCash','0'); await pg.click('#gOk'); await pg.wait_for_timeout(1200)
    async def logout(): await pg.evaluate("document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(600)
    # ===== quản lý =====
    await login('nguyentanhuy','admin123'); await pg.evaluate("location.hash='#tong-quan'"); await pg.wait_for_timeout(1200)
    duty = await pg.evaluate("!document.querySelector('#dutyBanner').classList.contains('hidden')"); dtxt = await pg.inner_text('#dutyBanner') if duty else ''
    ok('Thanh đỏ khi không ai đang trực, có nút gọi người theo lịch', duty and 'Không có ai đang trực' in dtxt and 'Gọi' in dtxt, dtxt.replace('\n',' ')[:200])
    items = await pg.eval_on_selector_all('#decList li .dec-kind', "e=>e.map(x=>x.innerText)"); n0 = int(await pg.inner_text('#decN') or 0)
    await pg.screenshot(path=_os.path.join(SHOTS, 'u1_admin.png'), full_page=True)
    ok('Hộp "Cần tôi quyết" gom việc từ nhiều mục', n0 >= 4 and {'Nghỉ phép','Tăng ca','Chi từ két'} <= set(items), (n0, sorted(set(items))))
    todo = await pg.inner_text('#opsTodo')
    ok('Danh sách việc gộp: có việc từ Nhân sự, không lặp việc cần duyệt', 'Hợp đồng hết hạn' in todo and 'chờ duyệt' not in todo and 'lệch tiền' not in todo, todo.replace('\n',' | ')[:250])
    # duyệt tăng ca ngay tại chỗ
    await pg.evaluate("[...document.querySelectorAll('#decList li')].find(l=>l.innerText.includes('Tăng ca')).querySelector('[data-act=ot-ok]').click()"); await pg.wait_for_timeout(800)
    if await pg.evaluate("document.querySelector('#cDlg').open"): await pg.click('#cOk'); await pg.wait_for_timeout(800)
    ots = json.loads(await pg.evaluate("localStorage.bgx_ot")); pend = [o for o in ots if o['status']=='pending']
    n1 = int(await pg.inner_text('#decN') or 0); still = 'Tăng ca' in await pg.inner_text('#decList')
    ok('Duyệt tăng ca ngay trên Tổng quan, việc biến khỏi hộp', not pend and n1 == n0 - 1 and not still and 'tong-quan' in pg.url, (len(pend), n0, n1))
    # từ chối đơn nghỉ: hỏi lý do
    await pg.evaluate("[...document.querySelectorAll('#decList li')].find(l=>l.innerText.includes('Nghỉ phép')).querySelector('[data-act=leave-no]').click()"); await pg.wait_for_timeout(500)
    dlg = await pg.evaluate("document.querySelector('#cDlg').open || document.querySelector('#gDlg').open")
    if await pg.evaluate("document.querySelector('#cDlg').open"): await pg.fill('#cReason','Thiếu người hôm đó'); await pg.click('#cOk')
    else: await pg.fill('#gDlg textarea','Thiếu người hôm đó'); await pg.click('#gOk')
    await pg.wait_for_timeout(900); lv = json.loads(await pg.evaluate("localStorage.bgx_leaves")); n2 = int(await pg.inner_text('#decN') or 0)
    ok('Từ chối đơn nghỉ ngay tại chỗ (có hỏi lý do)', dlg and not [l for l in lv if l['status']=='pending'] and n2 == n1 - 1, (n1, n2))
    await logout()
    # ===== nhân viên ở chốt =====
    await login('phanquochuy','123456'); await pg.evaluate("location.hash='#tong-quan'"); await pg.wait_for_timeout(1000)
    bvis = await pg.is_visible('#booth'); mvis = await pg.is_visible('#manualCard'); csoon = await pg.is_visible('#closeSoon')
    plate = await pg.evaluate("JSON.stringify(null)")
    pl = await pg.evaluate("(() => { const r=[...document.querySelectorAll('#booth')]; return 1; })()")
    await pg.evaluate("location.hash='#trong-bai'"); await pg.wait_for_timeout(800); first = await pg.evaluate("document.querySelector('#t-park tr td .plate').innerText.replace(/\\s+/g,' ')"); await pg.evaluate("location.hash='#tong-quan'"); await pg.wait_for_timeout(800)
    digits = ''.join(ch for ch in first.split(' ')[-1] if ch.isdigit())[:3]
    await pg.fill('#boothQ', digits); await pg.wait_for_timeout(300); resN = await pg.evaluate("document.querySelectorAll('#boothRes [data-act=lost]').length")
    await pg.screenshot(path=_os.path.join(SHOTS, 'u2_booth.png'), full_page=True)
    await pg.click('#boothRes [data-act=lost]'); await pg.wait_for_timeout(500); lt = await pg.inner_text('#gTitle'); await pg.click('#gCancel')
    ok('Màn hình chốt: gõ vài số biển là thấy xe, bấm Khách mất thẻ ngay tại chỗ', bvis and not mvis and resN >= 1 and 'mất thẻ' in lt.lower(), (digits, resN, lt))
    await pg.click('#booth [data-act=manual][data-lane=in]'); await pg.wait_for_timeout(400); mt = await pg.inner_text('#gTitle'); await pg.click('#gCancel')
    ok('Nút lớn Mở barie vào hoạt động', 'barie' in mt.lower(), mt)
    # ca đổi lúc 6, 14, 22 giờ; nút chỉ nổi khi còn ≤ 30 phút là hết ca, nên kết quả mong đợi tùy giờ chạy bài
    lt_ = __import__('time').localtime(); phut = lt_.tm_hour * 60 + lt_.tm_min
    gan_het = min((b - phut - 1) % 1440 + 1 for b in (360, 840, 1320)) <= 30   # đúng phút đổi ca: ca mới còn 480 phút
    ok('Nút Kết ca chỉ nổi khi còn ≤ 30 phút là hết ca', csoon == gan_het, (csoon, 'gần hết ca' if gan_het else 'chưa gần hết ca'))
    # gần hết ca: chỉnh đồng hồ đến 20 phút trước khi hết ca đang mở
    await pg.evaluate("""(() => { const o=JSON.parse(localStorage.bgx_shift_open); const end=o.day0+(o.k+1)*8*3600000; const real=performance.timeOrigin+performance.now(); localStorage.__off=String(end-20*60000-real); })()""")
    await pg.evaluate("location.hash='#trong-bai'"); await pg.wait_for_timeout(300); await pg.evaluate("location.hash='#tong-quan'"); await pg.wait_for_timeout(800)
    cs2 = await pg.is_visible('#closeSoon'); be = await pg.inner_text('#boothEnd')
    ok('Còn 30 phút là hết ca thì nút Kết ca hiện ở đầu trang', cs2 and 'Còn' in be, be)
    # điện thoại
    await pg.set_viewport_size({'width':390,'height':844}); await pg.wait_for_timeout(500)
    ov1 = await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"); await pg.screenshot(path=_os.path.join(SHOTS, 'u3_booth_m.png'), full_page=True)
    await pg.evaluate("location.hash='#trong-bai'"); await pg.wait_for_timeout(800)
    r = await pg.evaluate("(() => { const b=document.querySelector('#t-park [data-act=lost]').getBoundingClientRect(); return [Math.round(b.left), Math.round(b.right), innerWidth]; })()")
    ov2 = await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"); await pg.screenshot(path=_os.path.join(SHOTS, 'u4_parked_m.png'), full_page=True)
    ok('Điện thoại: Xe trong bãi dạng thẻ, nút Khách mất thẻ luôn thấy, không tràn ngang', r[1] <= r[2] and not ov1 and not ov2, (r, ov1, ov2))
    await logout(); await login('nguyentanhuy','admin123'); await pg.evaluate("location.hash='#tong-quan'"); await pg.wait_for_timeout(1000)
    ov3 = await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"); await pg.screenshot(path=_os.path.join(SHOTS, 'u5_admin_m.png'), full_page=True)
    ok('Điện thoại: Tổng quan quản lý không tràn ngang', not ov3, ov3)
    ok('Không lỗi JS', not errs, errs)
    print(sum(res),'/',len(res)); await b.close()
asyncio.run(main())
