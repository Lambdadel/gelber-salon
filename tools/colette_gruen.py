"""Colettes schwarzes Kleid -> dunkelgrün wie die übrige Livree (einmalig; Strümpfe, Schuhe, Haar, Waffe bleiben)."""
import glob,re,sys
import numpy as np
from PIL import Image
G='adventure/gfx/'
def gruen(a,m):
    l=np.minimum(a[...,:3].astype(float).mean(2),50); n=np.dstack([l*.42+2,l*1.45+10,l*.95+6]).clip(0,255); a[m,:3]=n[m].astype('uint8')
SAUM=dict(w1=.80,knie=.80,w2=.79)   # Anteil der Figurhöhe, bis zu dem das Kleid reicht
def sheet(p,cnt,saum,test=False):
    im=Image.open(p).convert('RGBA');a=np.array(im);w=im.width/cnt
    for i in range(cnt):
        x0,x1=round(i*w),round((i+1)*w);b=a[:,x0:x1];al=b[...,3]>60
        if not al.any(): continue
        ys=np.where(al.any(1))[0];y0,y1=ys[0],ys[-1]+1;h=y1-y0;yy=np.arange(b.shape[0])[:,None]
        c=b[...,:3].astype(int);mx=c.max(2);mn=c.min(2);warm=c[...,0]-c[...,2]
        stand=saum==.79
        m=al&(mx<92)&(mx-mn<26)&(warm<20)&(yy>=y0+h*(.17 if stand else .24))&(yy<y0+h*saum)
        if n=='waffe': m&=~((yy>=y0+h*.37)&(yy<y0+h*.52)&(np.arange(b.shape[1])[None]>b.shape[1]*.33)&(np.arange(b.shape[1])[None]<b.shape[1]*.67))
        gruen(b,m)
        if n in('waffe','tablett') or cnt==25 and i in(10,11,13,14,15,16,17,18):   # Haar der Vorderansicht: schwarz -> dunkelbraun
            hz=al&(yy<y0+h*.165)&(mx<95)&(warm<45)&(mx-mn<45); l=c.mean(2); b[hz,:3]=np.dstack([l*1.25+22,l*.8+8,l*.5+4]).clip(0,255).astype('uint8')[hz]
    im=Image.fromarray(a,'RGBA');im.save(p)
for p in glob.glob(G+'spr_colette*.png'):
    n=re.search(r'spr_colette_?(\w*?)(@|\.)',p)[1];sheet(p,25 if n=='' else 1,SAUM.get(n,.79))
for k in(0,1):
    p=f'{G}hd_colette_{k}.png';im=Image.open(p).convert('RGB');a=np.array(im);c=a.astype(int);mx=c.max(2);yy=np.arange(a.shape[0])[:,None]
    m=(mx<95)&(mx>14)&(mx-c.min(2)<30)&(yy>a.shape[0]*.72);gruen(a,m);Image.fromarray(a).save(p)
