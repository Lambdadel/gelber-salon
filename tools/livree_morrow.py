"""Morrow ohne Mütze (Canva-Blatt vorn/Seite/hinten) auf Hales Livree -> spr_morrow_livree*@L.png"""
import numpy as np, glob
from PIL import Image
from scipy import ndimage as nd
import livree_kopf as K
G=K.G; S=Image.open(K.os.path.join(K.os.path.dirname(K.os.path.abspath(__file__)),'ref/livree/fertig/morrow.png')).convert('RGB')
a=np.array(S).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]; o=~((r>g+40)&(b>g+40)); W=a.shape[1]//3; KO={}
for i,n in enumerate('fsb'):
    c=a[:,i*W:(i+1)*W]; m=o[:,i*W:(i+1)*W].copy(); L,q=nd.label(m); m=L==1+int(np.argmax(nd.sum(m,L,range(1,q+1)))); ys,xs=np.where(m); y0=ys.min(); H=ys.max()+1-y0
    R,GG,B=c[...,0],c[...,1],c[...,2]; h=int(H*.165); haut=(R>GG+14)&(GG>B-4); weiss=(R>170)&(GG>165)&(B>150); blau=(B>R+4)
    z=np.zeros_like(m); z[y0:y0+h]=1; k=m&z&~weiss&~(blau&(np.arange(c.shape[0])[:,None]>y0+H*.075)); L,q=nd.label(k); k=L==1+int(np.argmax(nd.sum(k,L,range(1,q+1)))); k=nd.binary_fill_holes(k)
    ys,xs=np.where(k); im=np.dstack([c,np.where(k,255,0)])[ys.min():ys.max()+1,xs.min():xs.max()+1].astype('uint8'); KO[n]=(Image.fromarray(im,'RGBA'),H)
ART={'':'s'*10+'ffb'+'f'*6+'b'*6,'_act':'ssffbb','_act2':'ssbbff','_sit':'s','_sitb':'b'}
for suf,c in K.CNT.items():
    A=Image.open(f'{G}spr_morrow{suf}@100.png').convert('RGBA'); B=Image.open(f'{G}spr_hale_livree{suf}@100.png').convert('RGBA'); fa,fb=A.width//c,B.width//c; out=Image.new('RGBA',A.size)
    for i in range(c):
        cb=K.arr(B.crop((i*fb,0,i*fb+fb,B.height))); art=ART[suf][i]; m=K.kopf_hale(cb,100); yb,xb=np.where(m); t=cb.copy(); t[m]=0
        im,H=KO[art]; k=101/H*(.92 if suf in('_sit','_sitb') else 1); s=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS); q=np.array(s); q[...,3]=np.where(q[...,3]>120,255,0); s=Image.fromarray(q)
        T=Image.new('RGBA',(fb+200,cb.shape[0]+40)); T.alpha_composite(Image.fromarray(t.astype('uint8'),'RGBA'),(100,40))
        cx=int(round((xb.min()+xb.max()+1)/2)); T.alpha_composite(s,(100+cx-s.width//2,40+yb.max()+1-s.height+(2 if art=='f' else 0)))
        x=100-(fa-fb)//2; out.alpha_composite(T.crop((x,40,x+fa,40+cb.shape[0])).crop((0,cb.shape[0]-A.height,fa,cb.shape[0])),(i*fa,0))
    out.save(f'/tmp/w/liv/morrow{suf}.png')
    for p in glob.glob(f'{G}spr_morrow{suf}@*.png'):
        L=p.split('@')[1][:-4]; z=Image.open(p); w=z.width//c; t=Image.new('RGBA',z.size)
        for i in range(c):
            f=out.crop((i*fa,0,i*fa+fa,out.height)); f=f if L=='100' else f.resize((w,z.height),Image.LANCZOS)
            q=np.array(f); q[...,3]=np.where(q[...,3]>110,255,0); t.paste(Image.fromarray(q),(i*w,0))
        t.save(f'{G}spr_morrow_livree{suf}@{L}.png')
