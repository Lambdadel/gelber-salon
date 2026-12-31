# Canva-Raumbild mit schwarzen Balken -> Spielhintergrund: h22_raum.py quelle.jpg zielname breite
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
q,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3])
im=Image.open(q).convert('RGB'); W,H=im.size
a=np.asarray(im.resize((400,200))).astype(int); z=a.max(2).mean(1); rows=np.where(z>26)[0]
soll=W*144/w; mid=(rows.min()+rows.max()+1)/2/200*H; y0=round(mid-soll/2); y1=round(mid+soll/2)
print(n,'Zeilen',rows.min(),rows.max(),'->',y0,y1,'von',H)
r=im.crop((0,y0,W,y1)); r.resize((w,144),Image.BOX).save('adventure/gfx/%s.png'%n)
r.resize((w*4,576),Image.LANCZOS).save('/mnt/project-files/adventure/originale/%s.jpg'%n,quality=90)
