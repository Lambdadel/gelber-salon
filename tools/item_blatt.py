"""Inventarbilder (30x20) aus einem Canva-Blatt auf weißem Grund schneiden.
Aufruf: item_blatt.py <blatt.jpg> <spalten> <zeilen> name1,name2,...  (Reihenfolge zeilenweise)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
G='adventure/gfx/'
def schneide(pfad,cols,rows,namen):
    im=Image.open(pfad).convert('RGB'); im=im.resize((im.width//4,im.height//4),Image.LANCZOS); a=np.asarray(im).astype(int)
    weiss=(a.min(2)>236)&((a.max(2)-a.min(2))<14)
    L,k=nd.label(weiss); rand=set(L[0])|set(L[-1])|set(L[:,0])|set(L[:,-1]); bg=np.isin(L,[r for r in rand if r])
    bg=nd.binary_dilation(bg,iterations=1); al=(~bg).astype(np.uint8)*255
    rgba=np.dstack([a.astype(np.uint8),al]); H,W=al.shape; cw=W/cols; ch=H/rows
    for n,name in enumerate(namen):
        c=rgba[round((n//cols)*ch):round((n//cols+1)*ch),round((n%cols)*cw):round((n%cols+1)*cw)]
        t=Image.fromarray(c,'RGBA'); t=t.crop(t.getbbox()); f=min(28/t.width,20/t.height)
        # vormultipliziert verkleinern, damit kein heller Saum entsteht
        p=np.asarray(t).astype(float); p[...,:3]*=p[...,3:]/255; t2=Image.fromarray(p.astype(np.uint8),'RGBA').resize((max(1,round(t.width*f)),max(1,round(t.height*f))),Image.LANCZOS)
        q=np.asarray(t2).astype(float); al2=q[...,3:]; q[...,:3]=np.where(al2>0,q[...,:3]*255/np.maximum(al2,1),0); q[...,3]=np.where(q[...,3]>110,255,0)
        t2=Image.fromarray(np.clip(q,0,255).astype(np.uint8),'RGBA'); o=Image.new('RGBA',(30,20)); o.paste(t2,((30-t2.width)//2,(20-t2.height)//2)); o.save(f'{G}it_{name}.png'); print(name,t2.size)
if __name__=='__main__': schneide(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(','))
