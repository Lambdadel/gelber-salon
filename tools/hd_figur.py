import sys,numpy as np
sys.path.insert(0,'/home/user/gelber-salon/tools')
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import lauf_blatt as LB
G='/home/user/gelber-salon/adventure/gfx/'; n=sys.argv[1]; F=4
LB.W=3072
cells=LB.zellen(LB.frei('/tmp/w/lauf/%s.jpg'%n,'/tmp/w/lauf/%s.vor.png'%n)); print('zellen',[c.size for c in cells])
ref=Image.open(G+'spr_%s@100.png'%n).convert('RGBA'); w=ref.width//25; H=ref.height
out=Image.new('RGBA',(w*F*25,H*F)); rep=[]
for i in range(25):
    fr=ref.crop((i*w,0,i*w+w,H)); bb=fr.getbbox()
    if not bb: rep.append('-'); continue
    fa=np.asarray(fr.crop(bb)).astype(float); best=None
    for j,c in enumerate(cells):
        for fl in (0,1):
            cc=c.transpose(Image.FLIP_LEFT_RIGHT) if fl else c
            s=np.asarray(cc.resize((bb[2]-bb[0],bb[3]-bb[1]),Image.BOX)).astype(float)
            a1=fa[...,3]>128; a2=s[...,3]>128; iou=(a1&a2).sum()/max(1,(a1|a2).sum()); m=a1&a2; d=np.abs(fa[...,:3]-s[...,:3])[m].mean() if m.any() else 99
            asp=abs((cc.width/cc.height)/((bb[2]-bb[0])/(bb[3]-bb[1]))-1)
            sc=iou-d/200-asp
            if best is None or sc>best[0]: best=(sc,j,fl,iou,d,asp)
    sc,j,fl,iou,d,asp=best
    if iou>0.8 and asp<0.12:
        cc=cells[j].transpose(Image.FLIP_LEFT_RIGHT) if fl else cells[j]
        t=cc.resize(((bb[2]-bb[0])*F,(bb[3]-bb[1])*F),Image.LANCZOS); out.paste(t,(i*w*F+bb[0]*F,bb[1]*F)); rep.append('%d%s'%(j,'m' if fl else ''))
    else:
        out.paste(fr.resize((w*F,H*F),Image.NEAREST),(i*w*F,0)); rep.append('px(%.2f)'%iou)
print(n,rep); out.save(G+'hd_spr_%s.png'%n,optimize=True)
out.crop((0,0,w*F*13,H*F)).resize((w*13*2,H*2)).save('/tmp/w/tr2/hdfig_%s.png'%n)
