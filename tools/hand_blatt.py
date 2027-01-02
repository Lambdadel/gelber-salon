"""Streichelnde Hand (Canva) freistellen, auf 190 px verkleinern und den Ärmel je Spielfigur umfärben -> nah_hand_<figur>.png"""
import sys,numpy as np
from PIL import Image
from leben_blatt import farbfrei,G
Z=sys.argv[2] if len(sys.argv)>2 else G
a=farbfrei(sys.argv[1]).astype('float32'); al=a[...,3:]/255; H,W=a.shape[:2]; n=(190,round(190*H/W)); a[...,:3]*=al
c=[np.array(Image.fromarray(a[...,i]).resize(n,Image.BOX)) for i in range(4)]; A=c[3]/255
o=np.dstack([np.clip(x/np.maximum(A,.02),0,255) for x in c[:3]]); m=A>.5
yy,xx=np.mgrid[0:n[1],0:n[0]]; s=190/200
# Ärmel: rechts der Manschette (Gerade durch ihre Außenkante), Manschette selbst bleibt weiß
r,g,b=o[...,0],o[...,1],o[...,2]; seite=(xx-126*s)*(62-30)-(yy-30*s)*(146-126)>0; weiss=(r>150)&(b>.62*r); arm=seite&m&~weiss
hell=(o.max(2)/255)
def farbe(ton):
    q=o.copy(); h=np.clip(hell*1.15,0,1)[...,None]; q[arm]=(np.array(ton)*h)[arm]; return np.dstack([q,np.where(m,255,0)]).astype('uint8')
T={'hale':(150,112,72),'morrow':(70,84,128),'albers':(92,108,58),'marchand':(196,20,32),'ashby':(122,34,106)}
for k,t in T.items():
    q=farbe(t); q[~m]=0; Image.fromarray(q,'RGBA').save(f'{Z}/nah_hand_{k}.png')
