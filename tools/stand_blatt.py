"""Canva-Standblatt -> Standbilder 8-12 und Einzelposen. stand_blatt.py ordner name spalten zeilen slot,slot,...
Slots: seite vorn hinten pose:<suffix> clap:<suffix>:<bild,bild> -   (ordner enthält <name>_st.jpg und <name>_st.vor.png)
Größe: Höhe der stehenden Figur des Blatts entspricht der bisherigen Höhe im Spiel."""
import sys,glob,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from lauf_blatt import frei,klein,mitte,hoehe,G
def zellen(a,sp,ze):
    H,W=a.shape[:2];L,k=nd.label(a[...,3]>0,np.ones((3,3)));S=nd.sum(L>0,L,range(1,k+1));C=nd.center_of_mass(L>0,L,range(1,k+1));out=[None]*(sp*ze)
    for q in range(sp*ze):
        m=np.zeros(L.shape,bool)
        for j,(s,c) in enumerate(zip(S,C)):
            if s>150 and int(c[0]/(H/ze))*sp+int(c[1]/(W/sp))==q: m|=L==j+1
        if m.sum()<4000: continue
        o=a.copy();o[~m]=0;im=Image.fromarray(o,'RGBA');out[q]=im.crop(im.getbbox())
    return out
def baue(d,n,sp,ze,slots):
    c=zellen(frei(f'{d}/{n}_st.jpg',f'{d}/{n}_st.vor.png'),sp,ze);sl=slots.split(',')
    ste=[c[i] for i,s in enumerate(sl) if s in('seite','vorn','hinten')];H=np.median([x.height for x in ste or [x for x in c if x is not None and x.height>1.6*x.width]])
    for p in glob.glob(f'{G}spr_{n}@*.png'):
        L=p.split('@')[1][:-4];alt=Image.open(p).convert('RGBA');w=alt.width//25;b=alt.crop((10*w,0,11*w,alt.height)).getbbox();bot=b[3];k=(b[3]-b[1])/H if '--k' not in sys.argv else 0
        def bild(im,W,ht,bo,kf=k):
            s=klein(im,kf);t=Image.new('RGBA',(W,ht));x=max(0,min(W-s.width,round(W/2-mitte(s,.55,.95)))) if s.width<=W else 0;t.paste(s,(x,bo-s.height));return t
        clap={}
        for i,s in enumerate(sl):
            if c[i] is None or s=='-': continue
            if s in('seite','vorn','hinten'):
                kk=(b[3]-b[1])/c[i].height   # stehend immer genau gleich hoch
                for q in {'seite':(8,9),'vorn':(10,11),'hinten':(12,)}[s]: alt.paste(bild(c[i],w,alt.height,bot,kk),(q*w,0))
            elif s.startswith('pose:'):
                f=f'{G}spr_{n}_{s[5:]}@{L}.png';o=Image.open(f).convert('RGBA') if os.path.exists(f) else alt.crop((0,0,w,alt.height));W=max(o.width,2*int(klein(c[i],k).width/2+1)+2);W+=(W-o.width)%2;bo=o.getbbox()[3];bild(c[i],W,o.height,bo).save(f)
            elif s.startswith('clap:'): _,sf,q=s.split(':');clap.setdefault(sf,{})[int(q)]=c[i]
        for sf,v in clap.items():
            f=f'{G}spr_{n}_{sf}@{L}.png';o=Image.open(f).convert('RGBA');W=round(o.width/4);bo=o.getbbox()[3];t=Image.new('RGBA',(W*4,o.height))
            for q in range(4): t.paste(bild(v[q%2],W,o.height,bo),(q*W,0))
            t.save(f)
        alt.save(p)
if __name__=='__main__': a=sys.argv;baue(a[1],a[2],int(a[3]),int(a[4]),a[5])
