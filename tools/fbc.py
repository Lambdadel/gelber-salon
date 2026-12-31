import math, numpy as np
from PIL import Image
def fb_cycle(fr):
    a=np.asarray(fr); m=a[...,3]>0; ys=np.where(m.any(1))[0]; top,bot=ys[0],ys[-1]; H=bot-top+1
    tor=m[top+int(H*.3):top+int(H*.5)]; xs=np.where(tor.any(0))[0]; cx=int(round((xs[0]+xs[-1])/2))
    knee=top+int(H*.72)
    w,h=fr.size; out=[]
    for k in range(6):
        ph=2*math.pi*k/6
        lL=round(max(0,math.sin(ph))*H*0.04); lR=round(max(0,-math.sin(ph))*H*0.04)
        bob=-round(abs(math.sin(ph))*max(1,H*0.015))
        b=a.copy()
        for (x0,x1,lift) in ((0,cx,lL),(cx,w,lR)):
            if lift<=0: continue
            seg=a[knee:bot+1,x0:x1].copy()
            b[knee:bot+1,x0:x1,3]=0
            # unteres Bein anheben: verkürzt (Knie gebeugt)
            b[knee-lift:bot+1-lift,x0:x1]=np.where(seg[...,3:4]>0,seg,b[knee-lift:bot+1-lift,x0:x1])
        im=Image.fromarray(b,'RGBA'); c=Image.new('RGBA',(w,h),(0,0,0,0)); c.paste(im,(0,bob),im)
        out.append(c)
    return out

