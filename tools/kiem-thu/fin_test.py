import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import asyncio, re, sys
from playwright.async_api import async_playwright
B='http://localhost:8771/quan-ly.html'
def money(s): 
    s=s.strip(); neg = s.startswith('−') or s.startswith('-') or s.startswith('Lỗ')
    v=int(re.sub(r'[^\d]','',s) or 0); return -v if neg else v
res=[]
def ok(n,c,i=''): res.append(c); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:300])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    ctx=await b.new_context(viewport={'width':1440,'height':900}, device_scale_factor=1.25)
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B); await pg.evaluate('localStorage.clear();sessionStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    async def login(u,pw):
      await pg.fill('#loginForm [name=user]',u); await pg.fill('#loginForm [name=pw]',pw); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1200)
    async def logout():
      await pg.evaluate("document.querySelector('nav [data-act=logout]').click()"); await pg.wait_for_timeout(500)
    await login('nguyentanhuy','admin123')
    import time; t0=time.time()
    await pg.goto(B+'#tai-chinh'); await pg.wait_for_timeout(1500)
    print('render s', round(time.time()-t0,2))
    await pg.screenshot(path=_os.path.join(SHOTS, 'f1_report.png'), full_page=True)
    rows = await pg.eval_on_selector_all('.fin-table tbody tr', "rs=>rs.map(r=>[...r.cells].map(c=>c.innerText.trim()))")
    for r in rows: print(' | '.join(r))
    print('ERR', errs)
    await b.close()
asyncio.run(main())
