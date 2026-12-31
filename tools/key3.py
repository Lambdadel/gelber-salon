# Freisteller: weißer Hintergrund inkl. eingeschlossener großer Weißflächen, danach helle Kanten weg
import sys, numpy as np
from PIL import Image
from scipy import ndimage
src,dst=sys.argv[1],sys.argv[2]
a=np.array(Image.open(src).convert('RGBA')); rgb=a[...,:3].astype(int)
mn=rgb.min(2); mx=rgb.max(2)
wh=(mn>232)&(mx-mn<18)
lab,n=ndimage.label(wh); h,w=wh.shape
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
sizes=ndimage.sum(wh,lab,range(1,n+1))
kill=np.zeros(n+1,bool)
for i in range(1,n+1):
    if i in border or sizes[i-1]>h*w*0.0004: kill[i]=True
bg=kill[lab]
a[bg,3]=0
for it in range(3):
    tr=a[...,3]==0; nb=ndimage.binary_dilation(tr)&~tr
    lum=rgb.mean(2); fr=nb&(lum>(175 if it<2 else 200))&(mx-mn<40)
    a[fr,3]=0
Image.fromarray(a).save(dst)
