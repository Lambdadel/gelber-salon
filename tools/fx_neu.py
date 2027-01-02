"""Effektbilder aus Canva: Schatten, Abdunklung, Lichtkegel, Linsenglas, Spiegelglas, Kahn, Porträts, Wandlampe"""
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
P=sys.argv[1]+'/'; G='adventure/gfx/'; o=lambda n,s:np.array(Image.open(P+n+'.jpg').convert('RGB').resize(s,Image.LANCZOS)).astype(float)
def sp(n,rgb,a): Image.fromarray(np.dstack([np.clip(rgb,0,255),np.clip(a,0,1)*255]).round().astype('uint8'),'RGBA').save(G+n+'.png')
# Schatten: dunkel = deckend, auf den Inhalt beschnitten
a=1-o('schatten',(720,360)).mean(2)/255; a=np.clip((a-.03)/.82,0,1); y,x=np.where(a>.02); a=a[y.min():y.max()+1,x.min():x.max()+1]; a=np.array(Image.fromarray((a*255).astype('uint8')).resize((64,20),Image.LANCZOS))/255.; sp('fx_schatten',np.zeros(a.shape+(3,)),a)
# Abdunklung: gespiegelt gemittelt, damit sie nach allen Seiten gleich stark ist
v=o('vign',(320,160)).mean(2)/255; cy,cx=[int(round(c)) for c in nd.center_of_mass(v**3)]; v=nd.shift(v,(80-cy,160-cx),mode='nearest',order=1); v=(v+v[::-1]+v[:,::-1]+v[::-1,::-1])/4; a=np.clip((.97-v)/.9,0,1); sp('fx_rand',np.zeros(a.shape+(3,)),a)
# Lichtkegel, weiß, Spitze rechts
b=o('strahl',(480,240)).max(2)/255; b=np.clip((b-.07)/.6,0,1); y,x=np.where(b>.06); b=b[y.min():y.max()+1,x.min():x.max()+1]; b=np.array(Image.fromarray((b*255).astype('uint8')).resize((220,76),Image.LANCZOS))/255.; sp('fx_kegel',np.full(b.shape+(3,),255.),b)
Image.fromarray(o('linse',(90,180)).astype('uint8')).crop((4,10,86,170)).save(G+'fx_linse.png')
g=Image.open(P+'glas.jpg').convert('RGB'); w=g.width; g.crop((int(w*.2),int(w*.2),int(w*.84),int(w*.8))).resize((96,96),Image.LANCZOS).save(G+'fx_glas.png')
def frei(n,gr,box=None,tol=70):
    im=Image.open(P+n+'.jpg').convert('RGB'); im=im.crop(box) if box else im; im=im.resize((im.width//4,im.height//4),Image.BOX); q=np.array(im).astype(float); bg=np.median(q[:30].reshape(-1,3),0); d=np.sqrt(((q-bg)**2).sum(2)); m=d>tol; L,k=nd.label(m,np.ones((3,3))); z=nd.sum(m,L,range(1,k+1)); m=L==np.argmax(z)+1; m=m|(nd.binary_fill_holes(m)&(d>30)); m=nd.binary_erosion(m,iterations=1); ix=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=3),return_indices=True)[1]; q=np.where(nd.binary_erosion(m,iterations=3)[...,None],q,q[ix[0],ix[1]]); y,x=np.where(m); return q[y.min():y.max()+1,x.min():x.max()+1],m[y.min():y.max()+1,x.min():x.max()+1].astype(float)
def klein(q,m,w,h,s=.3):
    c=np.dstack([q*m[...,None],m]); r=np.dstack([np.array(Image.fromarray(c[...,i].astype('float32')).resize((w,h),Image.BOX)) for i in range(4)]); A=r[...,3]; R=r[...,:3]/np.maximum(A,.05)[...,None]; B=np.dstack([nd.gaussian_filter(R[...,i],.8) for i in range(3)]); R=np.clip(R+s*(R-B),0,255); A=(A>.5)*1.; return Image.fromarray(np.dstack([R*A[...,None],A*255]).astype('uint8'),'RGBA')
q,m=frei('kahn',None); R=q.shape[0]/q.shape[1]
for w in range(8,76,4): klein(q,m,w,max(3,round(w*R))).save(f'{G}tier_kahnq_{(w-8)//4}.png')
print('Kahn',R)
q,m=frei('lampe',None); print('Lampe',q.shape[0]/q.shape[1]); klein(q,m,11,26,.35).save(G+'pr_wandlampe.png')
# Porträts: Spalten 0-3, Zeilen links/vorn/rechts; Farbton der Wahnfassung
im=Image.open(P+'portraits.jpg').convert('RGB'); W=im.width/4; H=im.height/3
def bild(c,r,w,h,ton,zoom,name):
    cx=(c+.5)*W+(0,0,0)[r]; bw=W*zoom; bh=bw*h/w
    if bh>H*.97: bh=H*.97; bw=bh*w/h
    b=im.crop((int(cx-bw/2),int(r*H+H*.012),int(cx+bw/2),int(r*H+H*.012+bh))).resize((w,h),Image.LANCZOS); p=np.array(b).astype(float); l=p.mean(2,keepdims=True); p=np.clip((p*.45+l*.55)*1.35,0,255)*np.array(ton); p=p+.4*(p-np.dstack([nd.gaussian_filter(p[...,i],.8) for i in range(3)])); Image.fromarray(np.clip(p,0,255).astype('uint8')).save(f'{G}{name}_{r}.png')
for r in range(3):
    for i,(c,w) in enumerate(((0,14),(1,15),(2,14),(3,14))): bild(c,r,w,24,(1.06,.95,.62),.78,f'pr_kopf{i}')
    bild(3,r,34,44,(1.0,.9,.42),.94,'pr_kopfs')
