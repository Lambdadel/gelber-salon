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
ALT='/tmp/w/vau_alt/'
ref=np.asarray(Image.open(ALT+'spr_vautrin@100.png').convert('RGBA')); fw=ref.shape[1]//25
R=np.concatenate([ref[:,i*fw:(i+1)*fw][suitmask(ref[:,i*fw:(i+1)*fw])[0]] for i in range(8)])
rh,rs,rv=[x[0] for x in hsv(R[None,...])]; pur=rs>0.3; H0=np.median(rh[pur]); Vs=np.sort(rv[pur]); Ss=np.sort(rs[pur]); S0=np.median(Ss)
FRONT=[10,11,13,14,15,16,17,18]; BACK=[12,19,20,21,22,23,24]
for f0 in sorted(glob.glob(ALT+'spr_vautrin*.png')):
    f='gfx/'+os.path.basename(f0); im=np.asarray(Image.open(f0).convert('RGBA')).copy(); sheet=im.shape[1]/im.shape[0]>10
    fw=im.shape[1]//25 if sheet else im.shape[1]
    for i in (range(25) if sheet else [0]):
        fr=im[:,i*fw:(i+1)*fw]; m,top,H=suitmask(fr)
        if m.sum()<20: continue
        h,s,v=hsv(fr)
        if sheet and i in BACK:
            rows=np.arange(fr.shape[0])[:,None]; band=m&((v<0.24)|(s<0.3))&(rows<top+H*0.42)
            if band.sum()==0: continue
            vv=v[band]; nv=np.clip(0.36+ (vv-vv.mean())*1.2,0.22,0.55)
            fr[band,0:3]=rgb(np.full(len(vv),H0),np.full(len(vv),S0),nv)[0]
        elif (sheet and i in FRONT) or not sheet:
            vv=v[m]
            if np.median(vv)>np.median(Vs)*0.88 and (s[m]<0.25).mean()<0.08: continue
            rank=vv.argsort().argsort()/(len(vv)-1)
            nv=0.8*np.interp(rank,np.linspace(0,1,len(Vs)),Vs)+0.2*np.clip(vv*1.6,0,1); ns=np.interp(rank,np.linspace(0,1,len(Ss)),Ss[::-1])
            fr[m,0:3]=rgb(np.full(len(vv),H0),np.clip(ns,0,1),np.clip(nv,0,1))[0]
    Image.fromarray(im,'RGBA').save(f)
def view(n,out,nf=25):
    im=Image.open('gfx/'+n).convert('RGBA'); bg=Image.new('RGBA',im.size,(90,90,90,255)); bg.alpha_composite(im); bg=bg.convert('RGB'); fw=im.width//25
    o=Image.new('RGB',(13*fw*2,im.height*4+4)); o.paste(bg.crop((0,0,13*fw,im.height)).resize((13*fw*2,im.height*2),Image.NEAREST),(0,0)); o.paste(bg.crop((12*fw,0,25*fw,im.height)).resize((13*fw*2,im.height*2),Image.NEAREST),(0,im.height*2+4)); o.save(out)
view('spr_vautrin@100.png','/tmp/w/tr2/vau.png')
a=Image.open(ALT+'spr_vautrin_ring@100.png').convert('RGBA'); b=Image.open('gfx/spr_vautrin_ring@100.png').convert('RGBA'); c=Image.open(ALT+'spr_vautrin_loge@40.png').convert('RGBA'); d=Image.open('gfx/spr_vautrin_loge@40.png').convert('RGBA')
o=Image.new('RGBA',(a.width*2+c.width*4+30,max(a.height,c.height*2)),(90,90,90,255)); o.alpha_composite(a,(0,0)); o.alpha_composite(b,(a.width+5,0)); o.alpha_composite(c.resize((c.width*2,c.height*2),Image.NEAREST),(a.width*2+10,0)); o.alpha_composite(d.resize((d.width*2,d.height*2),Image.NEAREST),(a.width*2+15+c.width*2,0)); o.convert('RGB').resize((o.width*3,o.height*3),Image.NEAREST).save('/tmp/w/tr2/vau2.png')
