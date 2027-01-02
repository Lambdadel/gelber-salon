"""Seitenansicht (Bilder 0-9) von 16 Nebenfiguren aus glatt gemalten Canva-Blättern mit je vier Haltungen:
   weiter Schritt Arm hinten, Durchgang, weiter Schritt Arm vorn, stehend.
   seite_neu.py <Ordner mit n*.jpg> <Zielordner mit Figurenblättern, wird geändert> [namen]"""
import sys,glob,re,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
D,Z=sys.argv[1:3]; NUR=sys.argv[3].split(',') if len(sys.argv)>3 else None
argv=sys.argv; sys.argv=['x','.','.']; sys.path.insert(0,'tools'); import gang_ruhig as R, gang_arme as A, kanten as K; sys.argv=argv
BL=dict(fevrier='nfev',pruett='npru',caradec='ncar',gardien='ngar',quere='nque',lebihan='nleb',amory='namo',quill='nqui',hobbs='nhob',fremder='nfre',castel='ncas',chauffeur='ncha',portier='npor',price='npri',riviere='nriv',lavergne='nlav')
def blatt(d,dick=0,zahl=4):
    im=np.array(Image.open(f'{D}/{d}.jpg').convert('RGB').resize((2240,1260),Image.LANCZOS)).astype(float)
    g=np.median(np.concatenate([im[0],im[-1]]),0); weiss=g.min()>248; dist=np.abs(im-g).max(2); h=dist<(16 if weiss else 26)
    l,c=nd.label(h); r=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); r.discard(0); n=nd.sum(h,l,range(1,c+1)); ob=nd.find_objects(l)
    for i in range(c):      # eingeschlossene Lücken zwischen Arm, Beinen, Schlüsseln; auf weißem Grund nie am Kopf
        if i+1 in r or n[i]<25: continue
        z=l[ob[i]]==i+1; rein=dist[ob[i]][z].mean()<(12 if weiss else 16)
        if rein and ((ob[i][0].start+ob[i][0].stop)/2>1260*.3): r.add(i+1)
    m=~np.isin(l,list(r)); m=nd.binary_opening(m,np.ones((2,2))); L,c=nd.label(m,np.ones((3,3))); o=nd.find_objects(L)
    ids=sorted(range(c),key=lambda i:-(L[o[i]]==i+1).sum())[:zahl]; ids.sort(key=lambda i:o[i][1].start); aus=[]
    for i in ids:
        q=L[o[i]]==i+1; f=im[o[i]]; q=np.pad(q,3); f=np.pad(f,((3,3),(3,3),(0,0)),'edge')
        kern=nd.binary_erosion(q,iterations=3); k2=nd.binary_erosion(q,iterations=1); nah=nd.binary_dilation(kern,iterations=5); gut=kern|(k2&~nah)      # Randpunkte tragen Hintergrund: Farbe von innen holen
        j=nd.distance_transform_edt(~gut,return_distances=False,return_indices=True); f=np.where(q[...,None],f[j[0],j[1]],f[j[0],j[1]])
        ys,xs=np.where(q); s=slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1); q=nd.binary_dilation(q,iterations=dick) if dick else q; aus.append((f[s],nd.gaussian_filter(q.astype(float),.6)[s]))
    return aus
def rumpf(m):
    n=m.shape[0]; return np.mean([(r[0]+r[-1])/2 for r in (np.where(m[y])[0] for y in range(round(n*.16),round(n*.26))) if len(r)])
def saub(f):      # lose Punkte weg
    m=f[...,3]>128; l,c=nd.label(m,np.ones((3,3)))
    if c>1: s=nd.sum(m,l,range(1,c+1)); f[m&np.isin(l,[i+1 for i,x in enumerate(s) if x<max(3,s.max()*.008)])]=0
    return f
def hell(f,ab):
    """Blätter auf weißem Grund: einzelne helle Punkte an Sohlen und Säumen bekommen die Farbe ihrer Nachbarn"""
    m=f[...,3]>128; ys=np.where(m.any(1))[0]; g=f.copy(); q=f[...,:3]
    for y,x in zip(*np.where(m&(q.min(2)>85)&(q.max(2)-q.min(2)<28))):
        if (y-ys[0])/(ys[-1]-ys[0])<ab: continue
        N=[q[a,b] for a in range(max(0,y-2),min(y+3,f.shape[0])) for b in range(max(0,x-2),min(x+3,f.shape[1])) if m[a,b] and (a,b)!=(y,x)]; d=np.median(N,0)
        if q[y,x].mean()>d.mean()+32: g[y,x,:3]=d
    return g
WEISS=dict(fevrier=.58,pruett=.5,caradec=.72,gardien=.72,quere=.5,lebihan=.5)
def buegel(f):
    """Caradecs Laternenbügel ist so dünn, dass heller Hintergrund durchscheint: Messington statt Weiß"""
    m=f[...,3]>128; y=np.where(m.any(1))[0]; H=(np.arange(f.shape[0])-y[0])[:,None]/(y[-1]-y[0]); q=f[...,:3]; d=q.max(2)-q.min(2)
    x=m&(H>.36)&(H<.95)&(((q.min(2)>95)&(d<38))|(q[...,2]>q[...,0]+12)&(q[...,2]>95)); f[x,:3]=q[x].mean(1)[:,None]*np.array([.62,.46,.26]); return f
