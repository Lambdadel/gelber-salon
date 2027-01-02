# fx_kerze.png: sechs Kerzenflammen 3x4, aus fx_flamme_l (Canva) flächengemittelt und am Docht zentriert
from PIL import Image
import numpy as np,os
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../adventure/gfx/')
f=Image.open(G+'fx_flamme_l.png').convert('RGBA');n=f.width//13;O=Image.new('RGBA',(n*3,4))
for k in range(n):
  c=np.asarray(f.crop((k*13,0,k*13+13,24))).astype(float);al=c[...,3]
  ys=np.where(al.max(1)>60)[0];t,b=ys[0],ys[-1]+1;cx=(al[b-3:b]*np.arange(13)).sum()/al[b-3:b].sum()+.5;b-=3
  h=b-t;H=4 if h>15 else 3
  for j in range(H):
    for i in range(3):
      y0,y1,x0=t+h*j/H,t+h*(j+1)/H,cx-4.5+i*3;ac=np.zeros(4)
      for yy in range(int(y0),min(24,int(np.ceil(y1)))):
        for xx in range(max(0,int(np.floor(x0))),min(13,int(np.ceil(x0+3)))):
          q=(min(y1,yy+1)-max(y0,yy))*(min(x0+3,xx+1)-max(x0,xx))
          if q>0:ac[:3]+=c[yy,xx,:3]*al[yy,xx]*q;ac[3]+=al[yy,xx]*q
      if ac[3]>0:O.putpixel((k*3+i,4-H+j),tuple(int(v) for v in ac[:3]/ac[3])+(min(255,int(ac[3]/((y1-y0)*3)*(1.2 if i==1 else .5))),))
O.save(G+'fx_kerze.png')
