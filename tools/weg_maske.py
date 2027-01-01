"""Straßenmaske einer Stadtkarte (helle, sandfarbene Pixel) als Base64-Bitfeld (320x180) für die Reiselinie.
Aufruf: weg_maske.py <karte.png> [schwelle R] -> druckt Base64, schreibt /tmp/w/v_maske.png"""
import sys, base64, numpy as np
from PIL import Image
from scipy import ndimage as nd
def maske(p,thr=186):
    a=np.asarray(Image.open(p).convert('RGB').resize((320,180),Image.LANCZOS)).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>thr)&(r-b>60)&(g>r*0.68)&(g<r*0.9)
    m[:6]=m[-6:]=0; m[:,:6]=m[:,-6:]=0
    m=nd.binary_closing(m,iterations=1)
    L,k=nd.label(m,structure=np.ones((3,3))); S=nd.sum(m,L,range(1,k+1)); m=np.isin(L,[i+1 for i in range(k) if S[i]>=40])
    return m
if __name__=='__main__':
    m=maske(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 186)
    Image.fromarray((m*255).astype(np.uint8)).resize((1280,720),0).save('/tmp/w/v_maske.png')
    open('/tmp/w/maske.b64','w').write(base64.b64encode(np.packbits(m.astype(np.uint8)).tobytes()).decode()); print(m.mean())
