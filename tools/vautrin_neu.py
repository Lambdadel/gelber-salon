"""Vautrin von vorn und hinten aus zwei Canva-Blättern (je vier Haltungen), dazu Amorys Schritt mit nur einem sichtbaren Arm.
   vautrin_neu.py <Ordner mit vrg.jpg vvg.jpg amg.jpg am.png> <Ordner mit Figurenblättern, wird geändert>"""
import sys,glob,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
D,Z=sys.argv[1:3]; argv=sys.argv; sys.argv=['x','.','.']; sys.path.insert(0,'tools'); import gang_ruhig as R, gang_arme as A, kanten as K; sys.argv=argv
def blatt(d,n,maske=None):
    im=np.array(Image.open(f'{D}/{d}').convert('RGB').resize((1680*(1 if n>1 else 1),944 if n>1 else 1680),Image.LANCZOS)).astype(float)
    if maske: al=np.array(Image.open(f'{D}/{maske}').convert('RGBA').split()[3].resize(im.shape[1::-1],Image.BICUBIC)).astype(float)/255
    else:
        h=im.min(2)>226; l,c=nd.label(h); r=set(l[0])|set(l[-1]); r.discard(0); g=nd.sum(h,l,range(1,c+1))
        hell=[i+1 for i in range(c) if g[i]>60 and i+1 not in r and im[l==i+1].min(1).mean()>(238 if np.where(l==i+1)[0].mean()>im.shape[0]*.3 else 300)]      # Lücke zwischen Arm und Rumpf
        al=nd.gaussian_filter((~np.isin(l,list(r)+hell)).astype(float),.6)
    L,_=nd.label(al>.5); o=nd.find_objects(L); ids=sorted(range(len(o)),key=lambda i:-(L[o[i]]==i+1).sum())[:n]; ids.sort(key=lambda i:o[i][1].start)
    return [(im[o[i]],(al*(L==i+1))[o[i]]) for i in ids]
lila=lambda p:(p[...,0]>p[...,1]*1.6)&(p[...,2]>p[...,1]*1.6)
def setze(q,h,w,fuss,cx):
    """wie gang_arme.setz, aber auf die Mitte des Rumpfs"""
    m=q[...,3]>128; n=q.shape[0]; c=np.mean([(r[0]+r[-1])/2 for r in (np.where(m[y])[0] for y in range(round(n*.17),round(n*.26)))]); o=np.zeros((h,w,4)); x0=round(cx-c); y0=fuss+1-n
    y,x=np.where(m); ok=(x+x0>=0)&(x+x0<w)&(y+y0>=0); 
    if (~ok).any(): print('abgeschnitten',h,(~ok).sum())
    o[y[ok]+y0,x[ok]+x0]=q[y[ok],x[ok]]; return o
H=blatt('vrg.jpg',4); V=blatt('vvg.jpg',4); AM=blatt('amg.jpg',1,'am.png'); sp=lambda t:(t[0][:,::-1],t[1][:,::-1])
for p in sorted(glob.glob(f'{Z}/spr_vautrin@*.png')):
    L=int(re.search(r'@(\d+)',p)[1]); a=np.array(Image.open(p).convert('RGBA')).astype(float); w=a.shape[1]//25; h=a.shape[0]; f=lambda i:a[:,i*w:(i+1)*w]
    m,t,b=R.lage(f(10)); hh=b-t+1; ziel=f(8); z=ziel[(ziel[...,3]>128)&lila(ziel)][:,:3].mean(0); cx=w/2-.5
    def mach(T,ref,hinten):
        q=A.klein(*T,round(hh*T[1].shape[0]/ref)); k=(q[...,3]>128)&lila(q); k[:round(hh*.14)]=False; q[k,:3]=np.clip(q[k][:,:3]*np.clip(z/q[k][:,:3].mean(0),.6,1.5),0,255)
        if hinten: u=np.zeros(q.shape[:2],bool); u[:round(hh*.115)]=True; p_=q[...,:3]; haar=u&(p_.max(2)-p_.min(2)<60)&~((p_[...,0]>p_[...,1]*1.35)); q[haar,:3]=p_[haar].mean(1)[:,None]*np.array([1.01,1,.95])
        else: u=np.zeros(q.shape[:2],bool); u[:round(hh*.05)]=True; q[u,:3]=q[u][:,:3].mean(1)[:,None]*np.array([1.02,1.01,.98])
        return setze(q,h,w,b,cx)
    hr,vr=H[0][1].shape[0],V[0][1].shape[0]; S=mach(H[0],hr,1); X=mach(H[2],hr,1); Y=mach(sp(H[2]),hr,1); s=mach(V[0],vr,0); x=mach(V[1],vr,0); y=mach(V[2],vr,0)
    for i,g in {12:S,19:X,20:S,21:Y,22:S,23:X,24:S,10:s,11:s,13:x,14:s,15:y,16:s,17:x,18:s}.items():
        g=g.copy(); mm=g[...,3]>128; _,t2,b2=R.lage(g); g=K.faerben(g,K.zacken(mm,t2+round(hh*.15),b2-round(hh*.07))); a[:,i*w:(i+1)*w]=g
    Image.fromarray(a.round().astype('uint8'),'RGBA').save(p)
for p in sorted(glob.glob(f'{Z}/spr_amory@*.png')):
    L=int(re.search(r'@(\d+)',p)[1]); a=np.array(Image.open(p).convert('RGBA')).astype(float); w=a.shape[1]//25; h=a.shape[0]; f0=a[:,:w].copy(); m,t,b=R.lage(f0)
    cx=np.where(m[t+round((b-t)*.15):t+round((b-t)*.3)])[1].mean(); q=A.setz(A.klein(*AM[0],b-t+1),h,w,b,cx); A.ganz(q,f0); A.kopf(q,f0,max(3,round((b-t+1)*.125))); R.loecher(q)
    q=K.faerben(q,K.zacken(q[...,3]>128,t+round((b-t)*.2),b-round((b-t)*.07))); g=K.mitte(q,L); g=K.faerben(g,K.zacken(g[...,3]>128,t+round((b-t)*.2),b-round((b-t)*.07)))
    for i,x in ((0,q),(1,g),(7,g)): a[:,i*w:(i+1)*w]=x
    Image.fromarray(a.round().astype('uint8'),'RGBA').save(p)
