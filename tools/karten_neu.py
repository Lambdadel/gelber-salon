# Setzt einzelne Canva-Gebäude mit weichem Rand in die Stadtpläne (Aufruf: python3 tools/karten_neu.py <Ordner mit kparis.jpg, kparis2.jpg, klondon.jpg, klondon_w.jpg>)
import sys,os
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
D=sys.argv[1]; G='adventure/gfx/'; S=(640,360)
import subprocess,io
def alt(n): return Image.open(io.BytesIO(subprocess.check_output(['git','show','9a439fe5:'+G+n]))).convert('RGB').resize(S,Image.LANCZOS)
base=np.asarray(alt('puz_stadtplan2_g.png')).astype(float); wahn=np.asarray(alt('puz_stadtplan2_g_w.png')).astype(float)
q={k:np.asarray(Image.open(f'{D}/{k}.jpg').convert('RGB').resize(S,Image.LANCZOS)).astype(float) for k in('kparis','kparis2')}
# Kasten in 1600er-Koordinaten
T=[('kparis2',(506,572,648,706)),('kparis2',(444,722,522,838)),('kparis2',(1246,600,1330,732)),('kparis2',(682,232,934,372)),('kparis',(800,617,942,742)),('kparis',(583,533,783,612)),('kparis',(558,708,750,812))]
# Farbabbildung normal -> Wahn
X=np.c_[base.reshape(-1,3),np.ones(S[0]*S[1])]; A=np.linalg.lstsq(X,wahn.reshape(-1,3),rcond=None)[0]
o=base.copy(); w=wahn.copy()
for k,b in T:
    b=[v*.4 for v in b]; m=Image.new('L',S,0); ImageDraw.Draw(m).rounded_rectangle([b[0]+3,b[1]+3,b[2]-3,b[3]-3],6,fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(float)[...,None]/255
    x0,y0,x1,y1=[int(v) for v in b]; s=q[k]
    hell=lambda a:np.percentile(a[max(0,y0-20):y1+20,max(0,x0-20):x1+20].reshape(-1,3),85,axis=0)
    s=np.clip(s*(hell(base)/hell(s)),0,255); o=o*(1-m)+s*m; sw=np.clip(np.c_[s.reshape(-1,3),np.ones(S[0]*S[1])]@A,0,255).reshape(s.shape)
    # Wahnfassung so dunkel und scharf gestochen wie die alten Spitzbauten
    me=sw[y0:y1,x0:x1].mean((0,1)); sw=np.clip((sw-me)*1.7+me*.8,8,235); w=w*(1-m)+sw*m
Image.fromarray(o.round().astype('uint8')).save(G+'puz_stadtplan2_g.png'); Image.fromarray(w.round().astype('uint8')).save(G+'puz_stadtplan2_g_w.png')
for a,b in(('klondon','puz_london2_g'),('klondon_w','puz_london2_g_w')): Image.open(f'{D}/{a}.jpg').convert('RGB').resize(S,Image.LANCZOS).save(G+b+'.png')
