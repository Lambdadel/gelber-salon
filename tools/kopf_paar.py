"""Canva-Bild mit zwei Büsten nebeneinander (Mund zu, Mund offen) -> Sprechkopf gfx/hd_<name>_0.png und _1.png (64x64). kopf_paar.py bild name [name2 ...]"""
import sys,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
G=os.path.dirname(os.path.abspath(__file__))+'/../adventure/gfx/'
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size
for i in (0,1):
    t=im.crop((i*W//2,0,(i+1)*W//2,H)); s=min(t.size); x=(t.width-s)//2; t=t.crop((x,0,x+s,s)).resize((64,64),Image.LANCZOS)
    for n in sys.argv[2:]: t.save(G+'hd_%s_%d.png'%(n,i))
