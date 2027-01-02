"""Drei Zimmer neu (Max 2.1.2027): Canva-Bilder auf 360 breit, damit Bett, Stuhl und Tür zur Figur passen. Aufruf aus dem Repo: python3 tools/zimmer_neu.py <ordner mit jpg>"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
P=sys.argv[1]+'/'; G='adventure/gfx/'
for n,z,oben,hell in (('gz','gaite_zimmer2',0,1.45),('ga','og_gast4',0,1.06),('va','og_vautrin4',8,1.15)):
    for q,e in (('_n',''),('_w','_w')):
        im=Image.open(P+n+q+'.jpg').convert('RGB'); im=im.resize((360,round(360*im.height/im.width)),Image.LANCZOS); a=np.array(im).astype(float); b=np.dstack([nd.gaussian_filter(a[...,i],.8) for i in range(3)])
        a=np.clip((a+.35*(a-b))*(hell if not e else max(1.15,hell))+2,0,255)
        if n=='ga': a=a*.84+a.mean(2,keepdims=True)*.16
        Image.fromarray(a.astype('uint8')).crop((0,oben,360,oben+144)).save(G+z+e+'.png')
# Stuhl mit Ballettschuhen und leerer Schrank für die Dachkammer: Magenta weg, auf Figurenmaß (Lehne 39, Schrank 78 hoch)
im=Image.open(P+'gzm.jpg').convert('RGB'); im=im.resize((1800,round(1800*im.height/im.width)),Image.LANCZOS); q=np.array(im).astype(float); bg=np.median(q[:20].reshape(-1,3),0)
d=np.minimum(q[...,0],q[...,2])-q[...,1]; db=min(bg[0],bg[2])-bg[1]; al=np.clip(1-(d-db*.12)/(db*.55),0,1); q=(q-(1-al[...,None])*bg)/np.maximum(al[...,None],.05); q=np.clip(q,0,255)
ueber=np.clip(np.minimum(q[...,0],q[...,2])-q[...,1]*1.25-6,0,None); q[...,0]-=ueber*.7; q[...,2]-=ueber
L,k=nd.label(al>.5); gr=nd.sum(al>.5,L,range(1,k+1)); zwei=sorted(np.argsort(gr)[-2:]+1,key=lambda i:nd.center_of_mass(L==i)[1])
for i,(n,h) in zip(zwei,(('stuhl2',39),('schrank2',80))):
    y,x=np.where(L==i); a,b,c,e=y.min(),y.max()+1,x.min(),x.max()+1; A=al[a:b,c:e]; w=round((e-c)*h/(b-a)); R=lambda z:np.array(Image.fromarray(z.astype('float32')).resize((w,h),Image.BOX))
    m=R(A); f=np.dstack([R(q[a:b,c:e,j]*A)/np.maximum(m,.02) for j in range(3)]); Image.fromarray(np.dstack([np.clip(f*1.05,0,255),(m>.5)*255]).astype('uint8'),'RGBA').save(G+'pl_gaite_zimmer_'+n+'.png'); print(n,w,h)
