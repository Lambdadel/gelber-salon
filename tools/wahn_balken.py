"""Canva-Wahnfassung mit schwarzen Balken (Vorlage aus tools/ref/wahn, 1600x800) -> gfx/<name>_w.png in der Größe des Originals. wahn_balken.py ordner name [name ...]"""
import sys,os,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
G=os.path.dirname(os.path.abspath(__file__))+'/../adventure/gfx/'
for n in sys.argv[2:]:
    o=Image.open(G+n+'.png'); w,h=o.size; im=Image.open(sys.argv[1]+'/'+n+'.jpg').convert('RGB'); W,H=im.size
    soll=W*h/w; g=np.asarray(im.convert('L').resize((64,H))).mean(1); hell=np.where(g>10)[0]; y0,y1=int(hell[0]),int(hell[-1])+1
    if abs((y1-y0)-soll)>soll*0.06: y0=round((H-soll)/2); y1=round(y0+soll); print(n,'Balken nicht erkannt, mittig geschnitten')
    im.crop((0,y0,W,y1)).resize((w,h),Image.BOX).save(G+n+'_w.png'); print(n,y0,y1,round(soll))
