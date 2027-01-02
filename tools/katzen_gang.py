"""Flüssiger Gang aus Canva-Einzelteilen (Körper ohne Beine, Vorderbein, Hinterbein): acht Bilder, Körper bleibt in allen gleich, nur die Beine laufen.
   katzen_gang.py <blatt.jpg> <vorschau.png> <name> <höhe in Spielpixeln> <zielordner> <stauchung des Rumpfs> [erstes Bild=8]"""
import sys,math,numpy as np
from PIL import Image
from scipy import ndimage as nd
from leben_blatt import blatt
big,vor,name,H,Z,ST=sys.argv[1:7]; H=int(H); ST=float(ST); ERST=int(sys.argv[7]) if len(sys.argv)>7 else 8; M=1500
def pm(im): a=np.array(im).astype('float32'); a[...,:3]*=a[...,3:]/255; return a
def npm(a): A=a[...,3:]/255; o=a.copy(); o[...,:3]=np.where(A>.01,a[...,:3]/np.maximum(A,.01),0); return Image.fromarray(np.clip(o,0,255).astype('uint8'),'RGBA')
im=blatt(big,vor); a=im if isinstance(im,np.ndarray) else np.array(im); im=Image.fromarray(a,'RGBA'); k=M/im.width; im=npm(np.dstack([np.array(Image.fromarray(pm(im)[...,i]).resize((M,round(im.height*k)),Image.BOX)) for i in range(4)]))
a=np.array(im); L,n=nd.label(a[...,3]>100,np.ones((3,3))); s=nd.sum(L>0,L,range(1,n+1)); bb=nd.find_objects(L); gr=sorted(np.argsort(s)[-3:],key=lambda i:bb[i][1].start); ko=gr[0]; vb,hb=sorted(gr[1:],key=lambda i:bb[i][0].start)
def teil(i): b=a[bb[i]].copy(); b[L[bb[i]]!=i+1]=0; return Image.fromarray(b,'RGBA')
K,V,B=teil(ko),teil(vb),teil(hb)
if name=='luna': # der dunkle Fleck oben am Vorderbein würde beim Gehen wie ein Loch wirken
    v=np.array(V); y=np.arange(V.height)[:,None]; d=nd.binary_dilation((v[...,:3].max(2)<165)&(v[...,3]>0)&(y<V.height*.5)&nd.binary_erosion(v[...,3]>0,iterations=5),iterations=2)&(v[...,3]>0); v[d,:3]=(246,241,240); V=Image.fromarray(v,'RGBA')
# Rumpf stauchen: nur unterhalb des Rückens, Kopf und Schwanz bleiben
ka=np.array(K)[...,3]>0; mitte=ka[:,int(K.width*.45):int(K.width*.55)].any(1); ob=int(np.argmax(mitte)); un=len(mitte)-1-int(np.argmax(mitte[::-1]))
ob2=ob+int((un-ob)*.35); rest=K.crop((0,ob2,K.width,K.height)); rest=rest.resize((K.width,round(rest.height*ST)),Image.LANCZOS); N=Image.new('RGBA',(K.width,ob2+rest.height)); N.paste(K.crop((0,0,K.width,ob2)),(0,0)); N.paste(rest,(0,ob2)); K=N; un=ob2+round((un-ob2)*ST)
W=K.width+260; X0=130; boden=un+(172 if name=='luna' else 185)   # Beinfreiheit unter dem Bauch
def strecke(im,lp): # Bein in Ober- und Unterteil trennen: Gelenk bei Anteil lp
    h=im.height; al=np.array(im)[...,3]>100; j=int(h*lp); r=al[j].nonzero()[0]; J=(float((r[0]+r[-1])/2),float(j)); r0=al[int(h*.14)].nonzero()[0]; P=(float((r0[0]+r0[-1])/2),h*.14); f=al[h-8].nonzero()[0]; F=(float(f[0]+(f[-1]-f[0])*.45),h-4.)
    o=np.array(im); u=o.copy(); o[int(j+h*.03):]=0; u[:int(j-h*.03)]=0; return Image.fromarray(o),Image.fromarray(u),P,J,F
