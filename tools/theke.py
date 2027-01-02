"""Figur hinter einer Theke (Max 2.1.2027: Rozenn wirkte aufgesetzt): vier Canva-Haltungen mit Händen auf dem Tresen, Licht an den Raum angepasst.
python3 tools/theke.py <grosses jpg> <freigestellte vorschau png> <ziel> <hoehe> <schraege der theke> <r,g,b licht>"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
G='adventure/gfx/'; im=np.array(Image.open(sys.argv[1]).convert('RGB').resize((1980,1000),Image.LANCZOS)).astype(float); al=Image.open(sys.argv[2]).convert('RGBA').split()[3].resize((1980,1000),Image.BICUBIC); al=np.array(al).astype(float)/255
L,k=nd.label(al>.5); gr=nd.sum(al>.5,L,range(1,k+1)); ids=sorted([i+1 for i in np.argsort(gr)[-4:]],key=lambda i:nd.center_of_mass(L==i)[1])
ziel=sys.argv[3]; H=int(sys.argv[4]); SCHR=float(sys.argv[5]); LI=np.array([float(v) for v in sys.argv[6].split(',')]); ST=float(sys.argv[7]) if len(sys.argv)>7 else .3   # Anteil Raumlicht; der Rest bleibt in der Farbpalette der übrigen Figuren (Max 2.1.2027)
bb=[nd.find_objects((L==i).astype(int))[0] for i in ids]; hoch=max(b[0].stop-b[0].start for b in bb); K=H/hoch; W=max(round((b[1].stop-b[1].start)*K) for b in bb)+2
if W%2: W+=1
O=np.zeros((H+4,W*4,4))
for n,(i,b) in enumerate(zip(ids,bb)):
    y1=b[0].stop; cx=(b[1].start+b[1].stop)/2
    if n: cx=cx
    sx=W/K; sy=H/K; x0=round(cx-sx/2); y0=round(y1-sy); box=(x0,y0,round(x0+sx),y1)
    m=(al*(L==i)); R=lambda z:np.array(Image.fromarray(z.astype('float32')).crop(box).resize((W,H),Image.BOX))
    a=R(m); f=np.dstack([R(im[...,c]*m)/np.maximum(a,.02) for c in range(3)]); u=np.dstack([nd.gaussian_filter(f[...,c],.7) for c in range(3)]); f=f+.4*(f-u)
    # Lampe links, rechts und unten dunkler; Weiß gedämpft, warme Tönung wie der Raum
    xx=np.linspace(0,1,W)[None,:,None]; yy=np.linspace(0,1,H)[:,None,None]; l=(1.16-.42*xx)*(1.05-.28*yy); q=235*(1-np.exp(-f*l*LI/185)); f=f*(1-ST)+q*ST; g_=f.mean(2,keepdims=True); f=g_+(f-g_)*1.15
    for x in range(W):
        d=round((x-W/2)*SCHR+1)
        for y in range(H):
            if a[y,x]>.5: O[y+d,n*W+x]=[*np.clip(f[y,x],0,255),255]
Image.fromarray(O.astype('uint8'),'RGBA').save(G+ziel+'.png'); print(W,H+4)
