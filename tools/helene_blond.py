# Hélène blond, wie die Texte sie beschreiben (Max, 31.12.): braunes Haar in allen Hélène-Blättern nach Helligkeit auf Blond umfärben.
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
G='adventure/gfx/'
RAMP=np.array([[78,58,28],[150,116,58],[206,168,92],[236,206,136],[250,232,176]],float)
def blond(lum):  # lum 0..1 -> Farbe
    x=np.clip(lum,0,1)*(len(RAMP)-1); i=np.minimum(x.astype(int),len(RAMP)-2); f=(x-i)[...,None]; return RAMP[i]*(1-f)+RAMP[i+1]*f
def frame(a,teil):
    al=a[...,3]>0; ys,xs=np.where(al)
    if len(ys)==0: return a
    top,bot=ys.min(),ys.max(); h=bot-top+1; r,g,b=[a[...,i].astype(int) for i in range(3)]
    lum=(r*.3+g*.59+b*.11)
    braun=al&(r>=g)&(g>=b-4)&(r-b>10)&(lum<128)&(r-b<95)
    zone=np.zeros_like(al); zone[top:top+int(h*teil)]=True
    m=braun&zone
    # nur Flächen, die mit dem Kopf zusammenhängen (oberste 12 %)
    L,k=nd.label(m,np.ones((3,3))); kopf=set(np.unique(L[top:top+max(2,int(h*.12))]))-{0}; m=np.isin(L,list(kopf))
    if m.sum()==0: return a
    lo,hi=np.percentile(lum[m],3),np.percentile(lum[m],97); n=np.clip((lum-lo)/max(1,hi-lo),0,1)**0.85
    c=blond(n); o=a.copy(); o[...,:3][m]=c[m].astype('uint8'); return o
def blatt(f,teil,n=None):
    im=np.asarray(Image.open(f).convert('RGBA')).copy(); n=n or 25; w=im.shape[1]//n
    for i in range(n): im[:,i*w:(i+1)*w]=frame(im[:,i*w:(i+1)*w],teil)
    Image.fromarray(im,'RGBA').save(f)
for f in glob.glob(G+'spr_helene22@*.png'): blatt(f,0.20)
for f in glob.glob(G+'spr_helene@*.png'): blatt(f,0.50)
for f in glob.glob(G+'spr_helene_*@*.png'): blatt(f,0.50,1)
print('ok')