def lege(c,im,piv,win,ziel,dunkel): # um piv drehen und piv auf ziel legen
    d=math.radians(win); co,si=math.cos(d),math.sin(d); q=im
    if dunkel: e=np.array(q).astype(float); e[...,:3]*=DUN; q=Image.fromarray(e.astype('uint8'),'RGBA')
    # Ausgabe->Eingabe: Rücktransformation
    t=q.transform(c.size,Image.AFFINE,(co,-si,piv[0]-co*ziel[0]+si*ziel[1],si,co,piv[1]-si*ziel[0]-co*ziel[1]),Image.BICUBIC); c.alpha_composite(t)
def wi(p,q): return math.degrees(math.atan2(q[0]-p[0],q[1]-p[1]))  # 0 = senkrecht nach unten, positiv = nach rechts
def bein(c,im,lp,hueft,fuss,knick,dunkel):
    o,u,P,J,F=strecke(im,lp); l1=math.dist(P,J); l2=math.dist(J,F); d=min(math.dist(hueft,fuss),(l1+l2)*.999); w=wi(hueft,fuss); b=math.degrees(math.acos(max(-1,min(1,(l1*l1+d*d-l2*l2)/(2*l1*d)))))
    w1=w+knick*b; g=(hueft[0]+l1*math.sin(math.radians(w1)),hueft[1]+l1*math.cos(math.radians(w1))); f=(hueft[0]+d*math.sin(math.radians(w)),hueft[1]+d*math.cos(math.radians(w))); w2=wi(g,f)
    lege(c,u,J,w2-wi(J,F),g,dunkel); lege(c,o,P,w1-wi(P,J),hueft,dunkel)
hell=np.array(V)[...,:3][np.array(V)[...,3]>200].mean()>170; DUN=.85 if hell else .74   # helles Fell: fernes Bein nur leicht abdunkeln
VL=V.height*.86-4; SCH=(X0+K.width*.735,boden-math.sqrt(VL*VL-76*76)+3);   # Vorderbein am Ende des Schritts gestreckt, dazwischen zeigt der Ellbogen leicht nach hinten
HUF=(X0+K.width*(.30 if hell else .285),un-(118 if hell else 82)*ST)
A=76; STAND=.62; HEB=42
def pos(ph,x,lift,A=A):
    ph%=1
    if ph<STAND: return (x+A-2*A*ph/STAND,boden)
    q=(ph-STAND)/(1-STAND); e=q*q*(3-2*q); return (x-A+2*A*e,boden-lift*math.sin(q*math.pi))
def bau(i):
    p=i/8; c=Image.new('RGBA',(W,boden+12))
    for (wer,ph,dun) in (('h',.5,1),('v',.75,1)):
        (bein(c,B,.60,(HUF[0]+14,HUF[1]),pos(p+ph,HUF[0]+6,HEB),-1,dun) if wer=='h' else bein(c,V,.46,(SCH[0]+14,SCH[1]),pos(p+ph,SCH[0]+14,HEB*.8),-1,dun))
    c.alpha_composite(K,(X0,0))
    bein(c,B,.60,HUF,pos(p,HUF[0]-8,HEB),-1,0); bein(c,V,.46,SCH,pos(p+.25,SCH[0],HEB*.8),-1,0)
    return c
fr=[bau(i) for i in range(8)]
x0=min(f.getbbox()[0] for f in fr); x1=max(f.getbbox()[2] for f in fr); f0=H/(boden+2); w=round((x1-x0)*f0)
for i,f in enumerate(fr):
    b=pm(f.crop((x0,0,x1,boden+2))); ch=[np.array(Image.fromarray(b[...,j]).resize((w,H),Image.BOX)) for j in range(4)]; AL=ch[3]/255
    o=np.dstack([np.clip(q/np.maximum(AL,.02),0,255) for q in ch[:3]]+[np.where(AL>.45,255,0)]).astype('uint8'); o[o[...,3]==0]=0; Image.fromarray(o,'RGBA').save(f'{Z}/tier_{name}_{ERST+i}.png')
g=Image.new('RGB',(4*560,2*420),(95,110,100))
for i,f in enumerate(fr): q=f.copy(); q.thumbnail((550,410)); g.paste(q,(i%4*560,i//4*420),q)
g.save(f'/tmp/w/gang_{name}.png'); print(name,(w,H),'Schrittweite px',round(2*A/STAND*f0,1))
