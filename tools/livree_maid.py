"""Dienstmädchen-Bilder (Canva, 200-px-Blätter in tools/ref/livree/fertig/) -> spr_<marchand|albers>_livree[_act|_act2|_sit|_sitb]@L.png"""
import numpy as np, os, sys, glob
from PIL import Image
from scipy import ndimage as nd
from fbc import fb_cycle
H=os.path.dirname(os.path.abspath(__file__)); G=H+'/../adventure/gfx/'; Q=H+'/ref/livree/fertig/'
CNT={'':25,'_act':6,'_act2':6,'_sit':1,'_sitb':1}
def frei(im):
    a=np.array(im.convert('RGBA')).astype(int)
    if (a[...,3]>200).mean()>.9:   # Magenta-Grund
        r,g,b=a[...,0],a[...,1],a[...,2]; a[(r>g+45)&(b>g+45)]=0
    a[...,3]=np.where(a[...,3]>120,255,0); L,n=nd.label(a[...,3]>0,np.ones((3,3)))
    return a,L,n
def blatt(name,cols,rows,n):
    a,L,k=frei(Image.open(Q+name+'.png')); W=a.shape[1]/cols; Z=a.shape[0]/rows; S=nd.sum(L>0,L,range(1,k+1)); C=nd.center_of_mass(L>0,L,range(1,k+1)); out=[]
    for i in range(n):
        m=np.zeros(L.shape,bool)
        for j,(s,c) in enumerate(zip(S,C)):
            if s>=6*(a.shape[0]/200)**2 and int(c[1]//W)==i%cols and int(c[0]//Z)==i//cols: m|=L==j+1
        o=a.copy(); o[~m]=0
        dunkel=(o[...,3]>0)&(o[...,:3].max(2)<70); o[dunkel,:3]=(o[dunkel,:3]*.8+[20,19,22]).astype(int)   # Strümpfe/Schuhe nicht im Dunkeln verlieren
        ys=np.where(o[...,3]>0)[0]
        if name=='maid_lauf':   # Strümpfe wie auf dem Standblatt braungrau, Schuhe schwarz
            z=np.arange(o.shape[0])[:,None]; hh=ys.max()+1-ys.min(); st=dunkel&(z>ys.min()+hh*.72)&(z<ys.max()-hh*.075); l=o[...,:3].mean(2); o[st,0]=l[st]*1.1+36; o[st,1]=l[st]*.95+28; o[st,2]=l[st]*.95+28
        im=Image.fromarray(o.astype('uint8'),'RGBA'); out.append(im.crop(im.getbbox()))
    return out
def torso(al):
    ys=np.where(al.any(1))[0]; h=ys[-1]+1-ys[0]; r=al[ys[0]+int(h*.22):ys[0]+int(h*.42)]; xs=np.where(r.any(0))[0]; return (xs[0]+xs[-1]+1)/2
def fit(s,cell):
    al=np.array(cell)[...,3]>60; ys=np.where(al.any(1))[0]; th=ys[-1]+1-ys[0]; k=th/s.height
    s=s.resize((max(1,round(s.width*k)),th),Image.LANCZOS); a=np.array(s); a[...,3]=np.where(a[...,3]>120,255,0); s=Image.fromarray(a)
    x=int(round(torso(al)-torso(a[...,3]>0))); t=Image.new('RGBA',(cell.width+400,cell.height)); t.alpha_composite(s,(x+200,ys[0])); return t.crop((200,0,200+cell.width,cell.height))
def albers_kopf(o,cell,art):
    """Kopf des Dienstmädchens durch Albers' Kopf ersetzen, weißes Häubchen darauf"""
    a=np.array(o).astype(int); c=np.array(cell).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]; op=a[...,3]>60
    r2,g2,b2=c[...,0],c[...,1],c[...,2]; oc=c[...,3]>60
    blond=oc&(r2>125)&(g2>r2*.62)&(b2<g2*.86)&(r2>g2)
    L,n=nd.label(blond); s=nd.sum(blond,L,range(1,n+1)); m=L==1+int(np.argmax(s)); y,x=np.where(m); t,x0,x1=y.min(),x.min(),x.max()
    h=16; z=np.zeros_like(oc); z[max(0,t-1):t+h,max(0,x0-2):x1+4]=1
    kleid=((g2>r2+4)&(g2>=b2))|((r2>200)&(b2>185))|((r2<75)&(g2<80))&(np.arange(c.shape[0])[:,None]>t+12)
    K=oc&z&~kleid; L,n=nd.label(K,np.ones((3,3))); K=L==1+int(np.argmax(nd.sum(K,L,range(1,n+1)))); K=nd.binary_fill_holes(K)&oc
    # Kopf des Mädchens: schwarzes Haar oben + Gesicht + Häubchen
    haar=op&(a[...,:3].max(2)<62)&~(g>r+6); haar[int(np.where(op)[0].min()+(np.where(op)[0].max()-np.where(op)[0].min())*.5):]=0
    L,n=nd.label(haar,np.ones((3,3))); m=L==1+int(np.argmax(nd.sum(haar,L,range(1,n+1)))); hy,hx=np.where(m); top=max(0,hy.min()-4)
    gr=(g>r+6)&(g>=b); weg=np.zeros_like(op); weg[top:hy.min()+15,max(0,hx.min()-3):hx.max()+5]=1
    kragen=(r>190)&(b>180)&(np.arange(a.shape[0])[:,None]>hy.min()+9); weg&=op&~gr&~kragen
    a[weg]=0; ky,kx=np.where(K); wy,wx=np.where(weg)
    dy=wy.max()-ky.max()+3; dx=round(np.median(wx)-np.median(kx)); t2=ky.min()+dy
    out=np.zeros((a.shape[0]+20,a.shape[1],4),int); out[20:]=a
    P=[]
    for yy,xx in zip(ky,kx):
        Y,X=yy+dy+20,xx+dx
        if 0<=Y<out.shape[0] and 0<=X<out.shape[1]: out[Y,X]=c[yy,xx]; P.append((Y,X))
    P=np.array(P); t2=P[:,0].min()   # Häubchen: gewölbter weißer Streifen oben auf dem Haar
    for X in range(P[:,1].min(),P[:,1].max()+1):
        q=P[P[:,1]==X][:,0]
        if not len(q): continue
        m0=(P[P[:,0]<=t2+3][:,1]); lo,hi=m0.min(),m0.max()
        if lo<=X<=hi: 
            y0=q.min(); out[y0,X]=(238,236,230,255); out[y0+1,X]=(206,204,200,255)
            if y0>0 and lo<X<hi and X%2==0: out[y0-1,X]=(244,242,238,255)
    im=Image.fromarray(out.astype('uint8'),'RGBA'); bb=im.getbbox(); oa=np.where(oc)[0]; f=im.crop((0,bb[1],im.width,bb[3])); r=Image.new('RGBA',cell.size); r.alpha_composite(f,(0,max(0,oa.max()+1-f.height))) if f.height<=cell.height else r.alpha_composite(f.crop((0,f.height-cell.height,f.width,f.height))); return r
