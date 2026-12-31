from PIL import Image
import numpy as np, glob, shutil, os
def hsv(a):
    a=a.astype(float)/255; r,g,b=a[...,0],a[...,1],a[...,2]; mx=a[...,:3].max(-1); mn=a[...,:3].min(-1); d=mx-mn
    h=np.zeros_like(mx); m=d>1e-6
    idx=(mx==r)&m; h[idx]=((g-b)[idx]/d[idx])%6
    idx=(mx==g)&m; h[idx]=(b-r)[idx]/d[idx]+2
    idx=(mx==b)&m; h[idx]=(r-g)[idx]/d[idx]+4
    return h/6, np.where(mx>0,d/np.maximum(mx,1e-6),0), mx
def rgb(h,s,v):
    i=np.floor(h*6).astype(int)%6; f=h*6-np.floor(h*6); p=v*(1-s); q=v*(1-f*s); t=v*(1-(1-f)*s)
    r=np.choose(i,[v,q,p,p,t,v]); g=np.choose(i,[t,v,v,q,p,p]); b=np.choose(i,[p,p,t,v,v,q])
    return (np.dstack([r,g,b])*255).round().astype('uint8')
def suitmask(fr):
    A=fr[...,3]>0; h,s,v=hsv(fr); r,g,b=[fr[...,k].astype(int) for k in range(3)]
    skin=(r>130)&(r>g+15)&(g>b)&(h<0.12); hell=(s<0.22)&(v>0.42)
    ys=np.where(A)[0]
    if len(ys)==0: return A&False,0,0
    top,bot=ys.min(),ys.max(); H=bot-top; rows=np.arange(fr.shape[0])[:,None]
    return A&~skin&~hell&~(rows>bot-H*0.075)&~(rows<top+H*0.13),top,H

import sys
ref=np.asarray(Image.open('gfx/spr_vautrin@100.png').convert('RGBA')); fw=ref.shape[1]//25
R=np.concatenate([ref[:,i*fw:(i+1)*fw][suitmask(ref[:,i*fw:(i+1)*fw])[0]] for i in range(8)])
rh,rs,rv=[x[0] for x in hsv(R[None,...])]; pur=rs>0.3; H0=np.median(rh[pur]); S0=np.median(rs[pur])
for f in sorted(glob.glob('gfx/spr_vautrin@*.png')):
    im=np.asarray(Image.open(f).convert('RGBA')).copy()
    if im.shape[1]/im.shape[0]<10: continue
    fw=im.shape[1]//25; n=0
    for i in (8,9):
        fr=im[:,i*fw:(i+1)*fw]; m,top,H=suitmask(fr)
        if m.sum()<5: continue
        h,s,v=hsv(fr); rows=np.arange(fr.shape[0])[:,None]
        band=m&(s<0.3)&(rows<top+H*0.40)
        if band.sum()==0: continue
        vv=v[band]; nv=np.clip(0.34+(vv-vv.mean())*1.2,0.2,0.5)
        fr[band,0:3]=rgb(np.full(len(vv),H0),np.full(len(vv),S0),nv)[0]; n+=band.sum()
    Image.fromarray(im,'RGBA').save(f)
print('ok')
