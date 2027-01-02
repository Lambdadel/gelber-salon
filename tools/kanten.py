"""Saubere Ränder in den Laufblättern (Bilder 0-7): Zwischenbilder (1,3,5,7) werden achtfach vergrößert verschoben statt Zeile für Zeile gerundet,
danach verschwinden einzelne Zacken an allen Rändern. Gegenstände in der Hand (Schlüsselring, Laterne) bleiben unverzerrt.
   kanten.py <Zielordner> [name,name ...]      liest adventure/gfx"""
import sys,glob,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'tools'); import importlib.util as iu
sys_argv=sys.argv; sys.argv=['x','.','.']; import gang_ruhig as R; sys.argv=sys_argv
S=8; ITEM={'gardien','caradec'}
def rocktest(m,t,b): return np.mean([len(np.split(r,np.where(np.diff(r)>2)[0]+1))>1 for r in (np.where(m[round(t+(b-t)*v)])[0] for v in (.66,.7,.74,.78,.82,.86)) if len(r)])<.5
def zacken(m,oben,unten,n=3):
    """ein oder zwei Zeilen hohe Zähne abtragen, ebensolche Kerben füllen; nur am Rand, nie an dünnen Teilen"""
    g=m.copy()
    for _ in range(n):
        alt=g.copy()
        for h in (1,2):
            for y in range(max(h,oben),min(unten,g.shape[0]-h)):
                o,u=g[y-1],g[min(y+h,g.shape[0]-1)]; z=g[y:y+h]
                kerbe=(~z).any(0)&o&u; g[y:y+h]|=kerbe
                zahn=z.any(0)&~o&~u
                if zahn.any():
                    l,k=nd.label(zahn)
                    for i in range(1,k+1):
                        q=np.where(l==i)[0]
                        if len(q)<=2 and (g[y:y+h].sum(1)>len(q)+2).all(): g[y:y+h,q]=False
        if (alt==g).all(): break
    return g
def faerben(f,m):
    """Farbe für neu gefüllte Punkte vom nächsten vorhandenen Punkt, entfernte löschen"""
    a=f[...,3]>128; i=nd.distance_transform_edt(~a,return_distances=False,return_indices=True); g=f[i[0],i[1]].copy(); g[...,3]=255; g[~a&m,:3]*=.8; g[~m]=0; return g
