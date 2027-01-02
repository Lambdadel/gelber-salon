"""Figurenblätter, deren Breite nicht durch 25 teilbar ist (ganze Blätter wurden skaliert): jedes Bild in ein gleich breites Feld setzen, sonst wandert die Figur
von Bild zu Bild zur Seite (bis 10 Punkte in den Bildern von hinten). raster_genau.py <zielordner>"""
import glob,re,sys,numpy as np
from PIL import Image
for p in sorted(glob.glob('adventure/gfx/spr_*@*.png')):
    n,L=re.search(r'spr_(.*)@(\d+)\.png',p).groups()
    if int(L)<82 or '_act' in n or n.startswith('pass_') or n.endswith('_L'): continue
    a=Image.open(p).convert('RGBA'); W=a.width
    if W%25==0 or W<25*int(L)*.5: continue
    c=W/25; w=int(np.ceil(c/2)*2); o=Image.new('RGBA',(w*25,a.height))
    for i in range(25):
        x0,x1=round(i*c),round((i+1)*c); o.paste(a.crop((x0,0,x1,a.height)),(i*w+round(w/2-c/2),0))
    o.save(f'{sys.argv[1]}/spr_{n}@{L}.png'); print(n,L,W,w)
