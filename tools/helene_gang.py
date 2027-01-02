"""Hélène im weißen Kleid (Carcosa): Gang und Stand aus einem Canva-Blatt (oben vier Gangbilder, unten Seite, vorn, hinten).
helene_gang.py <grosses jpg> <freigestellte vorschau png> <zielordner>   danach gang_ruhig.py für ruhigen Kopf und Zwischenschritte"""
import sys,glob,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
big,vor,Z=sys.argv[1:4]; G='adventure/gfx/'; v=Image.open(vor).convert('RGBA'); S=10; W,H=v.width*S,v.height*S
im=np.array(Image.open(big).convert('RGB').resize((W,H),Image.LANCZOS)).astype(float); al=np.array(v.split()[3].resize((W,H),Image.BICUBIC)).astype(float)/255; m=al>.5
L,n=nd.label(m,np.ones((3,3))); s=nd.sum(m,L,range(1,n+1)); ids=[i+1 for i in np.argsort(s)[-7:]]; bb={i:nd.find_objects((L==i).astype(int))[0] for i in ids}
mid=H/2; ids.sort(key=lambda i:((bb[i][0].start+bb[i][0].stop)/2>mid,bb[i][1].start)); hoch=[bb[i][0].stop-bb[i][0].start for i in ids]; print(hoch)
def fig(j,hh,w,h):
    i=ids[j]; b=bb[i]; k=(hh+2)/max(hoch); a=(al*(L==i))[b]; f=im[b]; nh,nw=round(a.shape[0]*k),round(a.shape[1]*k); R=lambda z:np.array(Image.fromarray(z.astype('float32')).resize((nw,nh),Image.BOX))
    A=R(a); q=np.dstack([R(f[...,c]*a)/np.maximum(A,.02) for c in range(3)]); u=np.dstack([nd.gaussian_filter(q[...,c],.7) for c in range(3)]); q=np.clip(q+.4*(q-u),0,255)
    o=np.zeros((h,w,4)); k0=A[:max(2,round(nh*.5))]>.5; cx=np.where(k0)[1].mean() if j<4 else nw/2; x0=round(w/2-cx); y0=h-1-nh
    for y in range(nh):
        for x in range(nw):
            if A[y,x]>.5 and 0<=x+x0<w and 0<=y+y0<h: o[y+y0,x+x0]=[*q[y,x],255]
    return o
for p in sorted(glob.glob(G+'spr_helene@*.png')):
    hh=int(re.search('@(\\d+)',p)[1]); h=Image.open(p).height; w=2*round(hh*.42); B=[fig(j,hh,w,h) for j in range(7)]
    F=[B[0],B[0],B[1],B[1],B[2],B[2],B[3],B[3],B[4],B[4],B[5],B[5],B[6]]+[B[5]]*6+[B[6]]*6
    Image.fromarray(np.hstack(F).round().astype('uint8'),'RGBA').save(f'{Z}/spr_helene@{hh}.png')
