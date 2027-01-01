# Sébastien Vautrin 1922/23 für den Rückblick: die Vautrin-Blätter in Trauerschwarz mit dunklerem Haar (gleiche Canva-Posen, nur umgefärbt).
import glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
G='adventure/gfx/'
HAAR=np.array([[30,24,22],[62,50,44],[104,92,84],[150,140,132]],float)
def ramp(R,l):
    x=np.clip(l,0,1)*(len(R)-1); i=np.minimum(x.astype(int),len(R)-2); f=(x-i)[...,None]; return R[i]*(1-f)+R[i+1]*f
def frame(a):
    al=a[...,3]>0; ys,xs=np.where(al)
    if len(ys)==0: return a
    top,bot=ys.min(),ys.max(); h=bot-top+1; r,g,b=[a[...,i].astype(int) for i in range(3)]; lum=r*.3+g*.59+b*.11
    o=a.copy()
    lila=al&(r>g+8)&(b>g+8)            # Anzug
    if lila.any():
        l=np.clip(lum/140,0,1); c=np.stack([16+l*46,16+l*44,20+l*50],-1); o[...,:3][lila]=c[lila].astype('uint8')
    sat=np.maximum(np.maximum(r,g),b)-np.minimum(np.minimum(r,g),b)
    grau=al&(sat<26)&(lum>95)&~lila; zone=np.zeros_like(al); zone[top:top+int(h*.2)]=True; m=grau&zone
    L,k=nd.label(m,np.ones((3,3))); kopf=set(np.unique(L[top:top+max(2,int(h*.07))]))-{0}; m=np.isin(L,list(kopf))
    if m.sum():
        lo,hi=np.percentile(lum[m],3),np.percentile(lum[m],97); n=np.clip((lum-lo)/max(1,hi-lo),0,1); o[...,:3][m]=ramp(HAAR,n)[m].astype('uint8')
    return o
def blatt(f,z,n):
    im=np.asarray(Image.open(f).convert('RGBA')).copy(); w=im.shape[1]//n
    for i in range(n): im[:,i*w:(i+1)*w]=frame(im[:,i*w:(i+1)*w])
    Image.fromarray(im,'RGBA').save(z)
for f in glob.glob(G+'spr_vautrin@*.png'): blatt(f,f.replace('spr_vautrin@','spr_seb22@'),25)
print('ok',len(glob.glob(G+'spr_seb22@*.png')))
