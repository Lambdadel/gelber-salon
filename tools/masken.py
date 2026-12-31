"""Setzt die weiße Halbmaske auf alle Bilder der fünf Figuren (vorn/seitlich), erzeugt spr_<figur>_maske*@L.png"""
import numpy as np, os
from PIL import Image, ImageOps
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx/')
LV=[28,31,34,37,40,43,46,49,52,55,58,61,64,67,70,73,76,82,88,94,100]
# Maße bei Höhe 100: vorn (x0,x1,Augenzeile), seitlich (x0,x1,Augenzeile)
M=dict(hale=((37,47,8),(43,48,8)),marchand=((36,44,8),(41,45,9)),morrow=((40,49,9),(46,51,10)),albers=((31,39,8),(37,41,9)),ashby=((34,42,9),(39,43,9)))
W=(240,238,230,255);WS=(196,192,186,255);D=(38,32,40,255);Y=(232,196,60,255)
def fr(im,n,i): fw=im.width//n; return im.crop((i*fw,0,i*fw+fw,im.height))
def head(t):
    a=np.array(t).astype(int);ys=np.where(a[...,3].max(1)>60)[0];y0=ys[0];h=max(5,round(t.height*.13));b=a[y0:y0+h];xs=np.where(b[...,3].max(0)>60)[0];return b[:,xs[0]:xs[-1]+1],xs[0],y0
def find(T,x0,y0,c,rx,ry0,ry1):
    a=np.array(c).astype(int);h,w=T.shape[:2];best=(1e18,0,0)
    for y in range(max(0,y0+ry0),min(a.shape[0]-h,y0+ry1)+1):
        for x in range(max(0,x0-rx),min(a.shape[1]-w,x0+rx)+1):
            q=a[y:y+h,x:x+w];d=(np.abs(q[...,:3]*(q[...,3:]>60)-T[...,:3]*(T[...,3:]>60)).sum()+300*np.abs((q[...,3]>60).astype(int)-(T[...,3]>60)).sum())/(h*w)
            if d<best[0]: best=(d,x-x0,y-y0)
    return best
import json
MD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ref','maske/'); MASS=json.load(open(MD+'mass.json')); LAGE={}; BILD={}
def lage(n,art):
    """Kopf im Spielbild (Höhe 100): Oberkante und Mitte in denselben Zeilen wie im Maskenblatt"""
    if (n,art) not in LAGE:
        a=np.array(fr(Image.open(f'{G}spr_{n}@100.png').convert('RGBA'),25,10 if art=='f' else 8))[...,3]>60; t=np.where(a.any(1))[0][0]; xs=np.where(a[t+2:t+5].sum(0)>0)[0]; LAGE[n,art]=(t,(xs[0]+xs[-1]+1)/2)
    return LAGE[n,art]
def mask(c,L,side,n,dx,dy):
    """Maske aus dem Canva-Blatt (12 px = 1 Spielpixel bei Höhe 100) flächengemittelt auf den Kopf legen"""
    art='s' if side else 'f'; k=L/100; v=MASS[n+art]; t,cx=lage(n,art); B=BILD.setdefault((n,art),np.array(Image.open(f'{MD}{n}_{art}.png')).astype(float)); q=c.load(); f=12/k
    X0=v['ox']-(v['l']+v['r'])/2+cx*12; Y0=v['oy']-v['top']+t*12   # Lage des Ausschnitts in Zwölftelpixeln
    ks=np.array(c)[...,3]>60
    for y in range(int(Y0/f)-1,int((Y0+B.shape[0])/f)+2):
        for x in range(int(X0/f)-1,int((X0+B.shape[1])/f)+2):
            b=B[max(0,round(y*f-Y0)):max(0,round((y+1)*f-Y0)),max(0,round(x*f-X0)):max(0,round((x+1)*f-X0))]
            if not b.size: continue
            m=b[...,3]==255; r=b[...,3]==254; g=f*f; X,Y=x+dx,y+dy
            if not(0<=X<c.width and 0<=Y<c.height): continue
            if m.sum()>.58*g:
                u=B[max(0,round((y+1)*f-Y0)):max(0,round((y+2)*f-Y0)),max(0,round(x*f-X0)):max(0,round((x+1)*f-X0)),3]; yu=(u==255).sum(); P=b[m][:,:3]; dk=P.max(1)<115; hell=P[~dk] if (~dk).any() else P
                q[X,Y]=(tuple(int(z) for z in P[dk].mean(0)*1.5+14) if dk.mean()>.36 else tuple(min(252,int(hell.mean()*w*(1.17 if yu>.66*g else .86))) for w in (1,1,1.02)))+(255,)
            elif r.sum()>.4*g and ks[Y,X]: p0=q[X,Y]; q[X,Y]=tuple(int(.3*z+.7*w) for z,w in zip(p0,(34,30,36)))+(255,)
    return c
