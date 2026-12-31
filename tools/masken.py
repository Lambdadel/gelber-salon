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
def mask(c,L,side,m,dx,dy):
    k=L/100;x0=round(m[0]*k)+dx;x1=max(x0+(3 if not side else 2),round(m[1]*k)+dx);e=round(m[2]*k)+dy;p=c.load();w=x1-x0
    up=2 if L>=58 else 1; dn=1
    def s(x,y,v):
        if 0<=x<c.width and 0<=y<c.height and (p[x,y][3]>60): p[x,y]=v
    for y in range(e-up,e+dn+1):
        for x in range(x0,x1):
            ecke=(y==e+dn or y==e-up) and (x==x0 or x==x1-1) and w>5
            if not ecke: s(x,y,WS if y==e+dn or (side and x==x0) else W)
    if not side:
        mid=(x0+x1-1)/2;q=max(1,round(w*.24))
        if w>=8:
            for x in (int(mid-q-.5),int(mid-q+.5),int(mid+q+.5),int(mid+q+1)): s(x,e,D)
        else: s(int(np.floor(mid-q)),e,D);s(int(np.ceil(mid+q)),e,D)
        if up==2: s(int(mid),e-2,Y);s(int(mid+.5),e-1,Y)
        if up==2 and L>=82: s(x0+w//2,e+1,WS)
    else:
        s(x1-2 if w>2 else x1-1,e,(74,60,62,255))
        if up==2: s(x1-1,e-up,Y)
    return c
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
        c=mask(c,L,art=='s',M[n][0 if art=='f' else 1],dx+off,dy+ho)
        if mirror:c=ImageOps.mirror(c)
        o.paste(c,(i*fw,0))
    o.save(f'{G}spr_{n}_maske{suf}@{L}.png')
if __name__=='__main__':
    import sys
    for n in (sys.argv[1:] or M):
        for L in LV:
            sheet(n,'',25,[(i,'s') for i in range(10)]+[(10,'f'),(11,'f')]+[(i,'f') for i in range(13,19)],L)
            sheet(n,'_act',6,[(0,'s'),(1,'s'),(2,'f'),(3,'f')],L); sheet(n,'_act2',6,[(0,'s'),(1,'s'),(4,'f'),(5,'f')],L)
            if n=='albers':
                w=Image.open(f'{G}spr_albers_L@{L}.png'); b=Image.open(f'{G}spr_albers@{L}.png');cnt=round(w.width/(b.width/25))
                sheet(n,'_L',cnt,[(i,'s') for i in range(min(cnt,10))],L,True); sheet(n,'_actL',2,[(0,'s'),(1,'s')],L,True); sheet(n,'_act2L',2,[(0,'s'),(1,'s')],L,True)
