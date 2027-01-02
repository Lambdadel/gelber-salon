"""Beruhigt den seitlichen Gang (Bilder 0-7) der Figurenblätter: Kopfhöhe, Kopflage, Farbe. Die Füße und die Schrittweite bleiben unverändert.
   gang_ruhig.py <Quellordner> <Zielordner> [name,name ...]   Quelle immer das unbehandelte Blatt (git show), sonst wirkt es doppelt."""
import sys,glob,re,os,numpy as np
from PIL import Image
Q,Z=sys.argv[1:3]; NUR=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
BOB,KOPF=2.0,.135      # erlaubte Kopfbewegung in px bei 76, Kopfanteil an der Höhe
def lage(f):
    m=f[...,3]>128; ys=np.where(m.any(1))[0]; return m,ys[0],ys[-1]
def kopfx(f):
    m,t,b=lage(f); k=m[t:t+max(3,round((b-t)*KOPF))]; return np.where(k)[1].mean()
def farben(F):
    """Mittel und Streuung je Zone (Kopf, Rumpf, Beine, Schuhe) an den Mittelwert der Bilder angleichen, nur wo es sichtbar abweicht"""
    Zn=((0,.15),(.15,.5),(.5,.91),(.91,1.01)); S=np.zeros((8,4,2,3)); M=[]
    for i,f in enumerate(F):
        m,t,b=lage(f); y=(np.arange(f.shape[0])-t)/(b-t); L=[]
        for z,(u,o) in enumerate(Zn):
            k=m&((y>=u)&(y<o))[:,None]; L.append(k); p=f[k][:,:3]; S[i,z]=p.mean(0),p.std(0)
        M.append(L)
    R=np.median(S,0); mx=0
    for i,f in enumerate(F):
        for z in range(4):
            d=S[i,z,0]-R[z,0]; a=np.abs(d).max(); mx=max(mx,a)
            s=np.clip((a-3)/4,0,1)      # kleine Abweichungen stammen von der Haltung
            if s>0:
                k=M[i][z]; p=f[k][:,:3]; q=(p-S[i,z,0])*np.clip(R[z,1]/np.maximum(S[i,z,1],1),.8,1.25)+R[z,0]; f[k,:3]=np.clip(p*(1-s)+q*s,0,255)
    return mx
def luecken(f,L):
    """Waagerechte Ritzen schließen (bei Albers fehlte die dunkle Saumlinie zwischen Mantel und Rock): durchsichtig, aber dicht darüber und darunter Stoff"""
    m=f[...,3]>128; z=0; t,b=np.where(m.any(1))[0][[0,-1]]
    for h in ((1,2) if L>=70 else (1,)):
        for y in range(t+round((b-t)*.15),b-round((b-t)*.1)):
            if y+h>=f.shape[0]: break
            k=m[y-1]&m[y+h]&~m[y:y+h].any(0); r=np.where(k)[0]
            for q in np.split(r,np.where(np.diff(r)>1)[0]+1):
                if len(q)>=2:
                    for i in range(h): f[y+i,q,:3]=np.minimum(f[y-1,q,:3],f[y+h,q,:3])*.7; f[y+i,q,3]=255
                    m[y:y+h,q]=1; z+=len(q)*h
    return z
def loecher(f):
    """Einzelne durchsichtige Punkte mitten in der Figur schließen"""
    from scipy import ndimage as nd
    m=f[...,3]>128; l,n=nd.label(nd.binary_fill_holes(m)&~m)
    for i in range(1,n+1):
        k=l==i
        if k.sum()<=3: u=nd.binary_dilation(k)&m; f[k,:3]=f[u][:,:3].mean(0)*.75; f[k,3]=255
def ruhig(F,L):
    H=F[0].shape[0]; T=[lage(f)[1] for f in F]; tm=min(T); sp=max(T)-tm; a=BOB*L/76; out=[]
    for f,t in zip(F,T):
        m,_,b=lage(f); n=t if sp<=a else tm+round((t-tm)*a/sp); d=t-n
        if d>0:   # Beine strecken, Oberkörper anheben
            u,o=round(t+(b-t)*.5),round(t+(b-t)*.9); q=np.round(np.linspace(u,o,o-u+1+d)).astype(int); g=np.zeros_like(f); g[n:n+u-t]=f[t:u]; g[n+u-t:o+1]=f[q]; g[o+1:]=f[o+1:]; f=g
        out.append(f)
    X=[kopfx(f) for f in out]; zx=np.median(X); r=[]
    for f,x in zip(out,X):
        dx=zx-x; m,t,b=lage(f); g=np.zeros_like(f); w=f.shape[1]
        for y in range(H):
            s=round(dx*np.clip((b-y)/(b-t)*1.12-.1,0,1)) if t<=y<=b else 0
            if s>0: g[y,s:]=f[y,:w-s]
            elif s<0: g[y,:w+s]=f[y,-s:]
            else: g[y]=f[y]
        r.append(g)
    return r,sp,max(X)-min(X)
