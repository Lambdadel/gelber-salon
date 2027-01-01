"""Laufbilder an die Standbilder angleichen (Helligkeit/Farbe je Kanal) und Reste des rosa Canva-Grunds entfernen. lauf_angleich.py name..."""
import sys,glob,os,numpy as np
from PIL import Image
G=os.path.dirname(os.path.abspath(__file__))+'/../adventure/gfx/'
LAUF=list(range(8))+list(range(13,25))
def st(a):
    m=a[...,3]>200; return a[...,:3][m].astype(float)
for n in sys.argv[1:]:
    for p in sorted(glob.glob(G+f'spr_{n}@*.png')):
        im=Image.open(p).convert('RGBA'); a=np.array(im).astype(float); w=im.width//25
        f=lambda i:a[:,i*w:(i+1)*w]
        # rosa Grund: R und B hoch, G deutlich darunter
        r,g,b=a[...,0],a[...,1],a[...,2]; rosa=(r-g>45)&(b-g>35)&(abs(r-b)<70)&(r>120)
        for i in LAUF: a[:,i*w:(i+1)*w][rosa[:,i*w:(i+1)*w]]=0
        for grp,ref in ((range(8),8),(range(13,19),10),(range(19,25),12)):
            R=st(f(ref)); Wk=np.concatenate([st(f(i)) for i in grp])
            if len(R)<20 or len(Wk)<20: continue
            for c in range(3):
                k=R[:,c].std()/max(1e-3,Wk[:,c].std()); k=min(1.25,max(0.6,k)); d=R[:,c].mean()-Wk[:,c].mean()*k
                for i in grp:
                    z=a[:,i*w:(i+1)*w,c]; z[:]=np.clip(z*k+d,0,255)
        Image.fromarray(a.astype('uint8'),'RGBA').save(p)
    print(n,'ok')
