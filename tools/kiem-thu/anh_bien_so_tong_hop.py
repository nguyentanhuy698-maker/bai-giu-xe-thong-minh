import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import cv2, numpy as np, random, math, sys
from PIL import Image, ImageDraw, ImageFont
F=next((p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/DejaVuSans-Bold.ttf',
                   'C:/Windows/Fonts/arialbd.ttf', '/Library/Fonts/Arial Bold.ttf') if _os.path.exists(p)), 'DejaVuSans-Bold.ttf')
L="ABCDEFGHKLMNPSTUVXYZ"
def rplate(): return f"{random.randint(50,59)}-{random.choice(L)}{random.randint(1,9)}", f"{random.randint(100,999)}.{random.randint(0,99):02d}"
def plate_img(l1,l2):
    w,h=440,320; im=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((10,10,w-10,h-10),24,outline='black',width=14)
    f=ImageFont.truetype(F,112)
    for t,y in ((l1,40),(l2,170)):
        tw=d.textlength(t,font=f); d.text(((w-tw)/2,y),t,font=f,fill='black')
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def scene(scale, seed):
    random.seed(seed); np.random.seed(seed)
    W,H=800*scale,600*scale; pxmm=5.5*scale
    img=np.full((H,W,3),(70,72,75),np.uint8)
    cv2.rectangle(img,(0,int(H*0.75)),(W,H),(55,57,60),-1)
    cx,cy=W*random.uniform(.4,.6),H*random.uniform(.4,.6)
    cv2.rectangle(img,(int(cx-60*pxmm/5.5),int(cy-50*pxmm/5.5)),(int(cx+60*pxmm/5.5),int(cy+40*pxmm/5.5)),(40,40,150),-1)  # thân xe đỏ
    l1,l2=rplate(); p=plate_img(l1,l2)
    pw,ph=22*pxmm,16*pxmm; yaw=math.radians(random.uniform(30,40)); pitch=math.radians(random.uniform(10,18))
    # mô phỏng phối cảnh: co ngang cos(yaw), co dọc cos(pitch), cạnh xa nhỏ hơn
    sx=pw*math.cos(yaw)/2; sy=ph*math.cos(pitch)/2; k=1-0.08*random.random()
    dst=np.float32([[cx-sx,cy-sy],[cx+sx,cy-sy*k],[cx+sx,cy+sy*k],[cx-sx,cy+sy]])
    rot=math.radians(random.uniform(-4,4)); c,s=math.cos(rot),math.sin(rot)
    dst=np.float32([[cx+(x-cx)*c-(y-cy)*s, cy+(x-cx)*s+(y-cy)*c] for x,y in dst])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[440,0],[440,320],[0,320]]),dst)
    warped=cv2.warpPerspective(p,M,(W,H)); mask=cv2.warpPerspective(np.full((320,440),255,np.uint8),M,(W,H))
    img[mask>0]=warped[mask>0]
    gain=np.tile(np.linspace(random.uniform(.75,1),random.uniform(.8,1.05),W),(H,1))[...,None]
    img=np.clip(img*gain+np.random.normal(0,6,img.shape),0,255).astype(np.uint8)
    img=cv2.GaussianBlur(img,(3,3),random.uniform(.5,1.1))
    ok,j=cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,80])
    return l1+' '+l2, j.tobytes()
if __name__=='__main__':
    import os; os.makedirs(_os.path.join(SHOTS,'img'),exist_ok=True)
    for sc in (1,2):
        for i in range(20):
            t,j=scene(sc,i); open(_os.path.join(SHOTS,'img',f's{sc}_{i:02d}_{t.replace(" ","_")}.jpg'),'wb').write(j)
