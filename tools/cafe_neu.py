"""Café La Rotonde neu (Max 2.1.2027): Raum und Tische aus Canva im Figurenmaßstab. 360 breit: Erwachsener hinten 65, vorn 76 Bildpunkte"""
import numpy as np,sys,os
from PIL import Image
from scipy import ndimage as nd
P=sys.argv[1]+'/'; G='adventure/gfx/'
def raum(n,z):
    im=Image.open(P+n+'.jpg').convert('RGB'); h=round(360*im.height/im.width); im=im.resize((360,h),Image.LANCZOS); a=np.array(im).astype(float); b=np.dstack([nd.gaussian_filter(a[...,i],.8) for i in range(3)]); a=np.clip((a+.35*(a-b))*1.06+3,0,255); Image.fromarray(a.astype('uint8')).crop((0,10,360,154)).save(G+z)
raum('cafe','rotonde4.png')
if os.path.exists(P+'cafe_w.jpg'): raum('cafe_w','rotonde4_w.png')
# Tische und Gäste: gemeinsamer Maßstab, Stuhllehne (0,9 m) = 34 Bildpunkte
def blatt(n):
    im=Image.open(P+n+'.jpg').convert('RGB').resize((2400,1600),Image.LANCZOS); q=np.array(im).astype(float); bg=np.median(q[:20].reshape(-1,3),0); d=np.sqrt(((q-bg)**2).sum(2)); m=d>60; L,k=nd.label(m,np.ones((3,3))); z=nd.sum(m,L,range(1,k+1)); m=np.isin(L,np.where(z>40)[0]+1); gn=(q[...,1]-np.maximum(q[...,0],q[...,2]))>18; kern=nd.binary_erosion(m,iterations=3)|(m&~gn); ix=nd.distance_transform_edt(~kern,return_indices=True)[1]; f=np.where((m&gn&(np.abs(q-bg).sum(2)<150))[...,None],q[ix[0],ix[1]],q); return f,m.astype(float)
S1=blatt('tische'); S2=blatt('tische2'); KX=34/(128*2400/700)
def teil(S,c,r,name,rauch=True):
    f,m=S; x0,x1=c*800+(0,20,40)[c]-(0 if c else 0),min(2400,c*800+(780,790,800)[c]); y0,y1=(40,760) if r==0 else (780,1560); f=f[y0:y1,x0:x1]; m=m[y0:y1,x0:x1]; w,h=round((x1-x0)*KX),round((y1-y0)*KX); cc=np.dstack([f*m[...,None],m]); R=np.dstack([np.array(Image.fromarray(cc[...,i].astype('float32')).resize((w,h),Image.BOX)) for i in range(4)]); A=R[...,3]; C=R[...,:3]/np.maximum(A,.05)[...,None]; B=np.dstack([nd.gaussian_filter(C[...,i],.8) for i in range(3)]); C=np.clip((C+.35*(C-B))*np.array((.86,.72,.62)),0,255); A=(A>.42)*1.; return np.dstack([C*A[...,None],A*255]).astype('uint8')
def raus(L,namen):
    u=np.maximum.reduce([a[...,3] for a in L]); y,x=np.where(u>0); b=(y.min(),y.max()+1,x.min(),x.max()+1)
    for a,n in zip(L,namen): Image.fromarray(a[b[0]:b[1],b[2]:b[3]],'RGBA').save(G+n+'.png')
    print(namen,b[3]-b[2],b[1]-b[0])
for c,n in enumerate(('pl_cafe_abs','pl_cafe_serv','pl_cafe_wein')): raus([teil(S1,c,0,n)],[n])
for c,n in enumerate(('pl_cafe_schach','pl_cafe_paar','pl_cafe_maler')): raus([teil(S1,c,1,n),teil(S2,c,1,n)],[n+'0',n+'1'])
