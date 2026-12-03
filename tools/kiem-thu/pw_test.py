import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, re
from playwright.async_api import async_playwright
B='http://localhost:8771/quan-ly.html'
res=[]
def ok(name, cond, info=''): res.append((name,bool(cond))); print(('ĐẠT ' if cond else 'LỖI ')+name+' — '+str(info))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    ctx=await b.new_context(viewport={'width':1366,'height':820}, device_scale_factor=1.5)
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(1500)
    async def login(u,pw):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]',pw); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(900)
    async def logout():
      await pg.evaluate("document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(500)
    async def forgot(who,u,cccd='',phone=''):
      await pg.click('#forgotBtn'); await pg.wait_for_timeout(300)
      await pg.select_option('#gf_who', who); await pg.fill('#gf_user',u)
      if who=='admin': await pg.fill('#gf_cccd',cccd); await pg.fill('#gf_phone',phone)
    T=lambda: pg.inner_text('#toast')
    # 1 nhân viên gửi yêu cầu
    await forgot('staff','phanquochuy'); await pg.wait_for_timeout(200)
    hidden=await pg.evaluate("document.querySelector('#gf_cccd').closest('label').classList.contains('hidden')")
    await pg.screenshot(path=_os.path.join(SHOTS, '1_staff_form.png'))
    await pg.click('#gOk'); await pg.wait_for_timeout(500)
    ok('NV gửi yêu cầu', 'Đã gửi yêu cầu' in await T() and hidden, await T())
    # gửi lại -> không trùng; tên sai -> cùng thông báo
    await forgot('staff','phanquochuy'); await pg.click('#gOk'); await pg.wait_for_timeout(300)
    await forgot('staff','khongcoai'); await pg.click('#gOk'); await pg.wait_for_timeout(300)
    n=await pg.evaluate("JSON.parse(localStorage.bgx_pw_req).filter(r=>r.status==='pending').length")
    ok('Không trùng yêu cầu, tên sai không tạo yêu cầu', n==1, n)
    # 2 quản lý thấy và đặt mật khẩu tạm
    await login('nguyentanhuy','admin123'); await pg.goto(B+'#tong-quan'); await pg.wait_for_timeout(800)
    todo=await pg.inner_text('#decList'); ok('Hộp Cần tôi quyết có yêu cầu quên mật khẩu', 'quên mật khẩu' in todo, todo.split('\n')[:3])
    await pg.goto(B+'#nhan-vien/ho-so'); await pg.wait_for_timeout(700)
    await pg.screenshot(path=_os.path.join(SHOTS, '2_hoso_banner.png'))
    await pg.click('main .note.warn [data-act=prof-pw]'); await pg.wait_for_timeout(300)
    title=await pg.inner_text('#gTitle')
    await pg.fill('#gf_pw','tam1234'); await pg.fill('#gf_pw2','tam1234'); await pg.screenshot(path=_os.path.join(SHOTS, '3_set_temp.png')); await pg.click('#gOk'); await pg.wait_for_timeout(600)
    banner=await pg.evaluate("!!document.querySelector('main .note.warn [data-act=prof-pw]')")
    mc=await pg.evaluate("JSON.parse(localStorage.bgx_staff).find(a=>a.user==='phanquochuy').mustChange")
    ok('Đặt mật khẩu tạm, yêu cầu đóng', title.startswith('Đặt mật khẩu tạm') and not banner and mc is True, (title,banner,mc))
    await logout()
    # 3 nhân viên đăng nhập bằng mật khẩu tạm
    await login('phanquochuy','tam1234'); t1=await pg.inner_text('#gTitle')
    await pg.fill('#gf_npw','tam1234'); await pg.fill('#gf_npw2','tam1234'); await pg.click('#gOk'); await pg.wait_for_timeout(500)
    e1=await pg.inner_text('#gErr'); await pg.screenshot(path=_os.path.join(SHOTS, '4_force_change.png'))
    await pg.fill('#gf_npw','moi12345'); await pg.fill('#gf_npw2','moi12345'); await pg.click('#gOk'); await pg.wait_for_timeout(800)
    t2=await pg.inner_text('#gTitle')
    ok('Bắt đổi mật khẩu tạm rồi mới nhận ca', t1=='Đổi mật khẩu tạm' and 'phải khác' in e1 and t2=='Nhận ca', (t1,e1,t2))
    await pg.click('#gCancel'); await pg.wait_for_timeout(300)
    await login('phanquochuy','tam1234'); e2=await pg.inner_text('#loginErr')
    await login('phanquochuy','moi12345'); t3=await pg.inner_text('#gTitle'); vis=await pg.evaluate("document.querySelector('#gDlg').open")
    ok('Mật khẩu tạm hết dùng, mật khẩu mới vào được', 'Sai' in e2 and t3=='Nhận ca' and vis, (e2,t3))
    await pg.click('#gCancel'); await pg.wait_for_timeout(300)
    # 4 quản lý tự đặt lại bằng CCCD + SĐT
    await forgot('admin','nguyentanhuy','079205316204','0900000000'); await pg.click('#gOk'); await pg.wait_for_timeout(400)
    e3=await pg.inner_text('#gErr'); await pg.screenshot(path=_os.path.join(SHOTS, '5_admin_wrong.png'))
    await pg.click('#gCancel')
    await forgot('admin','nguyentanhuy','079 205 316 204','+84907135246'); await pg.click('#gOk'); await pg.wait_for_timeout(600)
    t4=await pg.inner_text('#gTitle')
    await pg.fill('#gf_npw','Huy@2026'); await pg.fill('#gf_npw2','Huy@2026'); await pg.click('#gOk'); await pg.wait_for_timeout(500)
    ok('Quản lý sai SĐT bị từ chối, đúng thì đặt lại được', 'Còn 4 lần' in e3 and t4=='Đặt mật khẩu mới', (e3,t4))
    await login('nguyentanhuy','admin123'); e4=await pg.inner_text('#loginErr')
    await login('nguyentanhuy','Huy@2026'); locked=await pg.evaluate("document.body.classList.contains('locked')")
    ok('Mật khẩu cũ hết dùng, mật khẩu mới vào được', 'Sai' in e4 and not locked, e4)
    await logout()
    # 5 quản lý còn lại được báo
    await login('votruongthuyduong','admin123'); await pg.wait_for_timeout(500)
    copen=await pg.evaluate("document.querySelector('#cDlg').open"); ctext=await pg.inner_text('#cDlg') if copen else ''
    await pg.screenshot(path=_os.path.join(SHOTS, '6_notice.png'))
    if copen: await pg.click('#cOk'); await pg.wait_for_timeout(300)
    ok('Quản lý kia thấy thông báo', copen and 'Nguyễn Tấn Huy' in ctext, ctext[:120])
    await logout(); await login('votruongthuyduong','admin123'); await pg.wait_for_timeout(400)
    again=await pg.evaluate("document.querySelector('#cDlg').open"); ok('Thông báo chỉ hiện một lần', not again)
    await pg.goto(B+'#nhat-ky'); await pg.wait_for_timeout(700)
    au=await pg.inner_text('main'); ok('Nhật ký ghi đủ', all(x in au for x in ['báo quên mật khẩu','Đặt mật khẩu tạm cho phanquochuy','đổi mật khẩu tạm','tự đặt lại mật khẩu','thất bại']))
    await pg.screenshot(path=_os.path.join(SHOTS, '7_audit.png'))
    await logout()
    # 6 khóa sau 5 lần sai
    msgs=[]
    for i in range(6):
      await forgot('admin','votruongthuyduong','079305584721','0999999999'); await pg.click('#gOk'); await pg.wait_for_timeout(300); msgs.append(await pg.inner_text('#gErr')); await pg.click('#gCancel')
    await forgot('admin','votruongthuyduong','079305584721','0934728165'); await pg.click('#gOk'); await pg.wait_for_timeout(300); m7=await pg.inner_text('#gErr')
    await pg.screenshot(path=_os.path.join(SHOTS, '8_lock.png')); await pg.click('#gCancel')
    ok('Sai 5 lần thì khóa 15 phút, đúng cũng chưa vào được', 'Còn 1 lần' in msgs[3] and 'Đã sai 5 lần' in msgs[4] and 'Thử lại sau' in msgs[5] and 'Thử lại sau' in m7, [msgs[3],msgs[4],msgs[5],m7])
    # 7 nhân viên chọn "Quản lý" với tài khoản nhân viên -> không được
    await forgot('admin','nguyenhoangquan','000000000000','0000000000'); await pg.click('#gOk'); await pg.wait_for_timeout(300); e5=await pg.inner_text('#gErr'); await pg.click('#gCancel')
    ok('Tài khoản nhân viên không dùng được cách CCCD', 'không khớp' in e5, e5)
    # mobile
    await pg.set_viewport_size({'width':390,'height':844}); await pg.click('#forgotBtn'); await pg.select_option('#gf_who','admin'); await pg.wait_for_timeout(300)
    await pg.screenshot(path=_os.path.join(SHOTS, '9_mobile.png')); await pg.click('#gCancel')
    ok('Không lỗi JS', not errs, errs)
    print(sum(c for _,c in res),'/',len(res))
    await b.close()
asyncio.run(main())
