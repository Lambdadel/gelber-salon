# 16:9-Canva-Bild ohne Balken -> Raumhintergrund: raum169.py quelle.jpg name breite [vmitte 0..1]
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
q,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); vm=float(sys.argv[4]) if len(sys.argv)>4 else 0.5
im=Image.open(q).convert('RGB'); W,H=im.size; h=round(W*144/w)
if h>H: x=round((W-H*w/144)/2); im=im.crop((x,0,W-x,H)); W,H=im.size; h=H
y0=max(0,min(H-h,round(H*vm-h/2))); r=im.crop((0,y0,W,y0+h)); r.resize((w,144),Image.BOX).save('/home/user/gelber-salon/adventure/gfx/%s.png'%n)
r.resize((w*4,576),Image.LANCZOS).save('/mnt/project-files/adventure/originale/%s.jpg'%n,quality=90); print(n,W,H,y0,h)