def band(c,L,n,dx,dy):
    """Rückenansicht: das Band der Maske als dunkler Streifen mit Knoten"""
    k=L/100; v=MASS[n+'f']; t,_=lage(n,'f'); a=np.array(c); y=round((t+(v['oy']+62-v['top'])/12)*k)+dy
    if not 0<=y<a.shape[0]: return c
    xs=np.where(a[y,:,3]>60)[0]
    if not len(xs): return c
    a[y,xs,:3]=(a[y,xs,:3]*.35+np.array((34,30,36))*.65).astype('uint8'); m=(xs[0]+xs[-1]+1)//2; a[y-(L>75):y+1,m-1:m+1,:3]=(26,22,28)
    for j in range(1,max(2,round(3*k))+1):
        for x in (m-1-(j>1),m+(j>1)):
            if y+j<a.shape[0] and a[y+j,x,3]>60: a[y+j,x,:3]=(34,30,36)
    return Image.fromarray(a,'RGBA')
def sheet(n,suf,cnt,frames,L,mirror=False):
    f=f'{G}spr_{n}{suf}@{L}.png'
    if not os.path.exists(f): return
    base=Image.open(f'{G}spr_{n}@{L}.png').convert('RGBA');TF=head(fr(base,25,10));TS=head(fr(base,25,8));im=Image.open(f).convert('RGBA');fw=im.width//cnt;o=im.copy();bw=base.width//25
    for i,art in frames:
        c=fr(im,cnt,i)
        if mirror:c=ImageOps.mirror(c)
        T,x0,y0=TF if art=='f' else TS;off=(fw-bw)//2
        ho=im.height-base.height
        d,dx,dy=find(T,x0+off,y0+ho,c,round((.05 if suf in('','_L') else .3)*L)+1,-2 if suf in('','_L') else -3-ho,round(.13*L)+1 if suf in('','_L') else round(.5*L))
        if d>(330 if suf in('','_L') else 230): print('kein Kopf',n,suf,i,L,round(d));continue
        c=mask(c,L,art=='s',n,dx+off,dy+ho)
        if mirror:c=ImageOps.mirror(c)
        o.paste(c,(i*fw,0))
    if suf=='':
        for i in (12,*range(19,25)): o.paste(band(fr(im,25,i),L,n,0,1 if i in(20,23) and L>60 else 0),(i*fw,0))
    o.save(f'{G}spr_{n}_maske{suf}@{L}.png')
if __name__=='__main__':
    import sys
    for n in ([a for a in sys.argv[1:] if a in M] or M):
        for L in (LV if "--nur100" not in sys.argv else [58,100]):
            sheet(n,'',25,[(i,'s') for i in range(10)]+[(10,'f'),(11,'f')]+[(i,'f') for i in range(13,19)],L)
            sheet(n,'_act',6,[(0,'s'),(1,'s'),(2,'f'),(3,'f')],L); sheet(n,'_act2',6,[(0,'s'),(1,'s'),(4,'f'),(5,'f')],L)
            if n=='albers':
                w=Image.open(f'{G}spr_albers_L@{L}.png'); b=Image.open(f'{G}spr_albers@{L}.png');cnt=round(w.width/(b.width/25))
                sheet(n,'_L',cnt,[(i,'s') for i in range(min(cnt,10))],L,True); sheet(n,'_actL',2,[(0,'s'),(1,'s')],L,True); sheet(n,'_act2L',2,[(0,'s'),(1,'s')],L,True)
