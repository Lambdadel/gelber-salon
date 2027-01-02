"""Wahnbild auf das normale Raumbild ausrichten: sucht Maßstab und Versatz, bei denen die Kanten am besten aufeinanderliegen.
python3 tools/wahn_passen.py <jpg> <raumbild> <ziel> [helligkeit]"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.signal import fftconvolve
G='adventure/gfx/'; src,ref,ziel=sys.argv[1:4]; hell=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
R=Image.open(G+ref+'.png').convert('RGB'); W,H=R.size; im=Image.open(src).convert('RGB')
def k(i):
    x=np.log(np.asarray(i.convert('L')).astype(float)+8); x=nd.gaussian_filter(x,1.2); g=np.hypot(nd.sobel(x,0),nd.sobel(x,1)); g=np.minimum(g,np.percentile(g,97)); return (g-g.mean())/g.std()
r=k(R); best=None
for sx in np.arange(.96,1.13,.01):
  for sy in np.arange(.9,1.16,.02):
    w=round(W*sx); h=round(w*im.height/im.width*sy)
    if h<H-6 or w<W-8: continue
    a=k(im.resize((w,h),Image.BOX)); px=12; a=np.pad(a,((px,px),(px,px))); c=fftconvolve(a,r[::-1,::-1],'valid'); c=c[:]/r.size; i=np.unravel_index(c.argmax(),c.shape); v=c[i]
    if best is None or v>best[0]: best=(v,sx,sy,w,h,i[0]-px,i[1]-px)
print(ziel,[round(float(z),3) for z in best]); v,sx,sy,w,h,oy,ox=best
a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(float); ys=np.clip(np.arange(H)+oy,0,h-1); xs=np.clip(np.arange(W)+ox,0,w-1); a=a[ys][:,xs]
b=np.dstack([nd.gaussian_filter(a[...,i],.8) for i in range(3)]); Image.fromarray(np.clip((a+.35*(a-b))*hell+1,0,255).astype('uint8')).save(G+ziel+'.png')
