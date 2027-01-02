"""Seitengang mit richtig schwingendem Arm: nur der vordere Arm ist sichtbar (wie bei Hale). Ashby und Louis bekommen alle acht Bilder aus einem Canva-Blatt,
Souffleur, Ellery und Adler nur den zweiten Schritt (Bilder 3-5). Kopf, Farbe und Größe kommen aus dem vorhandenen Blatt.
gang_arme.py <Bilder aus Canva groß+klein: ordner> <zielordner>"""
import sys,glob,re,numpy as np
D,Z=sys.argv[1:3]; G='adventure/gfx/'
from PIL import Image
from scipy import ndimage as nd
import gang_ruhig as R
BL={'ashby':('ashby8.jpg','a8.png'),'louis':('louis8.jpg','l8.png'),'pompier':('pompier8.jpg','p8.png'),'drei':('drei.jpg','d3.png')}
GR={'drei':['souffleur','ellery','adler'],'v1':['castel','chauffeur','fevrier','hobbs','fremder'],'v2':['portier','price','riviere','lavergne'],'v3':['amory','pruett','quill','lebihan'],'v4':['caradec','gardien','quere']}
for k in GR: BL.setdefault(k,(f'g{k}.jpg',f'{k}.png'))
DREI=sum(GR.values(),[]); WO={n:(k,i) for k,N in GR.items() for i,n in enumerate(N)}
WIE={'caradec':(2,6)}      # Bild 2 zeigte zwei Laternen
def blatt(k):
    g,v=BL[k]; v=Image.open(f'{D}/{v}').convert('RGBA'); S=8; W,H=v.width*S,v.height*S; n=len(GR[k]) if k in GR else 8
    im=np.array(Image.open(f'{D}/{g}').convert('RGB').resize((W,H),Image.LANCZOS)).astype(float); al=np.array(v.split()[3].resize((W,H),Image.BICUBIC)).astype(float)/255
    if al.min()>.5:      # weißer Grund statt Durchsicht: alles Weiße, das mit dem Rand verbunden ist
        h=im.min(2)>222; l,_=nd.label(h); r=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); r.discard(0)
        if k=='v4': h=im.min(2)>236; l,c=nd.label(h); r=set(i+1 for i in np.where(nd.sum(h,l,range(1,c+1))>40)[0])      # Zwischenräume an Laterne und Schlüsselring
        al=nd.gaussian_filter((~np.isin(l,list(r))).astype(float),.6)
    L,_=nd.label(al>.5,np.ones((3,3))); o=nd.find_objects(L); ids=sorted(range(len(o)),key=lambda i:-(L[o[i]]==i+1).sum())[:n]
    ids.sort(key=lambda i:((o[i][0].start+o[i][0].stop)/2>H/2 if n==8 else 0,o[i][1].start)); return [(im[o[i]],(al*(L==i+1))[o[i]]) for i in ids]
def klein(f,a,hh):
    k=hh/a.shape[0]; nw=max(1,round(a.shape[1]*k)); Q=lambda z:np.array(Image.fromarray(z.astype('float32')).resize((nw,hh),Image.BOX)); A=Q(a)
    q=np.dstack([Q(f[...,c]*a)/np.maximum(A,.02) for c in range(3)]); u=np.dstack([nd.gaussian_filter(q[...,c],.7) for c in range(3)])
    return np.dstack([np.clip(q+.35*(q-u),0,255),(A>.5)*255.])
def setz(q,h,w,fuss,cx):      # Füße auf fuss, Hüftmitte auf cx
    o=np.zeros((h,w,4)); n=q.shape[0]; m=q[...,3]>128; c=np.where(m[round(n*.15):round(n*.3)])[1].mean(); x0=round(cx-c); y0=fuss+1-n; y,x=np.where(m); ok=(x+x0>=0)&(x+x0<w)&(y+y0>=0)
    if (~ok).any(): print('abgeschnitten',(~ok).sum())
    o[y[ok]+y0,x[ok]+x0]=q[y[ok],x[ok]]; return o
ZN=((.13,.5),(.58,.9),(.91,1.01))      # Rumpf, Beine, Schuhe
def zone(f):
    m,t,b=R.lage(f); y=(np.arange(f.shape[0])-t)/(b-t); return [m&((y>=u)&(y<o))[:,None] for u,o in ZN]
def farbe(neu,alt):
    """Helligkeit und Sättigung je Zone an das alte Blatt angleichen"""
    for z in range(3):
        a=np.concatenate([f[zone(f)[z]][:,:3] for f in alt]); n=np.concatenate([f[zone(f)[z]][:,:3] for f in neu]); k=np.clip(np.median(a,0)/np.maximum(np.median(n,0),1),.6,1.5)
        for f in neu:
            m,t,b=R.lage(f); y=(np.arange(f.shape[0])-t)/(b-t); u=(0,.545,.91)[z]; o=(.545,.91,1.01)[z]; q=m&((y>=u)&(y<o))[:,None]; p=f[q][:,:3]; haut=((p[:,0]>150)&(p[:,0]>p[:,2]*1.25)&(p[:,1]>95)&(p[:,2]>70))|(p.min(1)>105)
            f[q,:3]=np.where(haut[:,None],p,np.clip(p*k,0,255))
def ganz(q,alt):
    """Ein Faktor für die ganze Figur, damit keine Naht entsteht"""
    g=lambda f:f[R.lage(f)[0]][:,:3]; k=np.clip(g(alt).mean(0)/g(q).mean(0),.75,1.3); q[...,:3]=np.clip(q[...,:3]*k,0,255)
