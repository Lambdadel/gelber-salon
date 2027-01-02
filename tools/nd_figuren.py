# Setzt die Figur mit Maske aus den alten Fassungen notredame_a/b in das neue Raumbild (Aufruf in adventure/)
import subprocess,io
from PIL import Image
import numpy as np
from scipy import ndimage as nd
H='426471ca'
def alt(n): return np.array(Image.open(io.BytesIO(subprocess.check_output(['git','show',f'{H}:./gfx/{n}.png']))).convert('RGB')).astype(float)
A=alt('notredame'); N=np.array(Image.open('gfx/notredame.png').convert('RGB')).astype(float)
def lum(x): return x@np.array([.3,.59,.11])
for k,(x0,y0,x1,y1) in {'a':(133,50,157,80),'b':(279,45,304,80)}.items():
    B=alt('notredame_'+k); o=N.copy()
    if k=='b':  # fuenfte Chimaere zuerst durch Stadt von links daneben ersetzen
        q=N[40:79,252:278]; w=np.zeros((39,26)); w[2:,3:-2]=1; w=nd.gaussian_filter(w,1.0)[...,None]
        o[40:79,279:305]=q*w+o[40:79,279:305]*(1-w)
    box=np.zeros(A.shape[:2],bool); box[y0:y1,x0:x1]=1
    warm=B[...,2]-B[...,0]      # Stein ist warm, Stadt blau
    m=box&((warm<14)|(lum(B)>150))
    m=nd.binary_closing(nd.binary_opening(m),iterations=2)&box
    L,n=nd.label(m); g=nd.sum(m,L,range(1,n+1)); m=nd.binary_fill_holes(L==int(np.argmax(g))+1)
    print(k,m.sum(),[v.start for v in nd.find_objects(m.astype(int))[0]])
    w=np.where(m,1,0)[...,None]; o=o*(1-w)+B*w
    Image.fromarray(np.clip(o,0,255).astype('uint8')).save(f'gfx/notredame_{k}.png')
