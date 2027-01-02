"""Weiße Restflächen in Öffnungen von Inventarbildern durchsichtig machen und lose Pixel entfernen.
python3 tools/item_loch.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx','')
for n,mi in {'immortelle':200,'schere':190,'turmschl':200,'stethoskop':215,'kellerschl':205,'logenschl':200,'petroleum':205,'eisenschluessel':200}.items():
    f=G+f'it_{n}.png'; a=np.array(Image.open(f).convert('RGBA')); p=a[...,:3].astype(int); w=(p.min(-1)>mi)&(p.max(-1)-p.min(-1)<30)&(a[...,3]>0)
    l,k=nd.label(w); s=nd.sum(w,l,range(1,k+1)); weg=np.isin(l,[i+1 for i,q in enumerate(s) if q>=3]); a[weg,3]=0; print(n,int(weg.sum())); Image.fromarray(a).save(f)
# heller Saum rund um die Öffnungen
for n,mi in {'immortelle':130,'turmschl':120,'eisenschluessel':125}.items():
    f=G+f'it_{n}.png'; a=np.array(Image.open(f).convert('RGBA'))
    for _ in range(3):
        p=a[...,:3].astype(int); w=(p.min(-1)>mi)&(p.max(-1)-p.min(-1)<50)&(a[...,3]>0)
        if n!='eisenschluessel' or _: w&=nd.binary_dilation(a[...,3]==0)
        a[w,3]=0
    Image.fromarray(a).save(f)
for f in ['it_rollenheft','pl_salon_quartett']:
    a=np.array(Image.open(G+f+'.png').convert('RGBA')); l,k=nd.label(a[...,3]>40,np.ones((3,3))); s=nd.sum(a[...,3]>40,l,range(1,k+1)); weg=np.isin(l,[i+1 for i,q in enumerate(s) if q<=2]); a[weg,3]=0; print(f,int(weg.sum())); Image.fromarray(a).save(G+f+'.png')