def mitte(f,L):
    """Zwischenbild: aus der weitesten Schrittstellung eine engere. Jeder Fuß rückt um eine Schrittphase zur Mitte, Kleidersäume werden schmaler"""
    m,t,b=lage(f); g=f.copy(); w=f.shape[1]; y0=t+(b-t)*.54; D=7*L/76; uf=m[round(t+(b-t)*.9):b+1]; xs=np.where(uf)[1]; c=(xs.min()+xs.max())/2; ho=np.where(m[round(y0)-1])[0]; h=(ho[0]+ho[-1])/2
    Wf=xs.max()-xs.min(); rock=np.mean([len(np.split(r,np.where(np.diff(r)>2)[0]+1))>1 for r in (np.where(m[round(t+(b-t)*v)])[0] for v in (.66,.7,.74,.78,.82,.86))])<.5
    for y in range(round(y0),b+1):
        e=min(1,(y-y0)/((b-t)*.38)); d=D*e; cy=h+(c-h)*e; r=np.where(m[y])[0]
        if not len(r): continue
        g[y]=0
        if rock:      # Kleid oder Mantel: ganze Zeile gleichmäßig schmaler, damit der Saum heil bleibt
            k=1-2*D*e/Wf; n=np.arange(w); q=np.round(cy+(n-cy)/k).astype(int); ok=(q>=0)&(q<w); g[y,n[ok]]=f[y,q[ok]]; continue
        z=np.split(r,np.where(np.diff(r)>1)[0]+1)
        li=[q for q in z if q.mean()<cy]; re=[q for q in z if q.mean()>=cy]
        if len(z)>1 and li and re:
            for q in li+re: n=np.clip(q+round(d if q.mean()<cy else -d),0,w-1); g[y,n]=f[y,q]
        elif r[-1]-r[0]>3*d:      # geschlossener Saum oder Schritt: schmaler ziehen
            a,o=r[0]+d,r[-1]-d; n=np.arange(round(a),round(o)+1); q=np.clip(np.round(r[0]+(n-a)/(o-a)*(r[-1]-r[0])),r[0],r[-1]).astype(int); g[y,n]=f[y,q]
        else: n=np.clip(r+round(d if r.mean()<cy else -d),0,w-1); g[y,n]=f[y,r]
    k=g[...,3]>128; return g
def ein_kopf(F):
    """Ein und derselbe Kopf in allen acht Bildern (die Köpfe waren einzeln gemalt und flackerten in Größe und Haar)"""
    def teil(f):
        m,t,b=lage(f); h=round((b-t)*KOPF_EIN); r=[np.where(m[t+i])[0] for i in range(h)]; return t,h,r
    br=[sum(len(q) for q in teil(f)[2]) for f in F]; i0=int(np.argsort(br)[len(br)//2]); Rf=F[i0].copy(); tr,h,rr=teil(Rf); xr=np.where(Rf[tr:tr+h,:,3]>128)[1].mean()
    for i,f in enumerate(F):
        if i==i0: continue
        t,_,_=teil(f); d=round(np.where(f[t:t+h,:,3]>128)[1].mean()-xr); f[t:t+h]=0
        for y in range(h): f[t+y,rr[y]+d]=Rf[tr+y,rr[y]]
    return F
KOPF_EIN=.125; EINKOPF={'hale','vautrin','oberle','ashby','marchand','morrow','riedel','seb22','diener','louis','summer','albers','helene22'}
RING={'gardien','pompier','caradec'}   # Schlüsselring und Laternen sind durchbrochen
OHNE={'orlow'}   # Stock stünde schief
FARBE={'hale','hale_maske','vautrin'}   # nur hier schwankt die Farbe wirklich; sonst ändert sich nur, wie viel Schürze oder Hemd zu sehen ist
if __name__=='__main__':
    for p in sorted(glob.glob(Q+'/spr_*@*.png')):
        n,L=re.search(r'spr_(.*)@(\d+)\.png',p).groups(); L=int(L)
        if (NUR and n not in NUR) or n.startswith(('pass_','gang_')): continue
        im=Image.open(p).convert('RGBA')
        NB=10 if n.endswith('_L') else 25      # Blatt für links hat nur Gang und Stand
        if im.width%NB or im.width<NB*L*.3: continue
        a=np.array(im).astype(float); w=im.width//NB; F=[a[:,i*w:(i+1)*w].copy() for i in range(8)]
        if any(not (f[...,3]>128).any() for f in F) or all(np.array_equal(F[0],f) for f in F): continue
        zu=[luecken(f,L) for f in F]
        doppelt=np.abs(F[0]-F[1]).mean()<3 and np.abs(F[4]-F[5]).mean()<3 and np.abs(F[2]-F[3]).mean()<3
        if doppelt and n not in OHNE: F=[F[0],mitte(F[0],L),F[2],mitte(F[4],L),F[4],mitte(F[4],L),F[6],mitte(F[0],L)]
        c=farben(F) if n in FARBE else 0; F,sp,kx=ruhig(F,L); F=ein_kopf(F) if n.split('_')[0] in EINKOPF else F
        if n not in RING: [loecher(f) for f in F]
        if n=='orlow': a[:,8*w:9*w]=a[:,9*w:10*w]=a[:,2*w:3*w]   # im Standbild fehlte ein Stück des Stocks
        for i in range(8,NB):      # Stand, vorn und hinten: nur Lücken schließen
            f=a[:,i*w:(i+1)*w]
            if (f[...,3]>128).any():
                k=luecken(f,L); q=(f[...,3]>128).sum(); n in RING or loecher(f); k+=(f[...,3]>128).sum()-q
                if k and L==76: print('  ',n,'Bild',i,'geschlossen',k)
        for i,f in enumerate(F): a[:,i*w:(i+1)*w]=f
        Image.fromarray(a.round().astype('uint8'),'RGBA').save(f'{Z}/spr_{n}@{L}.png')
        if L==76: print(n,'Kopf hoch',sp,'quer',round(kx,1),'Farbe',round(c),'Lücken',zu if any(zu) else '-','mit Zwischenbildern' if doppelt else '')
