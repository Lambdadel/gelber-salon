import numpy as np, random
from PIL import Image
G='adventure/gfx/'; random.seed(3)
a=np.array(Image.open(G+'pl_cafe_serv.png').convert('RGBA')); gut=[a[y,x].copy() for y in(7,8,9) for x in list(range(13,18))+list(range(34,40)) if 165<a[y,x,0]<195 and a[y,x,3]>200]
a[4:6,18:38]=0
for y in range(6,11):
    for x in range(12,42):
        innen={6:(17,37),7:(13,40),8:(12,40),9:(14,39),10:(17,37)}[y]
        if innen[0]<=x<innen[1] and not 160<a[y,x,0]<193: a[y,x]=random.choice(gut); 
        if y==10 and innen[0]<=x<innen[1]: a[y,x,:3]=(a[y,x,:3]*.82).astype('uint8')
Image.fromarray(a).save(G+'pl_cafe_leer.png')
import cv2
L=Image.open(G+'pr_wandlampe.png').convert('RGBA')
for n in('club3','club3_w'):
    i=np.array(Image.open(G+n+'.png').convert('RGB')); m=np.zeros(i.shape[:2],'uint8')
    for x0,y0,x1,y1 in((78,33,92,50),(158,25,174,43)): m[y0:y1,x0:x1]=255
    i=cv2.inpaint(i,m,5,cv2.INPAINT_TELEA); p=Image.fromarray(i).convert('RGBA')
    for x,y in((79,27),(161,19)): p.alpha_composite(L,(x,y))
    p.convert('RGB').save(G+n+'.png')
o=Image.new('RGB',(1040,840)); o.paste(Image.open(G+'club3.png').crop((60,0,190,80)).resize((1040,640),0)); t=Image.new('RGB',(52,34),(90,60,60)); q=Image.open(G+'pl_cafe_leer.png'); t.paste(q,(0,0),q); o.paste(t.resize((300,200),0),(0,640)); o.save('/tmp/w/a.png')
# 2.1.2027: übrige Lampen im Club, Lampen der Galerie, Fenster im Hinterzimmer
def lampen(n,P,s=1):
    i=np.array(Image.open(G+n+'.png').convert('RGB')); m=np.zeros(i.shape[:2],'uint8'); H,W=m.shape
    for cx,cy,rx,ry in P: m[max(0,cy-ry):cy+ry,max(0,cx-rx):min(W,cx+rx)]=255
    i=cv2.inpaint(i,m,5,cv2.INPAINT_TELEA); p=Image.fromarray(i).convert('RGBA')
    for cx,cy,rx,ry in P: p.paste(L,(cx-5,cy-13),L)
    p.convert('RGB').save(G+n+'.png')
for n in('club3','club3_w'): lampen(n,[(266,32,8,10),(354,40,8,10),(427,40,8,10)])
for n in('galerie3','galerie3_w'): lampen(n,[(62,31,9,14),(374,33,9,14),(6,62,7,17),(427,61,6,15)])
i=np.array(Image.open(G+'hinterzimmer3.png').convert('RGB')).astype(float); w=i[20:66,200:258]; m=(w[...,0]-w[...,2]>38)&(w.sum(2)>380)
from scipy import ndimage as nd
d=nd.distance_transform_edt(m); z=np.minimum(d/5,1)[...,None]; neu=np.array([134,132,136])*(1-z)+np.array([176,172,166])*z
rk=(w[...,0]-w[...,2]>30)&~m; w[m]=neu[m]; w[rk]=[74,70,66]; i[20:66,200:258]=w; Image.fromarray(i.astype('uint8')).save(G+'hinterzimmer3.png')
