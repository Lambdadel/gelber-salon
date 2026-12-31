# Weißer Hintergrund NUR vom Rand her (eingeschlossene Weißflächen bleiben – Schürzen, Handschuhe, Gesichter)
import sys, numpy as np
from PIL import Image
from scipy import ndimage
a=np.array(Image.open(sys.argv[1]).convert('RGBA')); rgb=a[...,:3].astype(int)
wh=(rgb.min(2)>228)&((rgb.max(2)-rgb.min(2))<20)
lab,n=ndimage.label(wh); border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border)); bg=ndimage.binary_dilation(bg,iterations=1)&(rgb.min(2)>200)|bg
a[...,3]=np.where(bg,0,255); Image.fromarray(a).save(sys.argv[2])
