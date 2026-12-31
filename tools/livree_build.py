# python3 livree_build.py char mapping.json  -> spr_<char>_livree@L (+ _sit,_sitb,_act,_act2)
import sys, json, glob, numpy as np
sys.path.insert(0,'/home/claude/stil')
from PIL import Image
from fbc import fb_cycle
G='/home/claude/gelber-salon/adventure/gfx/'
c=sys.argv[1]; M=json.load(open(sys.argv[2]))
def bbox(al):
    ys=np.where(al.any(1))[0]; xs=np.where(al.any(0))[0]
    return (ys[0],ys[-1]+1,xs[0],xs[-1]+1) if len(ys) else None
def torso(al):
    b=bbox(al); h=b[1]-b[0]; r=al[b[0]+int(h*0.22):b[0]+int(h*0.42)]; xs=np.where(r.any(0))[0]; return (xs[0]+xs[-1]+1)/2
def load(p):
    a=Image.open(p).convert('RGBA'); A=np.asarray(a).copy(); A[...,3]=np.where(A[...,3]>140,255,0); a=Image.fromarray(A); b=bbox(A[...,3]>0); return a.crop((b[2],b[0],b[3],b[1]))
def fit(src,cell):
    al=np.asarray(cell)[...,3]>0; b=bbox(al)
    FW,FH=cell.size
    if b is None: return Image.new('RGBA',(FW,FH),(0,0,0,0))
    th=b[1]-b[0]; k=th/src.height; s=src.resize((max(1,round(src.width*k)),th),Image.LANCZOS)
    ar=np.asarray(s).copy(); ar[...,3]=np.where(ar[...,3]>110,255,0); s=Image.fromarray(ar)
    cx=torso(al); sx=torso(ar[...,3]>0); x=int(round(cx-sx))
    tmp=Image.new('RGBA',(FW+2*s.width,FH),(0,0,0,0)); tmp.alpha_composite(s,(x+s.width,b[1]-th)); return tmp.crop((s.width,0,s.width+FW,FH))
def sheet(base, ncell, imgs, out):
    for p in glob.glob(G+f'spr_{base}@*.png'):
        L=p.split('@')[1][:-4]; sp=Image.open(p).convert('RGBA'); FW=sp.width//ncell; FH=sp.height; o=Image.new('RGBA',sp.size,(0,0,0,0))
        cells=[sp.crop((i*FW,0,(i+1)*FW,FH)) for i in range(ncell)]
        for i,im in imgs.items():
            o.alpha_composite(fit(im,cells[i]),(i*FW,0))
        if base==c:   # vorne/hinten-Laufzyklen
            for st,dst in ((10,13),(12,19)):
                cyc=fb_cycle(o.crop((st*FW,0,(st+1)*FW,FH)))
                cyc=cyc[0] if isinstance(cyc,tuple) else cyc
                for k,f in enumerate(cyc[:6]): o.paste((0,0,0,0),((dst+k)*FW,0,(dst+k+1)*FW,FH)); o.alpha_composite(f.convert('RGBA'),((dst+k)*FW,0))
        o.save(G+f'spr_{out}@{L}.png')
P=lambda k: load(M[k])
walk={i:P(f'f{i}') for i in range(8)}; walk.update({8:P('f9'),9:P('f9'),10:P('front'),11:P('front'),12:P('back')})
sheet(c,25,walk,c+'_livree')
if 'sit' in M: sheet(c+'_sit',1,{0:P('sit')},c+'_livree_sit')
if 'sitb' in M: sheet(c+'_sitb',1,{0:P('sitb')},c+'_livree_sitb')
if all(f'act_{i}' in M for i in range(6)): sheet(c+'_act',6,{i:P(f'act_{i}') for i in range(6)},c+'_livree_act')
if all(f'act2_{i}' in M for i in range(6)): sheet(c+'_act2',6,{i:P(f'act2_{i}') for i in range(6)},c+'_livree_act2')
print('ok',c)
