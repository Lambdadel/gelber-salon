"""Schwarze Streifen am oberen und unteren Rand der Raumbilder durch gespiegelte Nachbarzeilen ersetzen: python3 tools/rand_schwarz.py bild bild ..."""
import sys,numpy as np
from PIL import Image
for n in sys.argv[1:]:
    p=f'adventure/gfx/{n}.png'; i=Image.open(p); a=np.array(i.convert('RGB')); t=[]
    for s in (1,-1):
        z=a[::s]; m=z.astype(float).mean((1,2)); k=0
        while k<8 and m[k]<min(7,m[8:14].mean()*.35): k+=1
        if k and m[k]<m[k+1]*.8: k+=1
        for j in range(k): z[j]=z[2*k-j]
        t.append(k)
    Image.fromarray(a).save(p); print(n,t)
