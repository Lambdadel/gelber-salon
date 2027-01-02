"""Setzt die neuen Gangbilder (spr_neu_*) in die Passantenblätter: 0-7 Gang, 8/9 stehend seitlich; ab 10 bleibt die Vorderansicht, falls es eine gab"""
from PIL import Image
import glob,os
G='adventure/gfx/'; VORN=['arb','gend','herr','alte','dame','midi']
for f in glob.glob(G+'spr_neu_*@*.png'):
    k,L=os.path.basename(f)[8:-4].split('@'); z=f'{G}spr_pass_{k}@{L}.png'; n=Image.open(f).convert('RGBA'); a=Image.open(z).convert('RGBA'); w=a.width//25; nw=n.width//25; H=max(a.height,n.height); R=Image.new('RGBA',(w*25,H)); R.paste(a,(0,H-a.height))
    bis=10 if k in VORN else 25; R.paste((0,0,0,0),(0,0,bis*w,H))
    for i in range(bis):
        c=n.crop((i*nw,0,i*nw+nw,n.height)); b=c.getbbox(); 
        if b[2]-b[0]>w: print('zu breit',k,L)
        if nw>=w: c=c.crop(((nw-w)//2,0,(nw-w)//2+w,n.height)); R.paste(c,(i*w,H-n.height))
        else: R.paste(c,(i*w+(w-nw)//2,H-n.height))
    R.save(z); os.remove(f)
