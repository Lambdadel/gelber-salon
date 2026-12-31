# Passanten: alle acht Schrittbilder auf dieselbe Figurenhöhe bringen und auf dieselbe Grundlinie stellen (nur Strecken vorhandener Bilder), danach Kopf wieder ausrichten (kopf_ruhig.py)
import glob
import numpy as np
from PIL import Image
n=0
for f in sorted(glob.glob('adventure/gfx/spr_pass_*@*.png')):
    im=Image.open(f).convert('RGBA'); A=np.asarray(im); fw=A.shape[1]//25; H=A.shape[0]
    bb=[]
    for i in range(8):
        ys,xs=np.where(A[:,i*fw:(i+1)*fw,3]>0)
        bb.append(None if len(ys)==0 else (xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    if any(b is None for b in bb): continue
    hz=int(np.median([b[3]-b[1] for b in bb])); bot=int(np.median([b[3] for b in bb])); ch=False
    for i,b in enumerate(bb):
        h=b[3]-b[1]
        if h==hz and b[3]==bot: continue
        fr=im.crop((i*fw+b[0],b[1],i*fw+b[2],b[3]))
        if h!=hz: fr=fr.resize((fr.width,hz),Image.NEAREST)
        if bot-hz<0: continue
        im.paste((0,0,0,0),(i*fw,0,(i+1)*fw,H)); im.paste(fr,(i*fw+b[0],bot-hz)); ch=True
    if ch: im.save(f); n+=1
print('Blätter geändert',n)
