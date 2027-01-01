"""Sprechportraits beruhigen: hd_<n>_1 wird aus hd_<n>_0 plus dem weich eingeblendeten Mundbereich von hd_<n>_1 gebaut,
damit nur der Mund sich bewegt. kopf_ruhig2.py [name ...]  (ohne Namen: alle, deren obere Bildhälfte sich um mehr als 1 % unterscheidet)"""
import sys,os,numpy as np
from PIL import Image, ImageFilter
G=os.path.dirname(os.path.abspath(__file__))+'/../adventure/gfx/'
def lade(n,i): return np.asarray(Image.open(G+'hd_%s_%d.png'%(n,i)).convert('RGB')).astype(float)
ns=sys.argv[1:] or sorted(f[3:-6] for f in os.listdir(G) if f.startswith('hd_') and f.endswith('_0.png') and not f.startswith('hd_spr'))
for n in ns:
    a,b=lade(n,0),lade(n,1)
    if a.shape!=b.shape: print('Größe ungleich',n); continue
    H,W=a.shape[:2]
    if (np.abs(a-b).sum(2)>40)[:H//2].mean()<0.01 and len(sys.argv)<2: continue
    best=None
    for dy in range(-7,8):
        for dx in range(-7,8):
            s=np.roll(np.roll(b,dy,0),dx,1); e=np.abs(a-s)[8:H//2+4,10:W-10].mean()
            if best is None or e<best[0]: best=(e,dy,dx)
    _,dy,dx=best; s=np.roll(np.roll(b,dy,0),dx,1)
    d=np.abs(a-s).sum(2); box=d[int(H*.45):int(H*.72),int(W*.33):int(W*.67)]
    k=np.ones((7,11)); from numpy.lib.stride_tricks import sliding_window_view as sw
    v=sw(box,(7,11)).sum((2,3)); y,x=np.unravel_index(v.argmax(),v.shape); cy=int(H*.45)+y+3; cx=int(W*.33)+x+5
    m=Image.new('L',(W,H),0); from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse((cx-9,cy-6,cx+9,cy+6),fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(2.2))).astype(float)[...,None]/255
    o=a*(1-m)+s*m; Image.fromarray(o.round().clip(0,255).astype('uint8')).save(G+'hd_%s_1.png'%n); print(n,'Versatz',dy,dx,'Mund',cx,cy)
