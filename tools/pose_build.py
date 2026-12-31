import sys, glob, numpy as np
from PIL import Image
G='/home/claude/gelber-salon/adventure/gfx/'
name,pose,src=sys.argv[1],sys.argv[2],sys.argv[3]; FAC=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
a=Image.open(src).convert('RGBA'); al=np.asarray(a)[...,3]>0; ys=np.where(al.any(1))[0]; xs=np.where(al.any(0))[0]; a=a.crop((xs[0],ys[0],xs[-1]+1,ys[-1]+1))
for p in glob.glob(G+f'spr_{name}@*.png'):
    L=p.split('@')[1][:-4]; sp=Image.open(p).convert('RGBA'); FW=round(sp.width/25); FH=sp.height
    st=np.asarray(sp.crop((10*FW,0,11*FW,FH)))[...,3]>0; y=np.where(st.any(1))[0]; S=round((y[-1]-y[0]+1)*FAC); bot=y[-1]+1
    k=S/a.height; s=a.resize((max(1,round(a.width*k)),S),Image.LANCZOS); ar=np.asarray(s).copy(); ar[...,3]=np.where(ar[...,3]>110,255,0); s=Image.fromarray(ar)
    W=max(FW,s.width+2); HH=max(FH,S+(FH-bot)); out=Image.new('RGBA',(W,HH),(0,0,0,0)); out.alpha_composite(s,((W-s.width)//2,HH-(FH-bot)-S)); out.save(G+f'spr_{name}_{pose}@{L}.png')
print('ok',name,pose)
