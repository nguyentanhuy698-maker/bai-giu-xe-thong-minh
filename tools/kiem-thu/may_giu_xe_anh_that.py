import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import sys, json, time, threading, subprocess, os, http.server, asyncio
sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__))); from anh_bien_so_tong_hop import scene
import paho.mqtt.client as m
from playwright.async_api import async_playwright
ROOT='real-da2'; SRV=_os.path.join(REPO, 'server')
cur={'in':None,'out':None}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        lane=self.path.strip('/').split('/')[0]
        if 'stream' in self.path:  # 1 khung MJPEG là đủ để <img> hiện
            self.send_response(200); self.send_header('Content-Type','multipart/x-mixed-replace;boundary=frame'); self.end_headers()
            j=cur['in'] or scene(1,1)[1]
            try:
                for _ in range(3): self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n'%len(j)+j+b'\r\n'); time.sleep(.3)
            except Exception: pass
            return
        self.send_response(200); self.send_header('Content-Type','image/jpeg'); self.end_headers(); self.wfile.write(cur[lane])
    def log_message(self,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8181),H).serve_forever,daemon=True).start()
esp=m.Client(m.CallbackAPIVersion.VERSION2,client_id='esp-fake2'); esp.connect('127.0.0.1',1883); esp.loop_start()
env={**os.environ,'TOPIC_ROOT':ROOT,'OCR':'tesseract','CAM_IN':'http://127.0.0.1:8181/in/capture','CAM_OUT':'http://127.0.0.1:8181/out/capture','PYTHONUNBUFFERED':'1'}
import shutil; shutil.rmtree(SRV+'/du_lieu',ignore_errors=True)
srv=subprocess.Popen([__import__('sys').executable,SRV+'/may_chu.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:200],flush=True)
pA,jA=scene(1,3); pB,jB=scene(1,4)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    pg=await (await b.new_context(viewport={'width':1440,'height':1000})).new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    await pg.goto('http://localhost:8771/quan-ly.html'); await pg.evaluate('localStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.fill('#loginForm [name=user]','nguyentanhuy'); await pg.fill('#loginForm [name=pw]','admin123'); await pg.click('#loginForm button[type=submit]'); await pg.wait_for_timeout(1200)
    await pg.evaluate("location.hash='#may-giu-xe'"); await pg.wait_for_timeout(1000)
    n_face = await pg.evaluate("document.body.innerHTML.includes('người lái')"); ok('Không còn camera người lái trên trang', not n_face)
    await pg.click('[data-act=gate-cfg]'); await pg.wait_for_timeout(300)
    await pg.fill('#gf_url','ws://127.0.0.1:8090'); await pg.fill('#gf_root',ROOT); await pg.fill('#gf_camIn','http://127.0.0.1:8181/in/stream'); await pg.click('#gOk'); await pg.wait_for_timeout(400)
    await pg.click('[data-act=gate-on]'); await pg.wait_for_timeout(2000)
    w = await pg.evaluate("(()=>{const i=document.querySelector('.lane.in .cam img');return i?i.naturalWidth:-1})()"); ok('Xem trực tiếp camera làn vào qua stream', w==800, w)
    cur['in']=jA; esp.publish(f'{ROOT}/lane/in/card',json.dumps({'uid':'C1:00:00:01','lane':'in'})); await pg.wait_for_timeout(2500)
    t = await pg.evaluate("document.getElementById('snap-in-p').title"); info=await pg.inner_text('.lane.in .info')
    ok('Làn vào: hiện ảnh thật lúc quẹt thẻ + biển số máy chủ đọc', t=='Ảnh thật từ camera' and pA.split()[0] in info, (t, pA, info[:80]))
    await pg.screenshot(path=_os.path.join(SHOTS,'g_in.png'))
    cur['out']=jB; esp.publish(f'{ROOT}/lane/out/card',json.dumps({'uid':'C1:00:00:01','lane':'out'})); await pg.wait_for_timeout(2500)
    st=await pg.inner_text('.lane.out .lst'); tt=await pg.evaluate("[document.getElementById('snap-out-pi').title, document.getElementById('snap-out-po').title]")
    ok('Làn ra sai xe: báo không khớp, hiện 2 ảnh thật lúc vào và lúc ra', 'không khớp' in st.lower() and tt==['Ảnh thật từ camera']*2, (st, tt))
    await pg.screenshot(path=_os.path.join(SHOTS,'g_out.png'))
    cur['out']=jA; esp.publish(f'{ROOT}/lane/out/card',json.dumps({'uid':'C1:00:00:01','lane':'out'})); await pg.wait_for_timeout(2500)
    st=await pg.inner_text('.lane.out .lst'); ok('Đúng xe ra: mời xe ra', 'Mời xe ra' in st, st)
    await pg.evaluate("location.hash='#lich-su'"); await pg.wait_for_timeout(1200)
    await pg.click('#t-hist tr.clickable'); await pg.wait_for_timeout(1200)
    tt=await pg.evaluate("[document.getElementById('phInPlate').title, document.getElementById('phOutPlate').title]")
    ok('Lịch sử: mở lượt gửi xem được ảnh thật lúc vào và lúc ra', tt==['Ảnh thật từ camera']*2, tt)
    await pg.screenshot(path=_os.path.join(SHOTS,'g_hist.png'))
    ok('Không lỗi JS', not errs, errs); await b.close()
asyncio.run(main()); srv.kill()
print(f'{sum(res)} / {len(res)}')
