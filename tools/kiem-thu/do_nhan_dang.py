import os as _os, pathlib as _pl
REPO = str(_pl.Path(__file__).resolve().parents[2])           # thư mục repo
SHOTS = _os.path.join(_os.path.dirname(__file__), 'anh_chup'); _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get('CHROME') or None                    # None: dùng Chromium của Playwright
import sys, glob, os, time, cv2
sys.path.insert(0,_os.path.join(REPO, 'server'))
from nhan_dang import nhan_dang_anh, chuan_hoa, tim_vung_bien
ocr=sys.argv[1] if len(sys.argv)>1 else 'tesseract'
if not glob.glob(_os.path.join(SHOTS,'img','*.jpg')):
    import subprocess; subprocess.run([sys.executable, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'anh_bien_so_tong_hop.py')], check=True)
for sc in ('s1','s2'):
    ok=found=0; n=0; ts=[]
    for f in sorted(glob.glob(_os.path.join(SHOTS,'img',f'{sc}_*.jpg'))):
        truth=chuan_hoa(os.path.basename(f).split('_',2)[2][:-4].replace('_',' '))
        img=cv2.imread(f); t=time.time(); r=nhan_dang_anh(img,ocr); ts.append(time.time()-t)
        n+=1; ok+= r['plate']==truth; found+= bool(tim_vung_bien(img))
        if r['plate']!=truth: print(' ',f, '->', r['plate'], repr(r['raw']))
    print(sc, f'đúng {ok}/{n}, tìm thấy vùng {found}/{n}, TB {1000*sum(ts)/n:.0f} ms')
