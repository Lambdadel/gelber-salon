"""Zwei Ruhehaltungen für Hélène im weißen Kleid aus einem Canva-Blatt auf grünem Grund. helene_haltung.py <jpg> <ordner mit fertigem spr_helene@> <zielordner>"""
import sys,glob,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
im=np.array(Image.open(sys.argv[1]).convert('RGB').resize((1600,1600),Image.LANCZOS)).astype(float); bg=np.median(im[:30].reshape(-1,3),0)
g=im[...,1]-np.maximum(im[...,0],im[...,2]); d=np.sqrt(((im-bg)**2).sum(2)); m=(g<22)&(d>50); m=nd.binary_opening(m,iterations=1); L,n=nd.label(m); s=nd.sum(m,L,range(1,n+1)); ids=sorted([i+1 for i in np.argsort(s)[-2:]],key=lambda i:nd.center_of_mass(L==i)[1])
inn=nd.binary_erosion(m,iterations=3); ix=nd.distance_transform_edt(~inn,return_indices=True)[1]; im=im[ix[0],ix[1]]
for p in sorted(glob.glob(sys.argv[2]+'/spr_helene@*.png')):
    hh=int(re.search('@(\\d+)',p)[1]); A0=Image.open(p); w=A0.width//25; h=A0.height
    st=np.array(A0)[:,10*w:11*w].astype(float); sm=st[...,3]>128; ziel=sm.any(1).sum(); zf=st[sm][:,:3].mean(0)
    for name,i in zip(('hand','gefaltet'),ids):
        b=nd.find_objects((L==i).astype(int))[0]; a=(L==i)[b].astype(float); f=im[b]; k=ziel/a.shape[0]; nh,nw=ziel,round(a.shape[1]*k); R=lambda z:np.array(Image.fromarray(z.astype('float32')).resize((nw,nh),Image.BOX))
        A=R(a); q=np.dstack([R(f[...,c]*a)/np.maximum(A,.02) for c in range(3)]); u=np.dstack([nd.gaussian_filter(q[...,c],.7) for c in range(3)]); q=q+.4*(q-u); k0=A>.5; q=q*(zf/q[k0].mean(0)); q=np.clip(q,0,255)
        o=np.zeros((h,w,4)); x0=round(w/2-nw/2); y0=np.where(sm.any(1))[0][0]; o[y0:y0+nh,x0:x0+nw][k0]=np.dstack([q,np.full((nh,nw),255.)])[k0]; Image.fromarray(o.round().astype('uint8'),'RGBA').save(f'{sys.argv[3]}/spr_helene_{name}@{hh}.png')