def stoff(f,hk=1.12):
    """Jacke, Schal, Haut, Hose, Schuhe nach Farbe (Ashby)"""
    m,t,b=R.lage(f); y=((np.arange(f.shape[0])-t)/(b-t))[:,None]; r,g,c=f[...,0],f[...,1],f[...,2]; m=m&(y>.14); un=y>.53
    ja=m&(y<.62)&(c>g*1.35)&(r>g*1.35)&(r<150); sch=m&(y<.62)&(r>90)&(g>r*.5)&(c<r*.5); ha=m&(y<.66)&(r>130)&~sch&(r>c*hk)&(c>r*.4); schuh=m&(y>.88)&(r>c*1.6); ho=m&un&~ja&~sch&~ha&~schuh
    return ja,sch,ha,ho,schuh
def farbe_stoff(neu,alt):
    M=[stoff(f) for f in neu]
    for z in range(5):
        a=np.concatenate([f[stoff(f,1.5)[z]][:,:3] for f in alt]); n=np.concatenate([f[q[z]][:,:3] for f,q in zip(neu,M)]); k=np.clip(a.std(0)/np.maximum(n.std(0),1),.7,1.4)
        for f,q in zip(neu,M): f[q[z],:3]=np.clip((f[q[z]][:,:3]-n.mean(0))*k+a.mean(0),0,255)
def kopf(f,Rf,hk,nur=None):
    """Kopf des vorhandenen Blatts aufsetzen"""
    m,t,b=R.lage(f); tr=R.lage(Rf)[1]; d=round(np.where(m[t:t+hk])[1].mean()-np.where(Rf[tr:tr+hk,:,3]>128)[1].mean()); f[t:t+hk]=0
    for y in range(hk): x=np.where(Rf[tr+y,:,3]>128)[0]; f[t+y,x+d]=Rf[tr+y,x]
if __name__=='__main__':
    WAS=sys.argv[3].split(',') if len(sys.argv)>3 else None; B={k:blatt(k) for k in BL if not WAS or any(n.split('_')[0]==k or WO.get(n,('',))[0]==k for n in WAS)}
    for n in sys.argv[3].split(',') if len(sys.argv)>3 else ('ashby','ashby_maske','louis','pompier')+tuple(DREI):
        for p in sorted(glob.glob(f'{G}spr_{n}@*.png')):
            L=int(re.search(r'@(\d+)',p)[1]); a=np.array(Image.open(p).convert('RGBA')).astype(float); w,h=a.shape[1]//25,a.shape[0]; F=[a[:,i*w:(i+1)*w].copy() for i in range(8)]
            l=[R.lage(f) for f in F]; fuss=max(q[2] for q in l); cx=np.median([np.where(f[t+round((b-t)*.15):t+round((b-t)*.3),:,3]>128)[1].mean() for f,(m,t,b) in zip(F,l)])
            s=n.split('_')[0]
            if s in DREI:
                hh=l[4][2]-l[4][1]+1; q=setz(klein(*B[WO[s][0]][WO[s][1]],hh),h,w,l[4][2],cx); ganz(q,F[0]); E=[R.mitte(q,L),q,R.mitte(q,L)]
                for f in E: kopf(f,F[0],max(3,round(hh*.125)))
                for i,f in zip((3,4,5),E): s in R.RING or R.loecher(f); F[i]=f
                if s in WIE: F[WIE[s][0]]=F[WIE[s][1]].copy()
            else:
                hm=max(q[2]-q[1]+1 for q in l); X=B[s]; mx=max(x[1].shape[0] for x in X); N=[setz(klein(*x,round(hm*x[1].shape[0]/mx)),h,w,fuss,cx) for x in X]
                farbe_stoff(N,F) if s=='ashby' else farbe(N,[a[:,8*w:9*w].copy()]); N,sp,kx=R.ruhig(N,L); Rf=F[0]
                for f in N: kopf(f,Rf,max(3,round(hm*.125))); s=='pompier' or R.loecher(f)
                F=N
            for i,f in enumerate(F): a[:,i*w:(i+1)*w]=f
            Image.fromarray(a.round().astype('uint8'),'RGBA').save(f'{Z}/spr_{n}@{L}.png')
    for p in [] if len(sys.argv)>3 else sorted(glob.glob(f'{G}spr_diener@*.png')):      # Bild 0: das hintere Bein hing nicht an der Hüfte; Beine aus Bild 4
        a=np.array(Image.open(p).convert('RGBA')).astype(float); w=a.shape[1]//25; f=a[:,:w].copy(); g=a[:,4*w:5*w]; (_,t,b),(_,t4,b4)=R.lage(f),R.lage(g); u=round(t+(b-t)*.60); dy=b4-b
        hx=lambda q,y:np.where(q[y,:,3]>128)[0]; o=round(t+(b-t)*.68); dx=round(hx(f,o)[-1]-hx(g,o+dy)[-1]); alt=f.copy()
        hand=f[...,:3].min(2)>120; leg=np.zeros_like(f); y=np.arange(round(t+(b-t)*.565),b+1); leg[y]=np.roll(g[y+dy],dx,1); m=(f[...,3]>128); m[u:]&=hand[u:]; f[u:][~m[u:]]=0
        k=~(f[...,3]>128)&(leg[...,3]>128); f[k]=leg[k]; R.loecher(f); a[:,:w]=f; Image.fromarray(a.round().astype('uint8'),'RGBA').save(f'{Z}/{p.split("/")[-1]}')
