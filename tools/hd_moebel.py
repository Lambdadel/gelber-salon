from PIL import Image
import numpy as np
from scipy import ndimage as nd
R='/home/user/gelber-salon/adventure/gfx/'
im=Image.open('/tmp/w/lauf/hdmoebel.jpg').convert('RGB'); im.thumbnail((2400,1200)); a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
k=g-np.maximum(r,b); al=np.clip(1-(k-20)/80,0,1); fg=al>0.5
# Loecher (gruenes Leder) schliessen: nur Hintergrund, der mit dem Rand verbunden ist
bgL,_=nd.label(~fg); edge=set(np.unique(np.concatenate([bgL[0],bgL[-1],bgL[:,0],bgL[:,-1]]))); bgm=np.isin(bgL,list(edge))&~fg
al=np.where(bgm,al,1.0); al=np.where(nd.binary_dilation(bgm,iterations=2),al,1.0)
a[...,1]=np.where(al<1,np.minimum(g,np.maximum(r,b)+8),g)
L,n=nd.label(nd.binary_dilation(~bgm,iterations=3)); ob=nd.find_objects(L); sz=[(L[s]==i+1).sum() for i,s in enumerate(ob)]; idx=sorted([i for i in range(n) if sz[i]>20000],key=lambda i:ob[i][1].start); print(len(idx))
for i,nm in zip(idx,['pl_club_sessel','pl_club_tisch','pl_club_lampe']):
    px=Image.open(R+nm+'.png').convert('RGBA'); pa=np.asarray(px)[...,3]>128; ys,xs=np.where(pa); bx=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    sl=ob[i]; m=(L[sl]==i+1); A=al[sl]*m; ys,xs=np.where(A>0.5); c=np.dstack([a[sl],A*255])[ys.min():ys.max()+1,xs.min():xs.max()+1]
    W,H=(bx[2]-bx[0])*8,(bx[3]-bx[1])*8; c[...,:3]*=c[...,3:]/255
    q=np.asarray(Image.fromarray(c.astype('uint8'),'RGBA').resize((W,H),Image.LANCZOS)).astype(float); A2=q[...,3:]/255; rgb=np.where(A2>0,q[...,:3]/np.maximum(A2,1e-3),0).clip(0,255)
    o=Image.new('RGBA',(px.width*8,px.height*8),(0,0,0,0)); o.paste(Image.fromarray(np.dstack([rgb,q[...,3]]).astype('uint8'),'RGBA'),(bx[0]*8,bx[1]*8)); o=o.resize((px.width*4,px.height*4),Image.LANCZOS); o.save(R+'hd_'+nm+'.png'); print(nm,o.size)
    if nm=='pl_club_sessel':
        p2=np.asarray(Image.open(R+'pl_club_sessel2.png').convert('RGBA')); print('sessel2 gespiegelt gleich:',np.abs(p2[:,::-1].astype(int)-np.asarray(px).astype(int)).mean()); o.transpose(Image.FLIP_LEFT_RIGHT).save(R+'hd_pl_club_sessel2.png')
S=Image.new('RGBA',(900,340),(90,40,30,255)); x=10
for nm in ['pl_club_sessel','pl_club_sessel2','pl_club_tisch','pl_club_lampe']:
    o=Image.open(R+'hd_'+nm+'.png'); S.alpha_composite(o,(x,10)); x+=o.width+10
S.paste(Image.new('RGBA',(300,340),(230,230,210,255)),(600,0)); S.alpha_composite(Image.open(R+'hd_pl_club_sessel.png'),(640,40)); S.save('/tmp/w/tr2/hdm.png')