def blaetter():
    B={}
    e=lambda n: os.path.exists(Q+n+'.png')
    if e('maid_lauf'): B.update({('',i):f for i,f in enumerate(blatt('maid_lauf',4,2,8))})
    if e('maid_steh'):
        v,s,h,si,sb=blatt('maid_steh',3,2,5); B.update({('',8):s,('',9):s,('',10):v,('',11):v,('',12):h,('_sit',0):si,('_sitb',0):sb})
    for n,k in(('maid_act','_act'),('maid_act2','_act2')):
        if e(n): B.update({(k,i):f for i,f in enumerate(blatt(n,3,2,6))})
    return B
def bau(n):
    B=blaetter()
    for suf,c in CNT.items():
        if not any(k[0]==suf for k in B): continue
        A=Image.open(f'{G}spr_{n}{suf}@100.png').convert('RGBA'); w=A.width//c; o=Image.new('RGBA',A.size)
        for i in range(c):
            cell=A.crop((i*w,0,i*w+w,A.height))
            if (suf,i) in B:
                f=fit(B[suf,i],cell)
                if n=='albers': f=albers_kopf(f,cell,i)
                o.alpha_composite(f,(i*w,0))
        if suf=='' and ('',10) in B:
            for st,dst in((10,13),(12,19)):
                cyc=fb_cycle(o.crop((st*w,0,st*w+w,o.height))); cyc=cyc[0] if isinstance(cyc,tuple) else cyc
                for k,f in enumerate(cyc[:6]): o.paste((0,0,0,0),((dst+k)*w,0,(dst+k+1)*w,o.height)); o.alpha_composite(f.convert('RGBA'),((dst+k)*w,0))
        o.save(f'/tmp/w/liv/{n}{suf}.png')
        for p in glob.glob(f'{G}spr_{n}{suf}@*.png'):
            L=p.split('@')[1][:-4]; z=Image.open(p); zw=z.width//c; t=Image.new('RGBA',z.size)
            for i in range(c):
                f=o.crop((i*w,0,i*w+w,o.height)); f=f if L=='100' else f.resize((zw,z.height),Image.LANCZOS)
                a=np.array(f); a[...,3]=np.where(a[...,3]>110,255,0); t.paste(Image.fromarray(a),(i*zw,0))
            t.save(f'{G}spr_{n}_livree{suf}@{L}.png')
if __name__=='__main__': bau(sys.argv[1])
