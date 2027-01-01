"""Canva-Tierblatt (rosa Grund) -> Einzelbilder tier_<name>_<i>.png. tier_blatt.py blatt.jpg spalten zeilen name:hoehe[:von-bis],...
hoehe = Zielhöhe in Spielpixeln für das höchste Bild der Gruppe; von-bis = Zellen (0-basiert, inklusiv) dieser Gruppe. Alle Bilder einer Gruppe im selben Maßstab, Fußlinie unten."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from lauf_blatt import frei,G
from stand_blatt import zellen
def baue(blatt,sp,ze,gruppen):
    vor=blatt[:-4]+'.vor.png'
    if not os.path.exists(vor): a=Image.open(blatt).convert('RGB'); a.resize((a.width//4,a.height//4),Image.BOX).save(vor)
    c=zellen(frei(blatt,vor),sp,ze)
    for gr in gruppen.split(','):
        t=gr.split(':'); n=t[0]; h=float(t[1]); a,b=(map(int,t[2].split('-')) if len(t)>2 else (0,sp*ze-1))
        z=[c[i] for i in range(a,b+1)]; k=h/max(x.height for x in z if x is not None)
        for i,x in enumerate(z):
            if x is None: print(n,i,'fehlt'); continue
            w,hh=max(1,round(x.width*k)),max(1,round(x.height*k)); s=x.resize((w,hh),Image.LANCZOS); p=np.array(s); p[...,3]=np.where(p[...,3]>110,255,0); r,g_,bl=p[...,0].astype(int),p[...,1].astype(int),p[...,2].astype(int); m=(r>g_+28)&(bl>g_+28); gr=((r+g_+bl)//3); mm=np.minimum(r,bl); p[...,0]=np.where(m,np.minimum(r,g_+18),r); p[...,2]=np.where(m,np.minimum(bl,g_+14),bl); Image.fromarray(p,'RGBA').save(f'{G}tier_{n}_{i}.png'); print(n,i,(w,hh))
if __name__=='__main__': baue(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
