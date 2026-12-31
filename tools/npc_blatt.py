"""Canva-Blatt (4 Spalten: vorn, Seite, Schritt, hinten; 2 Zeilen = 2 Figuren) -> Seiten-, Lauf- und Rückenbilder im 25er-Sprite. Vorderansicht bleibt."""
import sys, glob, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
from sidec import side_cycle
from fbc import fb_cycle
H=os.path.dirname(os.path.abspath(__file__)); G=H+'/../adventure/gfx/'; Q=H+'/ref/npc/fertig/'
ROCK={'bibliothekarin','boissard','cassilda','fremder','hobbs','picard','anselme'}; NEUVORN={'fremder','souffleur'}
def zellen(p):
    im=Image.open(p).convert('RGBA'); a=np.array(im).astype(int)
    if (a[...,3]>200).mean()>.9: r,g,b=a[...,0],a[...,1],a[...,2]; a[(r>g+45)&(b>g+45)]=0
    a[...,3]=np.where(a[...,3]>120,255,0); L,k=nd.label(a[...,3]>0,np.ones((3,3))); S=nd.sum(L>0,L,range(1,k+1)); C=nd.center_of_mass(L>0,L,range(1,k+1)); W=a.shape[1]/4; Z=a.shape[0]/2; out=[]
    big=[(j,int(c[0]//Z)*4+int(c[1]//W)) for j,(s,c) in enumerate(zip(S,C)) if s>1500]
    for i in range(8):
        m=np.isin(L,[j+1 for j,q in big if q==i]+[j+1 for j,(s,c) in enumerate(zip(S,C)) if 60<s<=1500 and int(c[0]//Z)*4+int(c[1]//W)==i])
        o=a.copy(); o[~m]=0; im=Image.fromarray(o.astype('uint8'),'RGBA'); out.append(im.crop(im.getbbox()))
    return out
def hart(s): a=np.array(s); a[...,3]=np.where(a[...,3]>115,255,0); return Image.fromarray(a)
def baue(n,F,S,W,B):
    ref=Image.open(f'{G}spr_{n}@100.png').convert('RGBA'); w=ref.width//25; vorn=ref.crop((10*w,0,11*w,ref.height)); bb=vorn.getbbox(); k=(bb[3]-bb[1])/F.height; bot=bb[3]
    def z(im):
        s=hart(im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)); c=Image.new('RGBA',(w,ref.height)); al=np.array(s)[...,3]>0; h=al.shape[0]; t=np.where(al[int(h*.25):int(h*.5)].any(0))[0]; x=round(w/2-(t[0]+t[-1]+1)/2) if n!='gaertner' else (w-s.width)//2; x=max(0,min(w-s.width,x)); c.alpha_composite(s,(x,max(0,bot-s.height))); return c
    cs,cw,cb=z(S),z(W),z(B); vorn=z(F) if n in NEUVORN else vorn
    r=None if n in ROCK else side_cycle(cw); cyc=r[0] if r else [cw,cw,cs,cs]*2
    o=Image.new('RGBA',ref.size); fr=list(cyc[:8])+[cs,cs,vorn,vorn,cb]+fb_cycle(vorn)[:6]+fb_cycle(cb)[:6]
    for i,f in enumerate(fr): o.paste(f,(i*w,0))
    for p in glob.glob(f'{G}spr_{n}@*.png'):
        L=p.split('@')[1][:-4]; alt=Image.open(p).convert('RGBA'); zw=alt.width//25; t=Image.new('RGBA',alt.size)
        for i,f in enumerate(fr):
            if n not in NEUVORN and i in(10,11): t.paste(alt.crop((i*zw,0,i*zw+zw,alt.height)),(i*zw,0)); continue
            t.paste(f if L=='100' else hart(f.resize((zw,alt.height),Image.LANCZOS)),(i*zw,0))
        t.save(p)
    o.save(f'/tmp/w/npc/{n}.png')
for p in sys.argv[1:]:
    c=zellen(f'{Q}{p}.png')
    for i,n in enumerate(p.split('_')): baue(n,*c[i*4:i*4+4]); print(n)
