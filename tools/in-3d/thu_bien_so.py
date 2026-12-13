# Thử cho bộ nhận dạng (server/nhan_dang.py, Tesseract) đọc 28 decal trong bien-so-dan-xe-A4.pdf,
# chụp giả lập đúng góc camera trên mô hình: cách 141 mm, xoay 35,8° ± 4, chúc 15° ± 3, ảnh 800 × 600, nhiễu, mờ, JPEG 80.
# Chạy:  python tools/in-3d/thu_bien_so.py [lượt ngẫu nhiên]     (cần opencv-python, pytesseract, Tesseract-OCR)
# Đây là ảnh giả lập, không thay được phép đo trên ESP32-CAM thật.
import sys, math, random, time, cv2, numpy as np
from PIL import Image
import os as _o; REPO=_o.path.abspath(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO+'/server'); sys.path.insert(0, REPO+'/tools/in-3d')
from nhan_dang import nhan_dang_anh, chuan_hoa
import bien_so as B, os
if os.environ.get('TXT'): B.TEXT_MM=float(os.environ['TXT'])
if os.environ.get('GAP'): B.GAP_MM=float(os.environ['GAP'])
if os.environ.get('FONTF'): B.FONT_FILE=os.environ['FONTF']
plates=B.sinh_bien(); sd=int(sys.argv[1]) if len(sys.argv) > 1 else 1; random.seed(sd); np.random.seed(sd)
pxmm=820/141           # điểm ảnh / mm ở khoảng cách 141 mm, ảnh 800 × 600, góc ngang 52°
ok=0; ts=[]
for l1,l2 in plates:
    dec=np.array(B.ve_bien(l1,l2,dpi_mm=12).convert('RGB'))
    # tấm biển nhựa trắng 44 × 30, decal 42,5 × 28,5 dán giữa
    W,H=int(44*12),int(30*12); p=np.full((H,W,3),245,np.uint8); y0=(H-dec.shape[0])//2; x0=(W-dec.shape[1])//2
    p[y0:y0+dec.shape[0],x0:x0+dec.shape[1]]=dec; p=cv2.cvtColor(p,cv2.COLOR_RGB2BGR)
    img=np.full((600,800,3),(70,72,75),np.uint8); cx,cy=400+random.uniform(-40,40),300+random.uniform(-30,30)
    cv2.rectangle(img,(int(cx-110),int(cy-90)),(int(cx+110),int(cy+80)),(40,40,150),-1)
    yaw=math.radians(35.8+random.uniform(-4,4)); pit=math.radians(15+random.uniform(-3,3))
    sx=44*pxmm*math.cos(yaw)/2; sy=30*pxmm*math.cos(pit)/2; k=1-0.08*random.random()
    dst=np.float32([[cx-sx,cy-sy],[cx+sx,cy-sy*k],[cx+sx,cy+sy*k],[cx-sx,cy+sy]])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),dst)
    wr=cv2.warpPerspective(p,M,(800,600)); m=cv2.warpPerspective(np.full((H,W),255,np.uint8),M,(800,600)); img[m>0]=wr[m>0]
    gain=np.tile(np.linspace(random.uniform(.75,1),random.uniform(.8,1.05),800),(600,1))[...,None]
    img=np.clip(img*gain+np.random.normal(0,6,img.shape),0,255).astype(np.uint8); img=cv2.GaussianBlur(img,(3,3),1.0)
    img=cv2.imdecode(cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,80])[1],1)
    t=time.time(); r=nhan_dang_anh(img,'tesseract'); ts.append(time.time()-t)
    truth=chuan_hoa(l1+' '+l2); good=r['plate']==truth; ok+=good
    if not good: print('  sai:', truth, '->', r['plate'])
print(f'đọc đúng {ok}/{len(plates)}, TB {1000*sum(ts)/len(ts):.0f} ms/ảnh')
