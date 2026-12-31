"""hochskaliertes Canva-Bild (ohne Transparenz) + Transparenz der 200-px-Vorschau -> 800-px-PNG: canva_komb.py vorschau.png gross.jpg ziel.png"""
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
v,h,z=sys.argv[1:4]; N=800
big=Image.open(h).convert('RGB').resize((N,N),Image.LANCZOS); p=Image.open(v).convert('RGBA'); al=np.array(p)[...,3]
if (al>200).mean()>.95: big.save(z)     # hatte einen Magenta-Grund, wird beim Bauen freigestellt
else:
    A=np.array(p.getchannel('A').resize((N,N),Image.BICUBIC)); o=np.dstack([np.array(big),np.where(A>128,255,0).astype('uint8')]); Image.fromarray(o,'RGBA').save(z)
