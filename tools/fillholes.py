"""Füllt eingeschlossene transparente Löcher in Sprites (Keying-Fehler). Aufruf: fillholes.py datei... [--check]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
chk='--check' in sys.argv; files=[f for f in sys.argv[1:] if f!='--check']
for f in files:
    im=Image.open(f).convert('RGBA'); a=np.asarray(im).copy(); op=a[...,3]>0
    FW=None
    lab,n=ndimage.label(~op)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    holes=np.isin(lab,[i for i in range(1,n+1) if i not in border])
    # nur kleine bis mittlere Löcher (keine echten Zwischenräume wie zwischen Arm und Körper)
    sizes=ndimage.sum(holes,lab,index=range(n+1)); keep=np.zeros_like(holes)
    for i in range(1,n+1):
        if i in border: continue
        if sizes[i]<=max(40,op.sum()*0.012): keep|=lab==i
    k=int(keep.sum())
    if chk: 
        if k: print(f, k)
        continue
    if k:
        rgb=a[...,:3].astype(float); m=op.astype(float)
        for _ in range(30):
            if not keep.any(): break
            s=ndimage.uniform_filter(rgb*m[...,None],size=(3,3,1)); w=ndimage.uniform_filter(m,size=3)
            grow=keep&(w>0.01)
            rgb[grow]=s[grow]/w[grow][:,None]; m[grow]=1; keep&=~grow
        a[...,:3]=np.clip(rgb,0,255).astype(np.uint8); a[...,3]=np.where(m>0,255,0)
        Image.fromarray(a).save(f)
    print('ok',f,k)
