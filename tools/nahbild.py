# Canva-Nahbild -> gfx/<name>.png (320x180): nahbild.py quelle.jpg name
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a=Image.open(sys.argv[1]).convert('RGB'); w,h=a.size; th=round(w*180/320); y=max(0,(h-th)//2); a.crop((0,y,w,min(h,y+th))).resize((320,180),Image.BOX).save('/home/user/gelber-salon/adventure/gfx/%s.png'%sys.argv[2])
