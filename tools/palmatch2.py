"""Pose an die Farben der Standfigur angleichen – Nächster-Nachbar über ALLE Farben der Figur (kein Zusammenlegen kleiner Flächen wie Gesichter)
python3 palmatch2.py name pose"""
import sys, glob, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
n,pose=sys.argv[1],sys.argv[2]; G='/home/claude/gelber-salon/adventure/gfx/'
sp=np.asarray(Image.open(G+f'spr_{n}@100.png').convert('RGBA')); px=sp[...,:3][sp[...,3]>0]
pal=np.unique(px,axis=0).astype(float); T=cKDTree(pal)
for f in sorted(glob.glob(G+f'spr_{n}_{pose}@*.png')):
    a=np.asarray(Image.open(f).convert('RGBA')).copy(); m=a[...,3]>0
    d,i=T.query(a[...,:3][m].astype(float)); new=pal[i]
    # nur angleichen, wenn die Palettenfarbe nah genug ist, sonst Original behalten
    keep=d>28; new[keep]=a[...,:3][m][keep]; a[...,:3][m]=new.astype(np.uint8); Image.fromarray(a).save(f)
print('ok',n,pose)
