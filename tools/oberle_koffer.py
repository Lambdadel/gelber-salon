"""Oberle klatscht: der Koffer schwebte neben dem Bein (vorn) bzw. ließ einen losen Griff am Bein zurück (hinten). Jetzt steht er am Boden."""
import glob,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
for p in sorted(glob.glob('adventure/gfx/spr_oberle_clap*@*.png')):
    a=np.array(Image.open(p).convert('RGBA')); w=a.shape[1]//4; L=int(re.search(r'@(\d+)',p)[1]); hint='clapb' in p; info=[]
    for i in range(4):
        f=a[:,i*w:(i+1)*w].copy(); m=f[...,3]>128; ys=np.where(m.any(1))[0]; t,b=ys[0],ys[-1]; q=f[...,:3].astype(int); l,c=nd.label(m,np.ones((3,3))); s=nd.sum(m,l,range(1,c+1)); g=1+int(np.argmax(s))
        if not hint:
            H=(np.arange(len(m))[:,None]-t)/(b-t); z0=m&(H>.87)&(H<.915); lk=int(np.median([np.where(m[y])[0][0] for y in np.where(z0.any(1))[0]])); X=np.arange(w)[None]; k=m&(H>.57)&(H<.87)&(X<lk)
            n=[(X[0]*0+k[y]).sum() for y in range(len(m))]; top=next(y for y in range(len(m)) if n[y]>=max(2,L*.03)); k&=np.arange(len(m))[:,None]>=top-max(1,round(L*.02))
            kb=np.where(k.any(1))[0][-1]; d=b-kb; z=f[k]; f[k]=0; y,x=np.where(k); frei=(f[y+d,x,3]<128); f[(y+d)[frei],x[frei]]=z[frei]; info.append(d)
        else:
            H=(np.arange(len(m))[:,None]-t)/(b-t); lila=m&(H>.55)&(H<.8)&(q[...,0]-q[...,2]<30)&(q.max(2)<95)&(np.arange(w)[None]>np.where(m.any(0))[0][0]+w*.3); # Griffreste: dunkel, ohne Braun
            rand=np.zeros_like(m)
            for y in np.where(lila.any(1))[0]:
                xs=np.where(m[y])[0]; x=xs[-1]
                while x>0 and lila[y,x]: rand[y,x]=1; x-=1
            for y in np.where((H[:,0]>.55)&(H[:,0]<.795))[0]:      # dünner Stiel mit Lücke daneben
                xs=np.where(m[y])[0]; br=np.where(np.diff(xs)>1)[0]
                if len(br) and xs[-1]-xs[br[-1]+1]<max(2,L*.03): rand[y,xs[br[-1]+1]:]=1
            f[rand]=0; info.append(int(rand.sum()))
        a[:,i*w:(i+1)*w]=f
    print(p[-16:],info); Image.fromarray(a,'RGBA').save(p)
