import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import sys, json, time, threading, subprocess, os, http.server, shutil
sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__))); from anh_bien_so_tong_hop import scene
import paho.mqtt.client as m, numpy as np, cv2
ROOT='e2e-da2'; SRV=_os.path.join(REPO, 'server')
shutil.rmtree(SRV+'/du_lieu',ignore_errors=True); shutil.rmtree(SRV+'/anh',ignore_errors=True)
cur={'in':None,'out':None}; slow={'s':0.0}   # slow: camera giả trả ảnh chậm (giây)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        j=cur[self.path.strip('/').split('/')[0]]; time.sleep(slow['s'])
        self.send_response(200); self.send_header('Content-Type','image/jpeg'); self.end_headers(); self.wfile.write(j)
    def log_message(self,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8181),H).serve_forever,daemon=True).start()
got=[]
esp=m.Client(m.CallbackAPIVersion.VERSION2,client_id='esp-fake'); esp.on_message=lambda c,u,msg: got.append((msg.topic.split('/')[2],json.loads(msg.payload)))
esp.connect('127.0.0.1',1883); esp.subscribe(f'{ROOT}/lane/+/cmd'); esp.loop_start()
# bản tin config giữ lại trên broker: xoá trước khi chạy (lần chạy trước có thể dừng giữa chừng) và xoá khi thoát, kể cả khi lỗi
def xoa_config(): esp.publish(f'{ROOT}/config', b'', retain=True).wait_for_publish(2)
xoa_config(); import atexit; atexit.register(xoa_config)
env={**os.environ,'TOPIC_ROOT':ROOT,'OCR':'tesseract','CAM_IN':'http://127.0.0.1:8181/in/capture','CAM_OUT':'http://127.0.0.1:8181/out/capture','SUC_CHUA':'2','PYTHONUNBUFFERED':'1'}
srv=subprocess.Popen([__import__('sys').executable,SRV+'/may_chu.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
lines=[]; threading.Thread(target=lambda:[lines.append(l) for l in srv.stdout],daemon=True).start()
time.sleep(3)
res=[]
def ok(n,c,i=''): res.append(bool(c)); print(('ĐẠT ' if c else 'LỖI ')+n+' — '+str(i)[:200],flush=True)
def card(lane,uid,img,arrive=False):
    cur[lane]=img; got.clear()
    if arrive: esp.publish(f'{ROOT}/lane/{lane}/arrive',json.dumps({'car':True})); time.sleep(0.4)
    t=time.time(); esp.publish(f'{ROOT}/lane/{lane}/card',json.dumps({'uid':uid,'lane':lane}))
    while not got and time.time()-t<6: time.sleep(0.05)
    return (got[0][1] if got else None), time.time()-t
pA,jA=scene(1,3); pB,jB=scene(1,4); pC,jC=scene(1,7)
_,empty=cv2.imencode('.jpg',np.full((600,800,3),70,np.uint8))
d,t=card('in','AA:01',jA,arrive=True); ok('Xe A vào: đọc đúng biển, mở barie',d and d['action']=='open' and d['code']=='in' and d['plate']==pA.replace(' ','  ').replace('  ',' '),(pA,d and d.get('plate'),f'{t:.2f}s'))
ok('Lệnh có đường dẫn ảnh và ảnh đã lưu', d and d.get('img') and os.path.exists(REPO+'/'+d['img']), d and d.get('img'))
ok('Phản hồi dưới 5 s (ESP32 chờ tối đa 5 s)', t<5, f'{t:.2f}s')
d,_=card('in','AA:02',jB); ok('Xe B vào',d and d['action']=='open',d and d.get('plate'))
d,_=card('in','AA:03',jC); ok('Xe C: bãi đầy (sức chứa 2) -> từ chối, âm báo "bãi đã đầy"',d and d['code']=='full' and d['sound']=='bai_day',d and d.get('msg'))
d,_=card('in','AA:01',jA); ok('Thẻ đang có xe trong bãi quẹt vào lại -> từ chối',d and d['code']=='dup',d and d.get('msg'))
d,_=card('out','AA:01',jB); ok('Thẻ của A nhưng xe B ra -> không khớp, còi',d and d['code']=='mismatch' and d['sound']=='khong_khop' and d.get('img_in'),d and d.get('msg'))
d,_=card('out','AA:01',jA); ok('Xe A ra đúng thẻ -> mở, tính phí 3.000 đ, kèm ảnh lúc vào',d and d['code']=='out' and d['fee']==3000 and d.get('img_in'),d and d.get('msg'))
d,_=card('out','AA:09',jA); ok('Thẻ không có lượt vào -> từ chối',d and d['code']=='no_entry',d and d.get('msg'))
d,_=card('in','AA:04',empty.tobytes()); ok('Không thấy biển số -> từ chối, chờ bảo vệ',d and d['code']=='ocr_fail',d and d.get('msg'))
pk=json.load(open(SRV+'/du_lieu/trong_bai.json')); ok('Lưu trạng thái bãi xuống file (còn B)',list(pk)==['AA:02'],list(pk))
srv.kill(); time.sleep(0.5)
srv=subprocess.Popen([__import__('sys').executable,SRV+'/may_chu.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env); time.sleep(3)
d,_=card('out','AA:02',jB); ok('Khởi động lại máy chủ vẫn nhớ xe B, cho B ra',d and d['code']=='out',d and d.get('msg'))
srv.kill(); time.sleep(0.5)
# quá hạn: nhận dạng xong sau HAN_CHOT_MS thì không ghi lượt (ESP32 đã thôi chờ), chỉ báo bận
srv=subprocess.Popen([__import__('sys').executable,SRV+'/may_chu.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env={**env,'HAN_CHOT_MS':'300'}); time.sleep(3)
slow['s']=0.6; d,_=card('in','AA:05',jA); slow['s']=0.0
pk=json.load(open(SRV+'/du_lieu/trong_bai.json'))
ok('Xử lý quá hạn -> từ chối mã timeout, âm báo "hệ thống bận", KHÔNG ghi xe vào bãi',d and d['action']=='deny' and d['code']=='timeout' and d['sound']=='loi_ket_noi' and 'AA:05' not in pk,(d and d.get('msg'),list(pk)))
srv.kill(); time.sleep(0.5)
# đồng bộ với trang quản lý: config (bản tin giữ lại), đóng lượt / tạo lượt bằng tay
esp.publish(f'{ROOT}/config', json.dumps({'cap':5,'monthly':['AA:07'],'locked':['AA:66'],'watch':[{'plate':pC,'reason':'stolen'}]}), retain=True)
lines.clear(); srv=subprocess.Popen([__import__('sys').executable,SRV+'/may_chu.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
threading.Thread(target=lambda:[lines.append(l) for l in srv.stdout],daemon=True).start(); time.sleep(3)
ok('Máy chủ nhận cài đặt giữ lại từ trang quản lý khi khởi động', any('nhận cài đặt' in l and 'sức chứa 5' in l for l in lines), [l for l in lines if 'cài đặt' in l][-1:])
d,_=card('in','AA:66',jB); ok('Thẻ đã báo mất (trong config) quẹt vào -> từ chối mã locked',d and d['code']=='locked',d and d.get('msg'))
d,_=card('in','AA:07',jA); card('in','AA:08',jC)
d,_=card('out','AA:07',jA); ok('Thẻ tháng khai trên trang (config) ra -> phí 0 đ',d and d['code']=='out' and d['fee']==0 and d['monthly'],d and d.get('msg'))
d,_=card('out','AA:08',jC); ok('Xe trong danh sách cần chú ý ra đúng thẻ -> giữ lại, mã watch',d and d['action']=='deny' and d['code']=='watch',d and d.get('msg'))
esp.publish(f'{ROOT}/parked/close', json.dumps({'uid':'AA:08','plate':pC,'reason':'manual'})); time.sleep(0.8)
esp.publish(f'{ROOT}/parked/add', json.dumps({'uid':'KT-0001','plate':'59-X1 123.45','t_in':int(time.time()*1000)})); time.sleep(0.8)
pk=json.load(open(SRV+'/du_lieu/trong_bai.json'))
ok('Trang đóng lượt / tạo lượt không thẻ -> máy chủ cập nhật xe trong bãi',list(pk)==['KT-0001'],list(pk))
d,_=card('in','AA:08',jC); ok('Thẻ vừa được trang đóng lượt quẹt vào lại -> mở (không còn báo dup)',d and d['code']=='in',d and d.get('msg'))
srv.kill()
print(''.join(lines[-14:]))
print(f'{sum(res)}/{len(res)} đạt')
