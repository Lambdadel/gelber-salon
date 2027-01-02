"""Hochgreifen von vorn (act2, Bild 4) bei Marchand und Morrow, von hinten (Bild 2) bei Morrow: Figur war kleiner als im Stand.
   Aus dem 100er-Blatt auf die Standhöhe gebracht, Maske vom Nachbarbild (Bild 5) auf den Kopf gesetzt.  haltung_gross.py"""
import glob,re,numpy as np
from PIL import Image
G='adventure/gfx/'
def rgba(p): return np.array(Image.open(p).convert('RGBA'))
def kopf(f):      # Zeile, ab der der Kopf beginnt (Arm allein ist schmaler), und Mitte
    m=f[...,3]>128; y=np.where(m.any(1))[0]; h=y[-1]-y[0]+1; g=max(3,round(h*.085)); t=next(i for i in y if m[i].sum()>=g); z=np.where(m[t+1:t+1+max(3,h//14)].any(0))[0]; return t,y[-1]
def fr(a,i): w=a.shape[1]//6; return a[:,i*w:(i+1)*w].copy()
def skal(f,k):      # flächengemittelt mit vormultiplizierter Deckung, harte Kante
    p=f.astype(float); p[...,:3]*=p[...,3:]/255; s=(max(1,round(f.shape[1]*k)),max(1,round(f.shape[0]*k))); q=np.dstack([np.array(Image.fromarray(p[...,c].astype('float32')).resize(s,Image.LANCZOS if k>1 else Image.BOX)) for c in range(4)])
    al=q[...,3]; q[...,:3]=q[...,:3]/np.maximum(al,1)[...,None]*255; q[...,3]=np.where(al>118,255,0); q=np.clip(q,0,255); q[al<=118]=0; return q.round().astype('uint8')
NEU={}
for n,B in (('marchand',[4]),('marchand_livree',[4]),('morrow',[4,2])):
    O={i:fr(rgba(f'{G}spr_{n}_act2@100.png'),i) for i in B}
    for p in glob.glob(f'{G}spr_{n}_act2@*.png'):
        L=int(re.search(r'@(\d+)',p)[1]); a=rgba(p); w=a.shape[1]//6; st=rgba(f'{G}spr_{n}@{L}.png'); sw=st.shape[1]//25; hs=np.where((st[:,10*sw:11*sw,3]>128).any(1))[0]; ziel=hs[-1]-hs[0]+1
        for i in B:
            o=O[i]; t,b=kopf(o); q=skal(o,ziel/(b-t+1)); tt,bb=kopf(q); fuss=kopf(fr(a,i))[1]; z=np.zeros_like(a[:,:w]); alt=fr(a,i)[...,3]>128; cx=lambda m:np.mean(np.where(m[-max(4,m.shape[0]//8):].any(0))[0])
            m=q[...,3]>128; al=np.where(alt[:fuss+1][-max(4,L//6):].any(0))[0].mean(); ne=np.where(m[:bb+1][-max(4,L//6):].any(0))[0].mean(); y,x=np.where(m); Y=y+fuss-bb; X=x+round(al-ne)
            ok=(Y>=0)&(X>=0)&(X<w)
            if (~ok).any(): print('abgeschnitten',p,i,(~ok).sum(), Y.min(),X.min(),X.max(),w)
            z[Y[ok],X[ok]]=q[y[ok],x[ok]]; a[:,i*w:(i+1)*w]=z
        Image.fromarray(a,'RGBA').save(p); NEU[n,L]=a
for n in ('marchand','morrow'):
    ANK=None
    for p in sorted(glob.glob(f'{G}spr_{n}_maske_act2@*.png'),key=lambda p:abs(82-int(re.search(r'@(\d+)',p)[1]))):
        L=int(re.search(r'@(\d+)',p)[1]); a=NEU[n,L]; M=rgba(p); w=M.shape[1]//6; f5,m5=fr(a,5),fr(M,5); d=(f5!=m5).any(2)
        def mitte(f): t,_=kopf(f); z=np.where((f[t:t+max(3,L//9),:,3]>128).any(0))[0]; return t,z
        t5,_=kopf(f5); t4,_=kopf(fr(a,4)); best=None      # Versatz des Kopfes über die Farben suchen
        ys,xs=np.where(d); yy=np.arange(max(0,t5),t5+round(L*.15)); x0,x1=xs.min()-2,xs.max()+3; K=f5[yy][:,x0:x1].astype(int); f4=fr(a,4).astype(int)
        for dy in (range(t4-t5-2,t4-t5+3) if ANK is None else range(-20,21)):
            for dx in range(-w//3,w//3+1):
                if ANK is not None and (abs(dx-ANK[1]*L/82)>.9 or abs(dy-ANK[0]*L/82)>.9): continue
                if x0+dx<0 or x1+dx>w or yy[0]+dy<0: continue
                e=np.abs(f4[yy+dy][:,x0+dx:x1+dx]-K).mean()
                if best is None or e<best[0]: best=(e,dy,dx)
        _,dy,dx=best; ANK=(dy,dx) if ANK is None else ANK; z=fr(a,4); z[ys+dy,xs+dx]=m5[ys,xs]; M[:,4*w:5*w]=z
        if n=='morrow': M[:,2*w:3*w]=fr(a,2)
        M=M.copy(); Image.fromarray(M,'RGBA').save(p)
