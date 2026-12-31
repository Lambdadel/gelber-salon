"""Gästeblatt (4 Personen x 3 Posen: stehen, zweite Haltung, Applaus) -> ex_<n>@, ex_<n>_b@, ex_<n>_c@. gast_blatt.py ordner blatt n1,n2,n3,n4"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from lauf_blatt import frei,klein,mitte,G
from stand_blatt import zellen
LV=[28,31,34,37,40,43,46,49,52,55,58,61,64,67,70,73,76,82,88,94,100]
d,b,N=sys.argv[1:4]; c=zellen(frei(f'{d}/{b}.jpg',f'{d}/{b}.vor.png'),4,3)
for j,n in enumerate(N.split(',')):
    for q,suf in enumerate(('','_b','_c')):
        im=c[q*4+j]
        for L in LV:
            H=round(L*80/76); k=L*1.02/im.height; s=klein(im,k); m=mitte(s,.6,.98); W=2*int(max(m,s.width-m)+1); t=Image.new('RGBA',(W,max(H,s.height+1))); t.paste(s,(round(W/2-m),t.height-s.height)); t.save(f'{G}ex_{n}{suf}@{L}.png')
