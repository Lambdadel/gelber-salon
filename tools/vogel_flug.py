"""Flugbilder ausrichten: Schnabelspitze liegt in jedem Bild an derselben Stelle. vogel_flug.py blatt vorschau spalten zeilen name breite ziel"""
import sys,numpy as np
from PIL import Image
from leben_blatt import blatt,zellen,fein
b,v,sp,ze,n,br,Z=sys.argv[1:8]; c=[q for q in zellen(blatt(b,v),int(sp),int(ze)) if q]; P=[]
for q in c: a=np.array(q)[...,3]>0; x=q.width-1; y=int(np.median(a[:,x-12:].any(1).nonzero()[0])); P.append((x,y))
L=max(p[0] for p in P); O=max(p[1] for p in P); U=max(q.height-p[1] for q,p in zip(c,P)); k=float(br)/L
for i,(q,p) in enumerate(zip(c,P)): f=Image.new('RGBA',(L+1,O+U)); f.paste(q,(L-p[0],O-p[1])); f=fein(f,k); f.save(f'{Z}/tier_{n}_{i}.png')
print(n,len(c),f.size)