def einzeln(p,wohin):
    """Einzelne Haltungen (vorn, hinten, stehend) einsetzen; wohin = [(Haltung, [Bildnummern])], Größe nach Bild 10"""
    L=int(re.search(r'@(\d+)',p)[1]); a=np.array(Image.open(p).convert('RGBA')).astype(float); w=a.shape[1]//25; h=a.shape[0]; F=[a[:,i*w:(i+1)*w].copy() for i in range(25)]
    _,t,b=R.lage(F[10]); hh=b-t+1; ref=max(x[1].shape[0] for x,_ in wohin); Q=[(A.klein(*x,round(hh*x[1].shape[0]/ref)),N) for x,N in wohin]; pad=0
    for q,_ in Q: m=q[...,3]>128; c=rumpf(m); pad=max(pad,int(np.ceil(c-w/2))+2,int(np.ceil(m.shape[1]-c-w/2))+2)
    W=w+2*pad; F=[np.pad(f,((0,0),(pad,pad),(0,0))) for f in F]; k=np.clip((F[10][F[10][...,3]>128][:,:3].mean(0)/Q[0][0][Q[0][0][...,3]>128][:,:3].mean(0))**.5,.8,1.05)
    for q,N in Q:
        q[...,:3]=np.clip(q[...,:3]*k,0,255); m=q[...,3]>128; o=np.zeros((h,W,4)); y,x=np.where(m); o[y+b+1-q.shape[0],x+round(W/2-.5-rumpf(m))]=q[y,x]
        
        if 'caradec' in p: o=buegel(o)
        for i in N: F[i]=saub(o.copy()); F[i]=np.roll(F[i],-max(1,round(L/76)),0) if i in(14,17,20,23) else F[i]      # in der Mitte des Schritts hebt sich der Körper
    Image.fromarray(np.concatenate(F,1).round().astype('uint8'),'RGBA').save(p)
if __name__=='__main__':
    if (not NUR or 'caradec' in NUR) and os.path.exists(f'{D}/ncvh.jpg'):
        V=blatt('ncvh',2); V[2:]=[(f[:,::-1],m[:,::-1]) for f,m in V[2:]]      # von hinten: Laterne bleibt in der rechten Hand
        for p in sorted(glob.glob(f'{Z}/spr_caradec@*.png')): einzeln(p,[(V[0],[13,14,15]),(V[1],[16,17,18]),(V[2],[19,20,21]),(V[3],[22,23,24])])
    if (not NUR or 'leib' in NUR) and os.path.exists(f'{D}/nlei.jpg'):
        V=blatt('nlei',0,2)
        for p in sorted(glob.glob(f'{Z}/spr_leib@*.png')): einzeln(p,[(V[0],[8,9]),(V[1],[12])])
    for n,d in BL.items():
        if (NUR and n not in NUR) or not os.path.exists(f'{D}/{d}.jpg'): continue
        B=blatt(d,3 if n in K.ITEM else 0); mm=[b[1].shape for b in B]; print(n,mm,flush=True); ref=B[3][1].shape[0]
        for p in sorted(glob.glob(f'{Z}/spr_{n}@*.png')):
            L=int(re.search(r'@(\d+)',p)[1]); a=np.array(Image.open(p).convert('RGBA')).astype(float); w=a.shape[1]//25; h=a.shape[0]; F=[a[:,i*w:(i+1)*w].copy() for i in range(25)]
            _,t,b=R.lage(F[10]); hh=b-t+1; cx=w/2-.5; Q=[A.klein(*x,round(hh*x[1].shape[0]/ref)) for x in B]
            pad=0
            for q in Q: m=q[...,3]>128; c=rumpf(m); pad=max(pad,int(np.ceil(c-cx))+1,int(np.ceil(m.shape[1]-c-(w-cx)))+2)
            pad=max(0,pad+round(3*L/76)); W=w+2*pad
            F=[np.pad(f,((0,0),(pad,pad),(0,0))) for f in F]; k=np.clip((F[10][F[10][...,3]>128][:,:3].mean(0)/Q[3][Q[3][...,3]>128][:,:3].mean(0))**.5,.8,1.05); N=[]
            for q in Q:
                q[...,:3]=np.clip(q[...,:3]*k,0,255); m=q[...,3]>128; o=np.zeros((h,W,4)); x0=round(W/2-.5-rumpf(m)); y0=b+1-q.shape[0]; y,x=np.where(m); o[y+y0,x+x0]=q[y,x]; o=buegel(o) if n=='caradec' else o; N.append(saub(hell(o,WEISS[n]) if n in WEISS else o))
            def zw(q):
                it=K.item(q,n) if n in K.ITEM else None
                if it is None: return K.mitte(q,L)
                o=q.copy(); o[it]=0; g=K.mitte(o,L,K.rocktest(*R.lage(q))); g[it]=q[it]; return g
            E={0:N[0],1:zw(N[0]),7:zw(N[0]),2:N[1],6:N[1],3:zw(N[2]),4:N[2],5:zw(N[2]),8:N[3],9:N[3]}
            for i,f in E.items():
                _,t2,b2=R.lage(f); g=K.zacken(f[...,3]>128,t2,b2-round(hh*.05)) if i in(1,3,5,7) else f[...,3]>128; F[i]=saub(K.faerben(f.copy(),g))
            Image.fromarray(np.concatenate(F,1).round().astype('uint8'),'RGBA').save(p)
