"""Heller Freistell-Rand an Figurenbildern weg: python3 tools/rand_sauber.py muster ...  (z. B. 'spr_*_sit@*.png')
Randpixel, die heller und blasser sind als ihre inneren Nachbarn, bekommen deren Farbe, etwas abgedunkelt."""
import sys,glob,os
import numpy as np
from PIL import Image
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx','')
def rand(m):
    p=np.pad(m,1); return m&~(p[2:,1:-1]&p[:-2,1:-1]&p[1:-1,2:]&p[1:-1,:-2])
def sauber(f):
    im=Image.open(f).convert('RGBA'); a=np.array(im).astype(int); m=a[...,3]>0; r=rand(m); inn=m&~r; H,W=m.shape; o=a.copy(); n=0
    L=a[...,:3].mean(-1); S=(a[...,:3].max(-1)-a[...,:3].min(-1))/np.maximum(1,a[...,:3].max(-1))
    for y,x in zip(*np.nonzero(r)):
        y0,y1,x0,x1=max(0,y-2),min(H,y+3),max(0,x-2),min(W,x+3); q=inn[y0:y1,x0:x1]
        if q.sum()<2: continue
        yy,xx=np.nonzero(q); d=(yy+y0-y)**2+(xx+x0-x)**2; k=np.argsort(d)[:4]; yy,xx=yy[k]+y0,xx[k]+x0
        if L[y,x]>L[yy,xx].mean()+9 and S[y,x]<S[yy,xx].mean()-.1: o[y,x,:3]=(a[yy[0],xx[0],:3]*.82).astype(int); n+=1
    if n: Image.fromarray(o.astype('uint8'),'RGBA').save(f)
    return n
if __name__=='__main__':
    for mu in sys.argv[1:]:
        fs=sorted(glob.glob(G+mu)); print(mu,len(fs),sum(sauber(f) for f in fs))