def mitte(f,L,rock=None):
    m,t,b=R.lage(f); H,w=m.shape; y0=t+(b-t)*.54; D=7*L/76; uf=m[round(t+(b-t)*.9):b+1]; xs=np.where(uf)[1]; c=(xs.min()+xs.max())/2; ho=np.where(m[round(y0)-1])[0]; h=(ho[0]+ho[-1])/2; Wf=xs.max()-xs.min()
    rock=rocktest(m,t,b) if rock is None else rock
    # Farbe in die Umgebung fortsetzen, damit der Rand nicht ausfranst
    a=m; i=nd.distance_transform_edt(~a,return_distances=False,return_indices=True); voll=f[i[0],i[1]]
    al=nd.zoom(nd.gaussian_filter(m.astype(float),.45),S,order=1,grid_mode=True,mode='nearest'); HH,WW=al.shape
    yy=(np.arange(HH)+.5)/S-.5; xx=(np.arange(WW)+.5)/S-.5; e=np.clip((yy-y0)/((b-t)*.38),0,1)[:,None]; d=D*e; cy=h+(c-h)*e
    qy=np.broadcast_to(yy[:,None],al.shape)
    if rock: qx=cy+(xx[None]-cy)/(1-2*D*e/Wf); A=nd.map_coordinates(al,[(qy+.5)*S-.5,(qx+.5)*S-.5],order=1); Q=qx
    else:
        ql,qr=xx[None]-d,xx[None]+d; G=lambda q:nd.map_coordinates(al,[(qy+.5)*S-.5,(q+.5)*S-.5],order=1)
        cq=np.broadcast_to(cy,al.shape); l=G(ql)*(ql<cq); r=G(qr)*(qr>=cq)
        # in der Mitte überlagern sich die Hälften: das vordere Bein (rechts) liegt oben
        A=np.maximum(l,r); Q=np.where(r>.5,qr,ql)
    A=A.reshape(H,S,w,S).mean((1,3)); qk=Q[S//2::S,S//2::S]; X=np.clip(np.round(qk),0,w-1).astype(int); Y=np.arange(H)[:,None]
    g=voll[Y,X].copy(); M=A>.5; y1=int(np.floor(y0)); M[:y1]=m[:y1]; g[:y1]=f[:y1]; g[...,3]=255; g[~M]=0
    return g
def item(f,n):
    """Gegenstand in der vorderen Hand: Maske unterhalb der Hand, nach Farbe vom Bein getrennt"""
    m,t,b=R.lage(f); H,w=m.shape; y=np.arange(H)[:,None]; x=np.arange(w)[None]; ho=np.where(m[round(t+(b-t)*.47)])[0]; z=(y>t+(b-t)*.49)&(y<t+(b-t)*.78)&m
    q=f[...,:3]; s=z&(x>ho[-1]-round((b-t)*.16)); hell=s&(q.max(2)>(62 if n=='gardien' else 0))
    if n=='caradec': z=s&(y<t+(b-t)*.72)&(x>ho[-1]-round((b-t)*.085)); hell=z&~((q[...,0]>70)&(q[...,1]<q[...,0]*.3))&~(q[...,1]>q[...,0]*1.08)      # roter Streifen und grüner Stoff gehören zum Bein
    l,k=nd.label(nd.binary_dilation(hell,np.ones((3,3)))&(hell if n=='caradec' else s),np.ones((3,3)))
    if not k: return None
    gr=1+np.argmax(nd.sum(l>0,l,range(1,k+1))); return l==gr
if __name__=='__main__':
    Z=sys.argv[1]; NUR=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None; bericht={}
    for p in sorted(glob.glob('adventure/gfx/spr_*@*.png')):
        n,L=re.search(r'spr_(.*)@(\d+)\.png',p).groups(); L=int(L)
        if (NUR and n not in NUR) or n.startswith(('pass_','gang_')): continue
        im=Image.open(p).convert('RGBA'); NB=10 if n.endswith('_L') else 25
        if im.width%NB or im.width<NB*L*.3: continue
        a=np.array(im).astype(float); w=im.width//NB; F=[a[:,i*w:(i+1)*w].copy() for i in range(8)]
        if any(not (f[...,3]>128).any() for f in F) or all(np.array_equal(F[0],f) for f in F): continue
        alt=a.copy(); neu=[]
        for i,j in ((1,0),(3,4),(5,4),(7,0)):
            M=R.mitte(F[j],L); d=np.abs(M[round(w*0):,:,3]-F[i][...,3]).mean()/255; tot=(F[i][...,3]>128).mean()
            if d<tot*.16:      # dieses Bild ist ein gerechnetes Zwischenbild
                q=F[j]
                it=item(q,n) if n in ITEM and j==4 else None
                if it is not None:
                    o=q.copy(); o[it]=0; r=round((6 if n=='gardien' else 1)*L/76) or 1; sch=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r+.3; o=faerben(o,(o[...,3]>128)|(nd.binary_closing(o[...,3]>128,sch)&nd.binary_dilation(it,iterations=1))); g=mitte(o,L,rocktest(*R.lage(q))); g[it]=q[it]
                else: g=mitte(q,L)
                F[i]=g; neu.append(i)
        for i,f in enumerate(F):
            m,t,b=R.lage(f); u=round(t+(b-t)*.2); q=zacken(m,u,b-round((b-t)*.07))
            if n in ITEM: k=f[...,:3].max(2)>0; z=slice(round(t+(b-t)*.48),round(t+(b-t)*.84)); q[z]=m[z]
            F[i]=faerben(f,q)
            a[:,i*w:(i+1)*w]=F[i]
        for i in range(10,NB):      # vorn und hinten: Zacken, lose Punkte, Löcher zwischen Arm und Rumpf
            f=a[:,i*w:(i+1)*w].copy(); m=f[...,3]>128
            if not m.any() or n.split('_')[0] in ITEM|{'pompier'}: continue
            _,t,b=R.lage(f); q=zacken(m,round(t+(b-t)*.2),b-round((b-t)*.07)); l,k=nd.label(q,np.ones((3,3)))
            if k>1: g=nd.sum(q,l,range(1,k+1)); q&=np.isin(l,[j+1 for j in range(k) if g[j]>6])
            l,k=nd.label(nd.binary_fill_holes(q)&~q)
            for j in range(1,k+1):
                if (l==j).sum()<=10*(L/76)**2 and np.where(l==j)[0].mean()<t+(b-t)*.56: q|=l==j
            a[:,i*w:(i+1)*w]=faerben(f,q)
        Image.fromarray(a.round().astype('uint8'),'RGBA').save(f'{Z}/spr_{n}@{L}.png')
        if L==76: print(n,'neu',neu,'Punkte',int((a[...,3]!=alt[...,3]).sum()))
