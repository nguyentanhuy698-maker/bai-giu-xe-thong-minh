import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, re, json
from playwright.async_api import async_playwright
B='http://localhost:8771/quan-ly.html'
def mny(s):
    s=s.strip(); neg = s.startswith('−') or s.startswith('-') or s.startswith('Lỗ')
    v=int(re.sub(r'[^\d]','',s.split('\n')[0]) or 0); return -v if neg else v
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:400])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    ctx=await b.new_context(viewport={'width':1440,'height':900}, device_scale_factor=1.25, accept_downloads=True)
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.evaluate("window.print = () => { window.__printed = (window.__printed||0)+1; }")
    async def login(u,pw):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]',pw); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1200)
    async def logout():
      await pg.evaluate("document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(600)
    async def go(h, w=1200): await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(w)
    async def finrows():
      rows = await pg.eval_on_selector_all('.fin-table tbody tr', "rs=>rs.map(r=>[...r.cells].map(c=>c.innerText.trim()))")
      d = {r[0].split('\n')[0]: r[1:] for r in rows if len(r) > 1}
      class D(dict):
        def __getitem__(self, k):
          for kk, v in self.items():
            if kk == k or kk.startswith(k + ' '): return v
          raise KeyError(k)
      return D(d)
    async def setmonth(mk):
      await pg.evaluate(f"(() => {{ const i=document.querySelector('#f-finm'); i.value='{mk}'; i.dispatchEvent(new Event('change')); }})()"); await pg.wait_for_timeout(1200)
    T = lambda: pg.inner_text('#toast')
    cur = await pg.evaluate("(() => { const d=new Date(); if (d.getHours()<6) d.setDate(d.getDate()-1); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0'); })()")
    y,m = map(int, cur.split('-')); pm = f"{y if m>1 else y-1}-{(m-1 if m>1 else 12):02d}"
    # nhân viên nhận ca, đọc tiền phải có trong két
    await login('phanquochuy','123456'); await pg.fill('#gf_openCash','200000'); await pg.click('#gOk'); await pg.wait_for_timeout(1200)
    sumtxt = await pg.inner_text('#mySum'); mustA = mny(re.search(r'Tiền mặt phải có trong két\s*\n?\s*([\d\.]+đ)', sumtxt).group(1))
    # nhân viên ghi khoản chi từ két 20.000đ
    await pg.click('[data-act=fin-staff-exp]:visible'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_amount','20000'); await pg.fill('#gf_note','Mua băng keo dán biển báo'); await pg.screenshot(path=_os.path.join(SHOTS, 'f2_staff_exp.png')); await pg.click('#gOk'); await pg.wait_for_timeout(800)
    st = await T(); sumtxt = await pg.inner_text('#mySum'); mustA2 = mny(re.search(r'Tiền mặt phải có trong két\s*\n?\s*([\d\.]+đ)', sumtxt).group(1))
    ok('Nhân viên ghi chi từ két, két giảm 20.000đ, chờ duyệt', 'chờ quản lý duyệt' in st and mustA - mustA2 == 20000, (st, mustA, mustA2))
    # nhân viên gõ #tai-chinh
    await go('#tai-chinh'); vis = await pg.evaluate("!document.querySelector('[data-view=tai-chinh]').classList.contains('hidden')"); body = await pg.inner_text('#finBody'); tt = await T()
    ok('Nhân viên gõ #tai-chinh không thấy số liệu', not vis and body.strip()=='' and 'không có quyền' in tt and 'tong-quan' in pg.url, (vis, len(body), tt, pg.url))
    navfin = await pg.evaluate("getComputedStyle(document.querySelector('nav a[data-tab=tai-chinh]')).display")
    ok('Nhân viên không thấy mục Tài chính ở thanh bên', navfin=='none', navfin)
    await logout()
    # quản lý
    await login('nguyentanhuy','admin123'); await go('#tong-quan')
    todo = await pg.inner_text('#decList'); ok('Hộp Cần tôi quyết có khoản chi từ két chờ duyệt', 'Chi từ két' in todo and 'chi 20.000đ từ két' in todo, todo[:200])
    # 1 doanh thu = thống kê
    await go('#thong-ke'); await pg.click('#f-period button[data-v=month]'); await pg.wait_for_timeout(800)
    srows = await pg.eval_on_selector_all('#t-stat tr', "rs=>rs.map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    stat = {r[0]: mny(r[8]) for r in srows}
    await go('#tai-chinh/bao-cao', 2000)
    fr = await finrows(); revN = mny(fr['Tổng doanh thu'][0]) - mny(fr['Thu khác (nhập tay)'][0]); revP = mny(fr['Tổng doanh thu'][1]) - mny(fr['Thu khác (nhập tay)'][1])
    lab = lambda mk: f"Tháng {int(mk.split('-')[1])}/{mk.split('-')[0]}"
    ok('Doanh thu tháng = tổng các ngày trong Thống kê (tháng này và tháng trước)', revN == stat[lab(cur)] and revP == stat[lab(pm)], (revN, stat.get(lab(cur)), revP, stat.get(lab(pm))))
    # 2 nhân sự = bảng lương + bảo hiểm
    await go(f'#nhan-vien/bang-luong', 1500)
    await pg.evaluate(f"(() => {{ const i=document.querySelector('#f-paym'); i.value='{pm}'; i.dispatchEvent(new Event('change')); }})()"); await pg.wait_for_timeout(1200)
    prow = await pg.eval_on_selector_all('#hrBody table tbody tr', "rs=>rs.map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    payTot = mny([r for r in prow if r[0]=='Tổng'][0][1]); bases = {r[0].split('\n')[0].rsplit(' ',1)[0].strip(): mny(r[4]) for r in prow if r[0]!='Tổng'}; print('bases', bases)
    await go('#nhan-vien/ho-so', 1200)
    hrows = await pg.eval_on_selector_all('#hrBody table tbody tr', "rs=>rs.map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    offi = {r[0].split('\n')[1]: r[4].startswith('Chính thức') for r in hrows}
    insExp = round(sum(v for k,v in bases.items() if offi.get(k)) * 0.215)
    await go('#tai-chinh/bao-cao', 1500); fr = await finrows()
    payL = mny(fr['Lương theo Bảng lương'][1]); insL = mny([v for k,v in fr.items() if k.startswith('Bảo hiểm')][0][1]); labL = mny(fr['Cộng chi phí nhân sự'][1])
    ok('Chi phí nhân sự = Bảng lương + bảo hiểm (tháng trước)', payL == payTot and abs(insL - insExp) <= 1 and labL == payL + insL, (payL, payTot, insL, insExp, labL))
    # 3 chi 50.000đ tiền mặt từ két
    net1 = mny(fr['Lợi nhuận ròng'][0])
    await go('#tai-chinh/thu-chi', 1200)
    await pg.click('[data-act=fin-new][data-kind=expense]'); await pg.wait_for_timeout(300)
    await pg.select_option('#gf_cat', 'misc'); await pg.select_option('#gf_src', 'cash'); await pg.fill('#gf_amount', '50000'); await pg.fill('#gf_note', 'Mua bóng đèn thay ở lối vào')
    await pg.screenshot(path=_os.path.join(SHOTS, 'f3_admin_cash.png')); await pg.click('#gOk'); await pg.wait_for_timeout(900)
    await go('#tai-chinh/bao-cao', 1500); fr = await finrows(); net2 = mny(fr['Lợi nhuận ròng'][0])
    # duyệt / từ chối: từ chối khoản 20k -> chuyển sang két thiếu, lợi nhuận không đổi
    await go('#tai-chinh/thu-chi', 1200); await pg.screenshot(path=_os.path.join(SHOTS, 'f4_entries.png'), full_page=True)
    short1 = None
    await go('#tai-chinh/bao-cao', 1200); fr = await finrows(); short1 = mny(fr['Tiền két thiếu chưa thu hồi'][0]); netA = mny(fr['Lợi nhuận ròng'][0])
    await go('#tai-chinh/thu-chi', 1200)
    btn = await pg.query_selector_all('[data-act=fin-reject]')
    # tìm nút từ chối của khoản 20.000đ
    await pg.evaluate("[...document.querySelectorAll('#finBody tr')].find(r=>r.innerText.includes('20.000đ') && r.querySelector('[data-act=fin-reject]')).querySelector('[data-act=fin-reject]').click()"); await pg.wait_for_timeout(300)
    await pg.fill('#cReason', 'Không có hóa đơn'); await pg.click('#cOk'); await pg.wait_for_timeout(900)
    await go('#tai-chinh/bao-cao', 1200); fr = await finrows(); short2 = mny(fr['Tiền két thiếu chưa thu hồi'][0]); netB = mny(fr['Lợi nhuận ròng'][0])
    ok('Từ chối khoản chi từ két: chuyển sang tiền két thiếu, lợi nhuận không đổi', short2 - short1 == 20000 and netA == netB, (short1, short2, netA, netB))
    await logout()
    await login('phanquochuy','123456'); await pg.wait_for_timeout(500)
    sumtxt = await pg.inner_text('#mySum'); mustB = mny(re.search(r'Tiền mặt phải có trong két\s*\n?\s*([\d\.]+đ)', sumtxt).group(1))
    await pg.screenshot(path=_os.path.join(SHOTS, 'f5_staff_after.png'))
    ok('Chi 50.000đ tiền mặt: két giảm 50.000đ và lợi nhuận giảm 50.000đ', mustA2 - mustB == 50000 and net1 - net2 == 50000, (mustA2, mustB, net1, net2))
    await logout(); await login('nguyentanhuy','admin123')
    # 4 tài sản 3.6tr / 36 tháng
    await go('#tai-chinh/tai-san', 1200); await pg.click('[data-act=as-new]'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_name', 'Camera giám sát toàn bãi'); await pg.fill('#gf_price', '3600000'); await pg.fill('#gf_months', '36'); note = await pg.inner_text('#asPer'); await pg.click('#gOk'); await pg.wait_for_timeout(900)
    arow = await pg.evaluate("[...document.querySelectorAll('#finBody tr')].find(r=>r.innerText.includes('Camera giám sát toàn bãi')).innerText")
    ok('Tài sản 3.600.000đ, 36 tháng: khấu hao 100.000đ/tháng', '100.000đ' in note and '100.000đ' in arow, (note, arow.replace('\t',' | ')))
    await pg.screenshot(path=_os.path.join(SHOTS, 'f6_assets.png'), full_page=True)
    # 5 tính thử không đổi cài đặt
    before = await pg.evaluate("JSON.stringify([localStorage.bgx_settings, localStorage.bgx_prices])")
    await go('#tai-chinh/bao-cao', 1500); out0 = await pg.inner_text('#sm-out')
    await pg.fill('#sm-price', '5000'); await pg.fill('#sm-turns', '150'); await pg.fill('#sm-staff', '4'); await pg.wait_for_timeout(300); out1 = await pg.inner_text('#sm-out')
    await pg.screenshot(path=_os.path.join(SHOTS, 'f7_sim.png'), full_page=True)
    after = await pg.evaluate("JSON.stringify([localStorage.bgx_settings, localStorage.bgx_prices])")
    await go('#cai-dat', 800); day = await pg.evaluate("document.querySelector('#settingsForm').day.value")
    ok('Ô Tính thử đổi kết quả nhưng không đổi cài đặt giá', out0 != out1 and before == after and day == '3000', (out1.replace('\n',' ')[:160], before==after, day))
    # 6 chốt tháng
    await go('#tai-chinh/bao-cao', 1500); await pg.click('[data-act=fin-close]'); await pg.wait_for_timeout(400); t1 = await T()
    ok('Tháng này chưa chốt lương thì không chốt tài chính được', 'Chốt lương' in t1, t1)
    await setmonth(pm); await pg.click('[data-act=fin-close]'); await pg.wait_for_timeout(400); await pg.click('#cOk'); await pg.wait_for_timeout(1200)
    pill = await pg.inner_text('#finBody .toolbar')
    await go('#tai-chinh/thu-chi', 1000); dis = await pg.evaluate("[...document.querySelectorAll('[data-act=fin-new]')].every(b=>b.disabled)")
    ok('Chốt tháng trước được (lương đã chốt), sau đó khóa thêm khoản', 'Đã chốt tài chính' in pill and dis, (pill.replace('\n',' '), dis))
    await go('#nhan-vien/bang-luong', 1200)
    await pg.evaluate(f"(() => {{ const i=document.querySelector('#f-paym'); i.value='{pm}'; i.dispatchEvent(new Event('change')); }})()"); await pg.wait_for_timeout(1000)
    await pg.click('[data-act=pay-reopen]'); await pg.wait_for_timeout(400); t2 = await T()
    ok('Đã chốt tài chính thì không mở chốt lương được', 'Mở chốt tài chính trước' in t2, t2)
    await go('#tai-chinh/bao-cao', 1200); await setmonth(pm); await pg.click('[data-act=fin-reopen]'); await pg.wait_for_timeout(400); await pg.click('#cOk'); await pg.wait_for_timeout(300); e1 = 'cần lý do' if await pg.evaluate("document.querySelector('#cDlg').open && document.querySelector('#cReason').required") else ''
    await pg.fill('#cReason', 'Bổ sung hóa đơn nước'); await pg.click('#cOk'); await pg.wait_for_timeout(1200); pill2 = await pg.inner_text('#finBody .toolbar')
    ok('Mở chốt phải có lý do', 'lý do' in e1 and 'Chưa chốt' in pill2, (e1, pill2.replace('\n',' ')))
    # 7 xuất Excel 2 sheet (CSV dự phòng vì CDN bị chặn) + in A4
    async with pg.expect_download() as d1:
      await pg.click('[data-act=fin-export]')
    dl = await d1.value; await pg.wait_for_timeout(800)
    xl = await pg.evaluate("!!window.XLSX")
    await pg.click('[data-act=fin-print]'); await pg.wait_for_timeout(300)
    pa = await pg.evaluate("document.querySelector('#printArea').innerText"); ps = await pg.evaluate("document.querySelector('#pageSize').textContent")
    ok('Xuất Excel và in A4', dl.suggested_filename.startswith('tai-chinh-') and 'Báo cáo lãi lỗ' in pa and 'A4' in ps, (dl.suggested_filename, xl, ps))
    # 8 nhật ký
    await go('#nhat-ky', 1000); au = await pg.inner_text('main')
    ok('Nhật ký ghi thao tác tài chính', all(x in au for x in ['Chi từ két', 'Thêm khoản chi', 'Thêm tài sản', 'Chốt tài chính', 'Mở chốt tài chính', 'Từ chối khoản chi']))
    # mobile
    await pg.set_viewport_size({'width':390,'height':844}); await go('#tai-chinh/bao-cao', 1500)
    ov = await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"); await pg.screenshot(path=_os.path.join(SHOTS, 'f8_mobile.png'), full_page=True)
    ok('Điện thoại 390 px không tràn ngang', not ov, ov)
    ok('Không lỗi JS', not errs, errs)
    print(sum(res), '/', len(res))
    await b.close()
asyncio.run(main())
