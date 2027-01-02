"""Hintergrundreste aus den Figurenblättern entfernen: violette Säume in Lücken und an Rändern, weiße Lücken, lose Punkte.
   reste.py <Ordner, wird geändert>      Figuren mit violetter Kleidung stehen nicht in der Liste."""
import sys,glob,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
Z=sys.argv[1]; LILA='amory lebihan quere pruett tilney ferguson quill caradec gardien fremder summer fevrier'.split(); PUNKT=LILA+'odile leib soazig hale_livree_act'.split()
for p in sorted(glob.glob(f'{Z}/spr_*@*.png')):
    n,L=re.search(r'spr_(.*)@(\d+)',p).groups(); L=int(L)
    if n=='vautrin':      # Farbreste des Anzugs an Nase und Haar
        a=np.array(Image.open(p).convert('RGBA')).astype(int); w=a.shape[1]//25
        for i in range(10):
            f=a[:,i*w:(i+1)*w]; m=f[...,3]>128; y=np.where(m)[0]; H=(np.arange(f.shape[0])-y.min())[:,None]/(y.max()-y.min()); r,g,b=f[...,0],f[...,1],f[...,2]
            x=m&(H<.125)&(((r>g*1.25)&(b>g*1.15))|((r>120)&(r>g*2.1))); q=nd.distance_transform_edt(~(m&~x),return_distances=False,return_indices=True); f[x]=f[q[0],q[1]][x]
        Image.fromarray(a.astype('uint8'),'RGBA').save(p); continue
    if n not in PUNKT: continue
    a=np.array(Image.open(p).convert('RGBA')).astype(int); w=a.shape[1]//25; weg=0
    for i in range(25):
        f=a[:,i*w:(i+1)*w]; m=f[...,3]>128; r,g,b=f[...,0],f[...,1],f[...,2]; y=np.where(m)[0]; 
        if not len(y): continue
        t,u=y.min(),y.max(); H=(np.arange(f.shape[0])-t)[:,None]/(u-t); x=np.zeros_like(m)
        if n in LILA: 
            v=m&(r>g*1.3)&(b>g*1.3)&(np.minimum(r,b)-g>(14 if n!='quill' else 30)); x|=v      # Lücke zwischen Arm und Rumpf oder Beinen: wieder durchsichtig
        if n=='leib' and i==12: x|=(f[...,:3].min(2)>150)&m&(H>.18)&(H<.47)
        k=m&~x; l,c=nd.label(k,np.ones((3,3))); s=nd.sum(k,l,range(1,c+1))
        if c>1: x|=np.isin(l,[j+1 for j,q in enumerate(s) if q<max(3,7*(L/76)**2)])
        # was mitten in geschlossener Fläche liegt, wird eingefärbt statt ausgestanzt
        innen=x&(nd.uniform_filter((m&~x).astype(float),3)>.7); q=nd.distance_transform_edt(~(m&~x),return_distances=False,return_indices=True); f[innen]=f[q[0],q[1]][innen]; f[x&~innen]=0; weg+=int(x.sum())
    Image.fromarray(a.astype('uint8'),'RGBA').save(p)
    if L==76: print(n,weg)
