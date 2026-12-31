# Passanten: die acht Schrittbilder so verschieben, dass der Kopf in jedem Bild an derselben Stelle sitzt (sonst zittert die Figur beim Gehen)
import sys, glob, re
import numpy as np
from PIL import Image
def kopf(fr):
    ys,xs=np.where(fr)
    if len(ys)==0: return None
    top=ys.min(); h=ys.max()-top; hd=fr[top:top+max(2,int(h*0.16))]; return float(np.where(hd)[1].mean())
tot=0
for f in sorted(glob.glob('adventure/gfx/spr_pass_*@*.png')):
    im=np.asarray(Image.open(f).convert('RGBA')).copy(); fw=im.shape[1]//25
    cx=[kopf(im[:,i*fw:(i+1)*fw,3]>0) for i in range(8)]
    if any(c is None for c in cx): continue
    ref=float(np.median(cx)); ch=0
    for i,c in enumerate(cx):
        d=int(round(ref-c))
        if not d: continue
        fr=im[:,i*fw:(i+1)*fw].copy(); xs=np.where(fr[...,3]>0)[1]
        if xs.min()+d<0 or xs.max()+d>=fw: continue
        neu=np.zeros_like(fr)
        if d>0: neu[:,d:]=fr[:,:-d]
        else: neu[:,:d]=fr[:,-d:]
        im[:,i*fw:(i+1)*fw]=neu; ch+=1
    if ch: Image.fromarray(im,'RGBA').save(f); tot+=ch
print('verschobene Bilder',tot)
