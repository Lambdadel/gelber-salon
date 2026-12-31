"""Setzt den Kopf einer Figur (Canva-Sprite) auf Hales Livree-Bilder (Canva): spr_<figur>_livree[_act|_act2|_sit|_sitb]@L.png"""
import numpy as np, os, sys, glob
from PIL import Image
from scipy import ndimage as nd
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx/')
CNT={'':25,'_act':6,'_act2':6,'_sit':1,'_sitb':1}
def arr(im): return np.array(im.convert('RGBA')).astype(int)
def ch(a): return a[...,0],a[...,1],a[...,2],a[...,3]>60
def ashby_hair(a): r,g,b,o=ch(a); return o&(r>85)&(g<r*.62)&(b<g*.75+8)
def ashby_not(a):  # Kleidung: Lila, Schal, Weiß
    r,g,b,o=ch(a); return (b>g+10)&(r>g+14)|((g>r*.62)&(b<g*.6)&(r>90))|((r>190)&(g>185)&(b>165))
def hale_kopf(a):
    r,g,b,o=ch(a); gruen=(g>r+3)&(g>=b); gold=(r>85)&(g>r*.68)&(b<g*.72); weiss=(r>205)&(g>200)&(b>190)
    return o&~gruen&~gold&~weiss
def hbox(a,seed,h):
    L,n=nd.label(seed)
    if not n: return None
    s=nd.sum(seed,L,range(1,n+1)); ys,xs=np.where(L==1+int(np.argmax(s))); return ys.min(),xs.min(),xs.max()
def kopf_von(a,H):
    ok=ashby_hair(a); ys=np.where(a[...,3]>60)[0]; ok[int(ys.min()+(ys.max()-ys.min())*.62):]=False
    y0,x0,x1=hbox(a,ok,H); hh=round(H*.158); m=(a[...,3]>60)&~ashby_not(a); z=np.zeros_like(m); z[max(0,y0-1):y0+hh,max(0,x0-3):x1+4]=1; m&=z
    L,n=nd.label(m,np.ones((3,3))); s=nd.sum(m,L,range(1,n+1)); m=L==1+int(np.argmax(s)); return nd.binary_fill_holes(m)&(a[...,3]>60)
def kopf_hale(a,H):
    r,g,b,o=ch(a); haut=o&(r>g+18)&(g>b)&(r>110)&~((g>r*.68)&(b<g*.72)); grau=o&(abs(r-g)<14)&(abs(g-b)<16)&(r>78)&(r<185)
    s=haut|grau; ys=np.where(o)[0]; s[int(ys.min()+(ys.max()-ys.min())*.62):]=False
    y0,x0,x1=hbox(a,s,H); hh=round(H*.158); m=hale_kopf(a); t=y0
    while t>0 and o[t-1,x0:x1+1].any(): t-=1
    t=max(t,y0-7); z=np.zeros_like(m); z[t:t+hh,max(0,x0-3):x1+4]=1; oben=np.zeros_like(m); oben[t:t+round(H*.115),max(0,x0-2):x1+3]=1
    handschuh=(r>205)&(g>200)&(b>190); return (m&z)|(o&oben&~handschuh&~((g>r+3)&(g>=b)&(r<60)))
def bau(n,suf,kopf=None):
    c=CNT[suf]; A=Image.open(f'{G}spr_{n}{suf}@100.png').convert('RGBA'); B=Image.open(f'{G}spr_hale_livree{suf}@100.png').convert('RGBA')
    fa,fb=A.width//c,B.width//c; FW=max(fa,fb); FH=max(A.height,B.height); out=Image.new('RGBA',(fa*c,A.height))
    for i in range(c):
        ca=arr(A.crop((i*fa,0,i*fa+fa,A.height))); cb=arr(B.crop((i*fb,0,i*fb+fb,B.height)))
        try: ma=kopf_von(ca,100); mb=kopf_hale(cb,100)
        except Exception as e: print('Kopf fehlt',n,suf,i,e); continue
        ya,xa=np.where(ma); yb,xb=np.where(mb)
        o=cb.copy(); o[mb]=0
        # Halslücke: Bildpunkte unter dem Kopf bleiben, neuer Kopf wird am Kinn und an der Mitte ausgerichtet
        dy=yb.max()-ya.max(); dx=round((np.median(xb))-(np.median(xa)))
        t=np.zeros((cb.shape[0]+40,cb.shape[1],4),int); t[40:]=o
        for y,x in zip(ya,xa):
            Y,X=y+dy+40,x+dx
            if 0<=Y<t.shape[0] and 0<=X<t.shape[1]: t[Y,X]=ca[y,x]
        fr=Image.fromarray(t.astype('uint8'),'RGBA'); bb=fr.getbbox()
        # Bodenlinie und Figurenhöhe wie beim Original
        oa=np.where(ca[...,3]>60); ha=oa[0].max()+1-oa[0].min(); f2=fr.crop(bb); 
        fy=oa[0].max()+1-f2.height; fx=(fa-fb)//2+bb[0]
        out.alpha_composite(f2,(i*fa+max(0,fx),max(0,fy))) if fx>=0 else out.alpha_composite(f2.crop((-fx,0,f2.width,f2.height)),(i*fa,max(0,fy)))
    return out
if __name__=='__main__':
    n=sys.argv[1]
    for suf in CNT:
        o=bau(n,suf); o.save(f'/tmp/w/liv/{n}{suf}.png')
    # alle Größen aus der 100er-Fassung
    for suf,c in CNT.items():
        o=Image.open(f'/tmp/w/liv/{n}{suf}.png'); fw=o.width//c
        for p in glob.glob(f'{G}spr_{n}{suf}@*.png'):
            L=p.split('@')[1][:-4]; z=Image.open(p); w=z.width//c; t=Image.new('RGBA',z.size)
            for i in range(c):
                f=o.crop((i*fw,0,i*fw+fw,o.height)); f=f if L=='100' else f.resize((w,z.height),Image.LANCZOS)
                a=np.array(f); a[...,3]=np.where(a[...,3]>110,255,0); t.paste(Image.fromarray(a),(i*w,0))
            t.save(f'{G}spr_{n}_livree{suf}@{L}.png')
