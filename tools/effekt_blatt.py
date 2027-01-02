"""Effektbild auf Schwarz -> Streifen mit Helligkeit als Deckkraft. effekt_blatt.py blatt.jpg spalten zeilen zellen(z.B. 0-3) breite höhe ziel.png [stärke]"""
import sys,os,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
b,sp,ze,li,w,h,z=sys.argv[1:8]; st=float(sys.argv[8]) if len(sys.argv)>8 else 1.15; sp,ze,w,h=int(sp),int(ze),int(w),int(h)
im=Image.open(b).convert('RGB'); im=im.resize((1800,round(1800*im.height/im.width)),Image.BOX); a=np.array(im).astype(float); cw,ch=a.shape[1]/sp,a.shape[0]/ze
lo,hi=(li.split('-')+[li])[:2] if '-' in li else (li,li); Z=[]
for q in range(int(lo),int(hi)+1):
    g=[float(x)*a.shape[1] for x in os.environ.get('GRENZEN','').split()] or [cw*j for j in range(sp+1)]   # GRENZEN: Spaltengrenzen als Anteil der Breite
    c=a[int(q//sp*ch)+6:int((q//sp+1)*ch)-6,int(g[q%sp])+2:int(g[q%sp+1])-2]; m=c.max(2)>40; ys,xs=m.any(1).nonzero()[0],m.any(0).nonzero()[0]; Z.append((c,xs[0],ys[0],xs[-1]+1,ys[-1]+1))
bw=max((x1-x0)/w for _,x0,_,x1,_ in Z); bh=max((y1-y0)/h for _,_,y0,_,y1 in Z); S=max(bw,bh) if len(Z)>1 else None; O=Image.new('RGBA',(w*len(Z),h))
for i,(c,x0,y0,x1,y1) in enumerate(Z):
    c=c[y0:y1,x0:x1]; al=np.clip(np.clip(c.max(2)-14,0,255)*st,0,255); rgb=np.clip(c/np.maximum(c.max(2,keepdims=True),1)*np.maximum(c.max(2,keepdims=True),170),0,255)
    p=np.dstack([rgb*al[...,None]/255,al]).astype('float32'); tw,th=(max(1,round((x1-x0)/S)),max(1,round((y1-y0)/S))) if S else (w,h)
    k=[np.array(Image.fromarray(p[...,j]).resize((tw,th),Image.BOX)) for j in range(4)]; A=k[3]/255; o=np.dstack([np.clip(q/np.maximum(A,.02),0,255) for q in k[:3]]+[k[3]]).astype('uint8'); o[o[...,3]<10]=0
    O.paste(Image.fromarray(o,'RGBA'),(i*w+(w-tw)//2,h-th))
O.save(z); print(z.split('/')[-1],O.size)
