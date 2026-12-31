# Neues NPC-Sheet aus drei Canva-Bildern: python3 npc_build.py name front side back [fac]
import sys, glob, subprocess, numpy as np
sys.path.insert(0,'/home/claude/stil')
from PIL import Image
from sidec import side_cycle
from fbc import fb_cycle
G='/home/claude/gelber-salon/adventure/gfx/'
name,fr,sd,bk=sys.argv[1:5]; fac=float(sys.argv[5]) if len(sys.argv)>5 else 1.0; stp=sys.argv[6] if len(sys.argv)>6 else None
def load(p):
    im=Image.open(p).convert('RGBA'); a=np.asarray(im)
    if a[...,3].min()==255: subprocess.run(['python3','/home/claude/stil/keyflood.py',p,'/tmp/_k.png'],check=True); im=Image.open('/tmp/_k.png').convert('RGBA')
    A=np.asarray(im).copy(); A[...,3]=np.where(A[...,3]>140,255,0); im=Image.fromarray(A); return im.crop(im.getbbox())
F,S,B=load(fr),load(sd),load(bk); W_=load(stp) if stp else None
def cell(im,H,FW,FH,bot):
    k=H/im.height; s=im.resize((max(1,round(im.width*k)),H),Image.LANCZOS); a=np.asarray(s).copy(); a[...,3]=np.where(a[...,3]>110,255,0); s=Image.fromarray(a)
    c=Image.new('RGBA',(FW,FH),(0,0,0,0)); c.alpha_composite(s,((FW-s.width)//2,bot-H)); return c
for p in glob.glob(G+f'spr_{name}@*.png'):
    sp=Image.open(p).convert('RGBA'); FW=sp.width//25; FH=sp.height
    st=np.asarray(sp.crop((10*FW,0,11*FW,FH)))[...,3]>0; ys=np.where(st.any(1))[0]; Hs=round((ys[-1]-ys[0]+1)*fac); bot=ys[-1]+1
    need=max(F.width*Hs/F.height,S.width*Hs/S.height,B.width*Hs/B.height,(W_.width*Hs/W_.height if W_ is not None else 0))+4
    if need>FW: FW=int(need)+1
    o=Image.new('RGBA',(FW*25,FH),(0,0,0,0))
    cf,cs,cb=cell(F,Hs,FW,FH,bot),cell(S,Hs,FW,FH,bot),cell(B,Hs,FW,FH,bot)
    r=side_cycle(cell(W_,Hs,FW,FH,bot) if W_ is not None else cs)
    if r:
        cyc,stand=r
        for k,c in enumerate(cyc): o.alpha_composite(c,(k*FW,0))
    else:
        for k in range(8): o.alpha_composite(cs,(k*FW,0))
    for k in (8,9): o.alpha_composite(cs,(k*FW,0))
    for k in (10,11): o.alpha_composite(cf,(k*FW,0))
    o.alpha_composite(cb,(12*FW,0))
    for st_,start in ((cf,13),(cb,19)):
        for k,c in enumerate(fb_cycle(st_)[:6]): o.alpha_composite(c,((start+k)*FW,0))
    o.save(p)
print('ok',name)
