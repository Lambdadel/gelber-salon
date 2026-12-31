"""Neue Nebenfigur anlegen: neu_npc.py ordner name spalten zeilen slots [lauf]. Grundgerüst = Maße des Dieners, danach stand_blatt und ggf. lauf_blatt."""
import sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import stand_blatt,lauf_blatt
G=lauf_blatt.G
d,n,sp,ze,sl=sys.argv[1:6]
for p in glob.glob(G+f'spr_{n}_*@*.png'): os.remove(p)
for p in glob.glob(G+'spr_diener@*.png'): Image.open(p).convert('RGBA').save(p.replace('diener',n))
stand_blatt.baue(d,n,int(sp),int(ze),sl)
if 'lauf' in sys.argv[6:]: lauf_blatt.baue(d,n)
else:
    for p in glob.glob(G+f'spr_{n}@*.png'):
        im=Image.open(p).convert('RGBA');w=im.width//25;o=Image.new('RGBA',im.size);da='seite' in sl
        q=[8 if da else 10]*10+[10,10,12 if 'hinten' in sl else 10]+[10]*6+[12 if 'hinten' in sl else 10]*6
        for i,j in enumerate(q): o.paste(im.crop((j*w,0,j*w+w,im.height)),(i*w,0))
        o.save(p)
