"""Laufset einer Spielfigur (Posen) mit dem Aussehen einer anderen Figur aus Canva übernehmen.
Vorlagen: 4x2 (Seite 0-7) und 4x3 (vorn 13-18, hinten 19-24), je Pose ein eigenes Canva-Bild auf weißem Grund.
Aufruf: skin_blatt.py <seite.jpg> <vornhinten.jpg> <ziel> <posenfigur>   z. B. ... helene22 marchand"""
import sys, glob, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lauf_blatt import klein, mitte, hoehe, G, frei
Image.MAX_IMAGE_PIXELS=None
def zellen(pfad,cols,rows):
    """Freistellen über die kleine Canva-Vorschau (<pfad ohne .jpg>.vor.png), dann nach Rasterzellen schneiden."""
    a=frei(pfad,pfad[:-4]+'.vor.png'); H,Wd=a.shape[:2]; cw=Wd/cols; ch=H/rows; out=[]
    for n in range(cols*rows):
        c=a[round((n//cols)*ch):round((n//cols+1)*ch),round((n%cols)*cw):round((n%cols+1)*cw)].copy(); fg=c[...,3]>0; L2,k2=nd.label(fg)
        if k2>1:
            S=nd.sum(fg,L2,range(1,k2+1)); gr=int(np.argmax(S))+1; ys,xs=np.where(L2==gr); keep=np.zeros_like(fg)
            for q in range(1,k2+1):
                yq,xq=np.where(L2==q)
                if q==gr or (S[q-1]>40 and xs.min()-6<=xq.mean()<=xs.max()+6 and ys.min()-6<=yq.mean()<=ys.max()+6): keep|=L2==q
            c[~keep]=0
        im=Image.fromarray(c,'RGBA'); out.append(im.crop(im.getbbox()))
    return out
def baue(seite,vh,n,pose):
    S=zellen(seite,4,2); V=zellen(vh,4,3); neu={i:S[i] for i in range(8)}; neu.update({13+i:V[i] for i in range(12)})
    P=Image.open(f'{G}spr_{pose}@100.png').convert('RGBA'); pw=P.width//25; pf=lambda i:P.crop((i*pw,0,i*pw+pw,P.height))
    bez=lambda i: 8 if i<8 else 10 if i<19 else 12
    for p in glob.glob(f'{G}spr_{n}@*.png'):
        alt=Image.open(p).convert('RGBA'); zw=alt.width//25; o=alt.copy(); f=lambda i:alt.crop((i*zw,0,i*zw+zw,alt.height))
        for i,im in neu.items():
            b=bez(i); ziel=hoehe(f(b))*hoehe(pf(i))/hoehe(pf(b)); s=klein(im,ziel/im.height); bot=f(b).getbbox()[3]
            if s.width>zw: s=s.crop(((s.width-zw)//2,0,(s.width-zw)//2+zw,s.height))
            m=mitte(s); x=round(zw/2-m); x=max(0,min(zw-s.width,x)); t=Image.new('RGBA',(zw,alt.height)); t.paste(s,(x,max(0,bot-s.height)))
            o.paste(t,(i*zw,0))
        o.save(p)
    print(n,'fertig',len(glob.glob(f'{G}spr_{n}@*.png')),'Stufen')
if __name__=='__main__': baue(*sys.argv[1:5])
