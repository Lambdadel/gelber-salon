"""Katzenbilder aus leben_blatt.py zu einem Set ordnen: gleiche Bildgröße und Lage je Gruppe, damit beim Abspielen nichts springt. katzen_set.py quellordner zielordner"""
import sys,numpy as np
from PIL import Image
Q,Z=sys.argv[1],sys.argv[2]
def lade(n): return Image.open(f'{Q}/tier_{n}.png').convert('RGBA')
def breit(im,f): a=im.resize((round(im.width*f),im.height),Image.BOX); p=np.array(a); p[...,3]=np.where(p[...,3]>127,255,0); return Image.fromarray(p)
def gruppe(ims,kopf=False):
    W=max(i.width for i in ims)+16; H=max(i.height for i in ims); arr=[]
    def auf(im,x): c=Image.new('RGBA',(W,H)); c.paste(im,(x,H-im.height)); return c
    ref=auf(ims[0],(W-ims[0].width)//2); R=np.array(ref).astype(int); aus=[ref]
    for im in ims[1:]:
        best=None
        for x in range(0,W-im.width+1):
            c=np.array(auf(im,x)).astype(int); hm=H*6//10 if kopf else H   # beim Gehen zählen Kopf und Rücken, nicht die Beine
            d=np.abs(c[:hm]-R[:hm]); s=d[...,3].sum()*3+d[...,:3].sum()
            if best is None or s<best[0]: best=(s,x)
        aus.append(auf(im,best[1]))
    l=min(a.getbbox()[0] for a in aus); r=max(a.getbbox()[2] for a in aus); return [a.crop((l,0,r,H)) for a in aus]
def ton(a,b,w=1):   # Farbton des Fells (ohne Weiß) von a an b angleichen
    p=np.array(a).astype(float); q=np.array(b).astype(float); m=(p[...,3]>0)&(p[...,:3].min(2)<135); n=(q[...,3]>0)&(q[...,:3].min(2)<135)
    for c_ in range(3): u,v=p[...,c_][m],q[...,c_][n]; z=(u-u.mean())/u.std()*(v.std()*.5+u.std()*.5)+v.mean(); p[...,c_][m]=np.clip(u*(1-w)+z*w,0,255)
    return Image.fromarray(p.astype('uint8'))
def atem(c): p=c.resize((c.width,c.height-1),Image.NEAREST); q=Image.new('RGBA',c.size); q.paste(p,(0,1)); return q
# Gehen (31-38) kommt aus katzen_gang.py
for k,v in(('luna','luna'),('mira','mira2')):
    R=lambda i:lade(f'{v}-ruhe_{i}'); S=lambda i:lade(f'{v}-sitz_{i}'); J=lambda i:lade(f'{v}-jagd_{i}')
    o={}
    for i,a in zip((0,1,2),gruppe([R(0),R(1),R(2)])): o[i]=a
    o[3]=R(3); o[6]=R(6); o[7]=R(7)
    for i,a in zip((4,5,24,25,26),gruppe([R(4),R(5),S(4),S(5),S(6)])): o[i]=a
    for i in range(8): o[12+i]=J(i)
    for i,a in zip((16,17),gruppe([J(4),J(5)])): o[i]=a
    for i,a in zip((20,21,22,23),gruppe([S(0),S(1),S(2),S(3)])): o[i]=a
    o[27]=S(7); o[28]=atem(o[27]); o[29]=atem(o[0]); o[30]=atem(o[1])
    g=[Image.open(f'{Q}/../g/tier_{k}_{i}.png').convert('RGBA') for i in range(31,39)]
    if k=='mira':
        o={i:ton(a,g[0],.7) for i,a in o.items()}; 
    for i,a in enumerate(g): o[31+i]=a
    for i,a in sorted(o.items()): a.save(f'{Z}/tier_{k}_{i}.png')
    print(k,len(o),{i:a.size for i,a in sorted(o.items())})
