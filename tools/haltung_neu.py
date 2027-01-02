"""Einzelne Sonderhaltungen neu aus Canva: castel_uhr (ncuh.jpg), ellery_zig (nezi.jpg).  haltung_neu.py <Ordner>"""
import sys,glob,re,numpy as np
from PIL import Image
D=sys.argv[1]; sys.argv=['x',D,'.']; sys.path.insert(0,'tools'); import seite_neu as S
from scipy import ndimage as nd
def holen(d,breit,stab):
    im=Image.open(f'{D}/{d}.jpg').convert('RGB'); h=1800; im=np.array(im.resize((round(im.width*h/im.height),h),Image.LANCZOS)).astype(float); g=np.median(np.concatenate([im[0],im[-1]]),0); dist=np.abs(im-g).max(2); hh=dist<26
    l,c=nd.label(hh); r=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); r.discard(0); n=nd.sum(hh,l,range(1,c+1)); mi=nd.mean(dist,l,range(1,c+1)); r|={i+1 for i in range(c) if n[i]>40 and mi[i]<14}
    roh=~np.isin(l,list(r))
    if stab:      # Zigarettenspitze: im kleinen Bild sonst verschwunden, deshalb kräftiger
        y,x=[round(h*(.05+.37*stab[0]/1000)),round(h*(.05+.37*stab[1]/1000))],[round(im.shape[1]*(.15+.5*stab[2]/900)),round(im.shape[1]*(.15+.5*stab[3]/900))]; T=np.zeros_like(roh); T[y[0]:y[1],x[0]:x[1]]=roh[y[0]:y[1],x[0]:x[1]]
        K=T&(dist>90); j=nd.distance_transform_edt(~K,return_distances=False,return_indices=True); V=nd.binary_dilation(K,iterations=8); im=np.where((V&~nd.binary_erosion(roh,iterations=4))[...,None],im[j[0],j[1]],im); roh=roh|V
    q=nd.binary_opening(roh,np.ones((2,2))); L,c=nd.label(q,np.ones((3,3))); q=L==1+np.argmax(nd.sum(q,L,range(1,c+1)))
    kern=nd.binary_erosion(q,iterations=3); k2=nd.binary_erosion(q); gut=kern|(k2&~nd.binary_dilation(kern,iterations=5)); j=nd.distance_transform_edt(~gut,return_distances=False,return_indices=True); im=im[j[0],j[1]]
    ys,xs=np.where(q); s=slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1); im,q=im[s],q.astype(float)[s]; b=round(q.shape[1]*breit); return np.dstack([np.array(Image.fromarray(im[...,c].astype('float32')).resize((b,q.shape[0]),Image.LANCZOS)) for c in range(3)]),np.array(Image.fromarray(q.astype('float32')).resize((b,q.shape[0]),Image.BILINEAR)).astype(float)
for n,pose,d,breit,stab in (('castel','uhr','ncuh',1.26,None),('ellery','zig','nezi',1.2,(295,385,140,300))):
    Q=holen(d,breit,stab)
    for p in glob.glob(f'adventure/gfx/spr_{n}_{pose}@*.png'):
        L=int(re.search(r'@(\d+)',p)[1]); b=np.array(Image.open(f'adventure/gfx/spr_{n}@{L}.png').convert('RGBA')).astype(float); w=b.shape[1]//25; f=b[:,10*w:11*w]; ys=np.where((f[...,3]>128).any(1))[0]; hh=ys[-1]-ys[0]+1
        q=S.A.klein(*Q,hh); m=q[...,3]>128; k=np.clip((f[f[...,3]>128][:,:3].mean(0)/q[m][:,:3].mean(0))**.5,.8,1.05); q[...,:3]=np.clip(q[...,:3]*k,0,255)
        if n=='castel':      # Gesicht wie in der Grundfigur: weniger rosa
            K=m&(np.arange(len(m))[:,None]<len(m)*.13); l=q[...,:3]@np.array([.3,.59,.11]); q[K,:3]=q[K,:3]*.45+.55*l[K][:,None]*np.array([1.17,.96,.8])
        c=S.rumpf(m); W=2*int(np.ceil(max(c,m.shape[1]-c)))+4; o=np.zeros((f.shape[0],W,4)); y,x=np.where(m); o[y+ys[-1]+1-q.shape[0],x+round(W/2-.5-c)]=q[y,x]; Image.fromarray(S.saub(o).round().astype('uint8'),'RGBA').save(p)
