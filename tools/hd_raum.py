from PIL import Image
import numpy as np
R='/home/user/gelber-salon/adventure/gfx/'; L='/tmp/w/lauf/'
base=Image.open(R+'club3.png').convert('RGB')
def fit(n,x0):
    im=Image.open(L+n+'.jpg').convert('RGB'); print(n,im.size); sm=im.copy(); sm.thumbnail((576,400)); w,h=sm.size
    ref=np.asarray(base.crop((x0,0,x0+288,144)).resize((576,288),Image.BILINEAR)).astype(int); best=None
    for sx in np.arange(0.96,1.045,0.01):
        for sy in np.arange(0.96,1.045,0.01):
            W,H=round(576*sx),round(288*sy); t=np.asarray(sm.resize((W,H),Image.BILINEAR)).astype(int)
            for dx in range(-12,13,2):
                for dy in range(-12,13,2):
                    # ueberlappung
                    a0=max(0,dx); a1=min(576,dx+W); b0=max(0,dy); b1=min(288,dy+H)
                    if a1-a0<500 or b1-b0<250: continue
                    d=np.abs(ref[b0:b1,a0:a1]-t[b0-dy:b1-dy,a0-dx:a1-dx]).mean()
                    if best is None or d<best[0]: best=(d,sx,sy,dx,dy)
    print(n,best); return im,best
out=Image.new('RGB',(1728,576)); parts=[]
for n,x0 in (('hdcl',0),('hdcr',144)):
    im,(d,sx,sy,dx,dy)=fit(n,x0); W,H=round(1152*sx),round(576*sy); t=im.resize((W,H),Image.LANCZOS); c=Image.new('RGB',(1152,576)); c.paste(t,(dx*2,dy*2)); parts.append(np.asarray(c).astype(float))
l,r=parts; o=np.zeros((576,1728,3)); o[:,:576]=l[:,:576]; o[:,1152:]=r[:,576:]
a=np.clip((np.arange(576)-200)/176,0,1)[None,:,None]; o[:,576:1152]=l[:,576:]*(1-a)+r[:,:576]*a
Image.fromarray(o.astype('uint8')).save(R+'hd_club3.png',optimize=True)
Image.fromarray(o.astype('uint8')).resize((1296,432)).save('/tmp/w/tr2/hdc.png')
