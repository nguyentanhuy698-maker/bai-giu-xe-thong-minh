import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, re, json
from playwright.async_api import async_playwright
B='http://localhost:8771/quan-ly.html'
DAY=86400000
CLOCK = """(() => { const RD = Date; const now = () => RD.now() + (+localStorage.getItem('__off') || 0);
  function D(...a) { if (!(this instanceof D)) return new RD(now()).toString(); return a.length ? new RD(...a) : new RD(now()); }
  D.prototype = RD.prototype; D.now = now; D.UTC = RD.UTC; D.parse = RD.parse; window.Date = D; })();"""
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:500])
def check_hard(ls, wk):
    sched=json.loads(ls['bgx_sched']); s=sched[str(wk)]; roster=json.loads(ls['bgx_roster']); leaves=json.loads(ls.get('bgx_leaves','[]')); profs={p['user']:p for p in json.loads(ls['bgx_profiles'])}
    a={c:(s['draft'].get(c) or {}).get('u','') for c in [f'{i}|{k}' for i in range(7) for k in range(3)]}
    pins=s.get('pins',{})
    def get(d,k):
        i=round((d-wk)/DAY)
        if 0<=i<7: return a[f'{i}|{k}']
        return (roster.get(str(d)) or ['','',''])[k]
    bad=[]
    for c,u in a.items():
        if not u or c in pins: continue
        i,k=map(int,c.split('|')); d=wk+i*DAY; p=profs[u]
        if p['status']!='active': bad.append((c,u,'status'))
        if (s['regs'].get(u,{}).get('c',{}).get(c) or 'busy')=='busy': bad.append((c,u,'Bận'))
        for l in leaves:
            if l['user']==u and l['status']=='approved' and l['from']<=d<=l['to'] and (l.get('shift') is None or l['shift']==k): bad.append((c,u,'nghỉ'))
        pv=(d,k-1) if k>0 else (d-DAY,2); nx=(d,k+1) if k<2 else (d+DAY,0)
        if get(*pv)==u or get(*nx)==u: bad.append((c,u,'liền ca'))
        if sum(1 for x in a.values() if x==u)>6: bad.append((c,u,'>6'))
        if k==2:
            run=1; x=d-DAY
            while get(x,2)==u: run+=1; x-=DAY
            x=d+DAY
            while get(x,2)==u: run+=1; x+=DAY
            if run>3: bad.append((c,u,'đêm'))
    return bad, a
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    ctx=await b.new_context(viewport={'width':1440,'height':900}, device_scale_factor=1.25); await ctx.add_init_script(CLOCK)
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    # đặt đồng hồ: thứ Ba tuần này 10:00 (trước hạn chót)
    await pg.evaluate("""() => { const real = performance.timeOrigin + performance.now(); const t = new (Object.getPrototypeOf(new Date()).constructor)(real); const wd=(t.getDay()+6)%7; t.setDate(t.getDate()-wd+1); t.setHours(10,0,0,0); localStorage.setItem('__off', String(t.getTime()-real)); }""")
    await pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('bgx_')).forEach(k=>localStorage.removeItem(k)); sessionStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(3000)
    LS = lambda: pg.evaluate("Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)]))")
    async def login(u,pw):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]',pw); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1300)
      if await pg.evaluate("document.querySelector('#gDlg').open && document.querySelector('#gTitle').textContent==='Nhận ca'"):
        await pg.click('#gCancel'); await pg.wait_for_timeout(300); return False
      return True
    async def logout():
      await pg.evaluate("document.querySelector('nav [data-act=logout]') && document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(500)
    async def go(h, w=1200): await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(w)
    T = lambda: pg.inner_text('#toast')
    ls = await LS(); sched=json.loads(ls['bgx_sched']); wk=max(int(k) for k in sched); s=sched[str(wk)]
    print('tuần đăng ký', wk, s['status'], 'regs', list(s['regs']))
    # nhân viên đăng ký: An (bán thời gian, tối thiểu 3) — nhân viên trực nhưng không mở ca được nên đăng nhập sẽ hỏi nhận ca; hủy => không vào. Dùng cách: mở ca rồi vào.
    async def staff_in(u):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]','123456'); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1200)
      if await pg.evaluate("document.querySelector('#gDlg').open"): await pg.fill('#gf_openCash','0'); await pg.click('#gOk'); await pg.wait_for_timeout(1200)
    async def staff_out():
      # kết ca để người sau nhận ca
      await pg.evaluate("document.querySelector('[data-act=close-shift]').click()"); await pg.wait_for_timeout(400)
      await pg.fill('#gf_counted','0'); await pg.fill('#gf_deposit','0'); await pg.check('#gf_ok'); await pg.click('#gOk'); await pg.wait_for_timeout(1000)
    await staff_in('nguyentanan'); await go('#cua-toi', 1200)
    await pg.screenshot(path=_os.path.join(SHOTS, 's1_reg_empty.png'), full_page=True)
    sels = await pg.query_selector_all('[data-act-change="sr-cell"]')
    await sels[0].select_option('want'); await sels[4].select_option('can')
    await pg.click('[data-act=sr-submit]'); await pg.wait_for_timeout(500); t1 = await T()
    await (await pg.query_selector_all('[data-act-change="sr-cell"]'))[9].select_option('want')
    await pg.screenshot(path=_os.path.join(SHOTS, 's2_reg_filled.png'), full_page=True)
    await pg.click('[data-act=sr-submit]'); await pg.wait_for_timeout(600); t2 = await T()
    ls = await LS(); reg = json.loads(ls['bgx_sched'])[str(wk)]['regs'].get('nguyentanan')
    ok('Không đủ số ca tối thiểu thì không gửi được', 'ít nhất 3' in t1 and reg and len(reg['c'])==3, (t1, t2, reg and reg['c']))
    nodraft = 'Bản nháp' not in await pg.inner_text('#myBody')
    await staff_out()
    # quản lý xem tổng hợp, xếp ca
    await login('nguyentanhuy','admin123'); await go('#nhan-vien/dang-ky', 1500)
    body = await pg.inner_text('#hrBody'); reds = await pg.evaluate("document.querySelectorAll('#hrBody td.reg-zero').length")
    await pg.screenshot(path=_os.path.join(SHOTS, 's3_admin_summary.png'), full_page=True)
    ok('Quản lý thấy tổng hợp đăng ký và người đã gửi', 'Người đã gửi 6/6' in body, re.search(r'Người đã gửi \d/\d', body).group(0))
    # ghim
    await pg.select_option('select[data-act-change="sw-pin"][data-c="6|1"]', 'nguyenthanhphat'); await pg.wait_for_timeout(500)
    pinDlg = await pg.evaluate("document.querySelector('#cDlg').open")
    if pinDlg: await pg.fill('#cReason','Phát xin làm Chủ nhật'); await pg.click('#cOk'); await pg.wait_for_timeout(600)
    await pg.click('[data-act=sw-run]'); await pg.wait_for_timeout(1500)
    ls = await LS(); bad, a1 = check_hard(ls, wk)
    await pg.screenshot(path=_os.path.join(SHOTS, 's4_draft.png'), full_page=True)
    ok('Kết quả xếp không có ô nào phạm luật cứng (kể cả nối với tuần trước)', not bad, (bad, sum(1 for x in a1.values() if x)))
    await pg.click('[data-act=sw-run]'); await pg.wait_for_timeout(1500)
    ls = await LS(); bad2, a2 = check_hard(ls, wk)
    ok('Chạy lại cho cùng kết quả; ô ghim không đổi', a1 == a2 and a1['6|1']=='nguyenthanhphat', (a1['6|1'], a1 == a2))
    rep = await pg.inner_text('#hrBody'); print('BÁO CÁO', re.search(r'Số ca đã lấp\s*\n?\s*\d+/21', rep).group(0).replace('\n',' '))
    # sửa tay phạm luật: xếp người vào ô Bận
    who = [u for u in ['phanquochuy','nguyenthanhphat','lytuananh'] if a2['3|2'] != u][0]
    await pg.select_option('select[data-act-change="sw-edit"][data-c="3|2"]', 'nguyentanan'); await pg.wait_for_timeout(500)
    dlg = await pg.evaluate("document.querySelector('#cDlg').open"); dtxt = await pg.inner_text('#cDlg') if dlg else ''
    await pg.click('#cOk'); await pg.wait_for_timeout(300); still = await pg.evaluate("document.querySelector('#cDlg').open")
    await pg.click('#cDlg button[value=cancel]') if still else None; await pg.wait_for_timeout(500)
    ls = await LS(); after = json.loads(ls['bgx_sched'])[str(wk)]['draft']['3|2']['u']
    ok('Sửa tay phạm luật cứng: cảnh báo và bắt ghi lý do', dlg and 'Bận' in dtxt and still and after == a2['3|2'], (dtxt[:120].replace('\n',' '), still, after))
    # nhân viên không thấy bản nháp
    await logout(); await staff_in('nguyenhoangquan'); await go('#cua-toi', 1200)
    mb = await pg.inner_text('#myBody'); ros = json.loads((await LS())['bgx_roster'])
    ok('Bản nháp không hiện với nhân viên', nodraft and 'Bản nháp' not in mb and 'Ca bạn muốn nhưng không được xếp' not in mb, '')
    await go('#nhan-vien/dang-ky', 900); ok('Nhân viên không vào được tab xếp ca', 'tong-quan' in pg.url, pg.url)
    await staff_out()
    # ===== Ví dụ Hưng và Quân: dựng đăng ký riêng, xóa lịch sử để điểm sạch =====
    await pg.evaluate(f"""() => {{ const all = JSON.parse(localStorage.bgx_sched); Object.values(all).forEach(s => {{ if (s.wk < {wk}) s.regs = {{}}; }});
      const s = all[{wk}]; s.status='open'; delete s.draft; s.pins = {{}};
      s.regs = {{ dinhphamphuhung: {{ c: {{'0|0':'want','1|0':'want','2|0':'want','3|0':'want','5|1':'want'}}, at: Date.now()-5e6 }},
                  nguyenhoangquan: {{ c: {{'4|1':'want','5|1':'want','6|0':'can'}}, at: Date.now()-4e6 }} }};
      localStorage.bgx_sched = JSON.stringify(all); }}""")
    await login('nguyentanhuy','admin123'); await go('#nhan-vien/dang-ky', 1200)
    reds = await pg.evaluate("document.querySelectorAll('#hrBody td.reg-zero').length"); nrem = await pg.evaluate("document.querySelectorAll('[data-act=sw-remind]').length")
    ok('Ô không ai đăng ký tô đỏ; người chưa gửi có nút Nhắc', reds >= 10 and nrem >= 4, (reds, nrem))
    await pg.click('[data-act=sw-remind][data-u="*"]'); await pg.wait_for_timeout(500); tr = await T()
    await pg.screenshot(path=_os.path.join(SHOTS, 's3b_red.png'), full_page=True)
    await pg.click('[data-act=sw-run]'); await pg.wait_for_timeout(1500)
    ls = await LS(); d = json.loads(ls['bgx_sched'])[str(wk)]['draft']; c = d['5|1']
    print('Ô tranh chấp:', c['u'], c['why'], c.get('rivals'))
    hung_n = sum(1 for x in d.values() if x['u']=='dinhphamphuhung')
    ok('Hưng (Muốn làm, 4/4) và Quân (Muốn làm, 1/3) tranh một ca → Quân được', c['u']=='nguyenhoangquan' and hung_n==4, (c['why'], c['rivals'][:1]))
    bad3,_ = check_hard(ls, wk); ok('Không phạm luật cứng (ví dụ)', not bad3, bad3)
    await pg.click('[data-act=sw-publish]'); await pg.wait_for_timeout(400); await pg.click('#cOk'); await pg.wait_for_timeout(1500)
    ls = await LS(); ros = json.loads(ls['bgx_roster']); fin = json.loads(ls['bgx_sched'])[str(wk)]['final']
    match = all((ros.get(str(wk+int(cc.split('|')[0])*DAY)) or ['','',''])[int(cc.split('|')[1])] == u for cc,u in fin.items())
    await go('#nhan-vien/lich-ca', 800); await pg.click('[data-act=wk][data-d="7"]'); await pg.wait_for_timeout(800)
    lc = await pg.evaluate("[...document.querySelectorAll('#rosterTable select')].map(s=>s.value)")
    await pg.screenshot(path=_os.path.join(SHOTS, 's5_roster_after.png'), full_page=True)
    exp = [fin[f'{i}|{k}'] for k in range(3) for i in range(7)]
    await go('#nhan-vien/cham-cong', 1200)
    satd = await pg.evaluate(f"new Date({wk}+5*{DAY}).getDate()"); satm = await pg.evaluate(f"new Date({wk}+5*{DAY}).getMonth()") 
    curm = await pg.evaluate("new Date().getMonth()")
    if satm != curm: await pg.evaluate("(() => { const i=document.querySelector('#f-attm'); const d=new Date(); d.setMonth(d.getMonth()+1); i.max=''; i.value=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0'); i.dispatchEvent(new Event('change')); })()"); await pg.wait_for_timeout(800)
    attq = await pg.evaluate(f"(() => {{ const r=[...document.querySelectorAll('#hrBody table.att tbody tr')].find(r=>r.cells[0].innerText.includes('Nguyễn Hoàng Quân')); return r ? r.cells[{satd}].innerText.trim() : 'không thấy'; }})()")
    ok('Sau công bố: Chấm công dùng lịch mới (ô Thứ bảy của Quân có ca chiều)', 'C' in attq, attq)
    await logout(); await staff_in('nguyenhoangquan'); await go('#cua-toi', 1200); mb = await pg.inner_text('#myBody')
    quan_has = 'Ca chiều' in mb and fmt_ok if False else None
    sat = await pg.evaluate(f"(() => {{ const d=new Date({wk}+5*{DAY}); return String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0'); }})()")
    ok('Sau công bố: Lịch phân ca, Của tôi dùng lịch mới', match and lc == exp and f'Thứ bảy {sat}, Ca chiều' in mb, (match, lc == exp, sat))
    await pg.screenshot(path=_os.path.join(SHOTS, 's6_my_after.png'), full_page=True)
    await staff_out()
    await staff_in('dinhphamphuhung'); await go('#cua-toi', 1200); mb = await pg.inner_text('#myBody')
    ok('Hưng thấy ca muốn mà không được xếp, kèm lý do', 'Ca bạn muốn nhưng không được xếp' in mb and 'Đã xếp cho Nguyễn Hoàng Quân, điểm' in mb, re.search(r'Đã xếp cho[^\n]*', mb).group(0) if 'Đã xếp cho' in mb else mb[:200])
    await pg.screenshot(path=_os.path.join(SHOTS, 's7_hung_missed.png'), full_page=True)
    # ca cần người: nhận ca
    oc = await pg.query_selector_all('[data-act=os-claim]'); n_open = len(oc)
    key = await oc[0].get_attribute('data-key') if oc else None
    if oc: await oc[0].click(); await pg.wait_for_timeout(300); await pg.click('#cOk'); await pg.wait_for_timeout(800)
    t3 = await T(); ros = json.loads((await LS())['bgx_roster']); dd,kk = key.split('|')
    ok('Ca cần người: nhân viên hợp lệ bấm Nhận ca', n_open and ros[dd][int(kk)]=='dinhphamphuhung', (n_open, t3))
    await staff_out()
    await staff_in('nguyenhoangquan'); await go('#cua-toi', 900)
    gone = await pg.evaluate(f"!document.querySelector('[data-act=os-claim][data-key=\"{key}\"]')")
    ok('Ai nhận trước được trước (ca đã nhận không còn trong danh sách)', gone, gone)
    await staff_out()
    # ===== Hưng được +2 ở tuần sau =====
    await pg.evaluate("""() => { const o = +localStorage.__off || 0; localStorage.__off = String(o + 7*86400000); }"""); await pg.reload(); await pg.wait_for_timeout(3000)
    wk2 = wk + 7*DAY
    await login('nguyentanhuy','admin123'); await go('#nhan-vien/dang-ky', 1200)
    await pg.evaluate(f"""() => {{ const all = JSON.parse(localStorage.bgx_sched); const s = all[{wk2}]; s.status='open'; delete s.draft; s.regs = {{ dinhphamphuhung: {{ c: {{'2|1':'want','3|1':'want','4|1':'want','5|0':'want'}}, at: Date.now() }} }}; localStorage.bgx_sched = JSON.stringify(all); }}""")
    await go('#nhan-vien/lich-ca', 500); await go('#nhan-vien/dang-ky', 1200); await pg.click('[data-act=sw-run]'); await pg.wait_for_timeout(1500)
    scx = json.loads((await LS())['bgx_sched']); print('DBG wk', wk, 'wk2', wk2, 'keys', sorted(scx)[-3:]); print('DBG wk regs', scx[str(wk)].get('regs',{}).get('dinhphamphuhung'), scx[str(wk)].get('final',{}).get('5|1'), scx[str(wk)]['status'])
    d2 = json.loads((await LS())['bgx_sched'])[str(wk2)]['draft']['2|1']
    ok('Hưng được +2 ở tuần sau (1 lần bị từ chối Muốn làm)', '1 lần bị từ chối "Muốn làm" trong 4 tuần: +2' in d2['why'], d2['why'])
    # quá hạn chót thì không sửa được, và tự xếp
    await logout()
    await pg.evaluate("""() => { const o = +localStorage.__off || 0; localStorage.__off = String(o + 4*86400000); }"""); await pg.reload(); await pg.wait_for_timeout(3000)
    await staff_in('nguyentanan'); await go('#cua-toi', 1200)
    sc = json.loads((await LS())['bgx_sched']); wk3=max(int(k) for k in sc); st3 = sc[str(wk3)]['status']
    nsel = await pg.evaluate("document.querySelectorAll('[data-act-change=\"sr-cell\"]').length"); sub = await pg.evaluate("!!document.querySelector('[data-act=sr-submit]')")
    mb = await pg.inner_text('#myBody')
    ok('Quá hạn chót thì không sửa được; hệ thống tự xếp bản nháp', nsel == 0 and not sub and st3 == 'draft' and 'hết hạn' in mb.lower(), (nsel, sub, st3))
    await pg.screenshot(path=_os.path.join(SHOTS, 's8_after_deadline.png'), full_page=True)
    ok('Không lỗi JS', not errs, errs)
    print(sum(res),'/',len(res))
    await b.close()
asyncio.run(main())
