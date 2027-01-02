"""Schwarzer Saum an der stehenden Frontansicht (Bilder 10 und 11) weg: Oberkörper und Rock kommen aus dem sauberen
Schrittbild 13, die Schuhe bleiben aus Bild 10. Aufruf: python3 tools/front_sauber.py hobbs (einmal, auf die git-Fassung)"""
import sys,glob,os
import numpy as np
from PIL import Image
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx','')
def saum(a): w=(a[...,3]>40).sum(1); return max(np.where(w>w.max()*.72)[0])+1
for n in sys.argv[1:]:
  for f in sorted(glob.glob(G+f'spr_{n}@*.png')):
    i=Image.open(f).convert('RGBA'); W=i.width//25; a=np.array(i); A=a[:,10*W:11*W].copy(); B=a[:,13*W:14*W].copy(); s,sa=saum(B),saum(A)
    be=A[sa:].copy(); xs=np.where((be[...,3]>40).any(0))[0]; c=(xs[0]+xs[-1])/2; be[:,abs(np.arange(W)-c)>max(3,A.shape[0]*.085)]=0
    N=np.zeros_like(A); N[:s]=B[:s]; N[sa:]=be
    for y in range(s,sa): N[y]=be[0]
    for k in (10,11): a[:,k*W:(k+1)*W]=N
    Image.fromarray(a).save(f)
