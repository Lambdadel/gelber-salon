"""Weißer Canva-Grund zwischen Beinen und Armen (eingeschlossene Flächen) durchsichtig: weissloch.py name ..."""
import sys,os,glob
import numpy as np
from PIL import Image
from scipy import ndimage as nd
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx','')
for n in sys.argv[1:]:
    t=0
    for f in glob.glob(G+f'spr_{n}@*.png'):
        a=np.array(Image.open(f).convert('RGBA')); p=a[...,:3].astype(int); on=a[...,3]>40
        kern=(p.min(-1)>232)&(p.max(-1)-p.min(-1)<14)&on
        saum=(p.min(-1)>196)&(p.max(-1)-p.min(-1)<30)&on&nd.binary_dilation(kern,np.ones((3,3)))
        w=kern|saum; a[w,3]=0; t+=int(w.sum()); Image.fromarray(a).save(f)
    print(n,t)
