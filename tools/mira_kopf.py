"""Miras Kopf in der Nahaufnahme verkleinern: Katze freistellen, leeren Raum (Canva) dahinter, Kopf um den Hals skaliert wieder aufsetzen.
   mira_kopf.py <leerer_raum.jpg> [Faktor=.83]; Vorlage sind die alten Bilder aus git (9a439fe5)"""
import sys,subprocess,io,numpy as np,cv2
from PIL import Image
S=float(sys.argv[2]) if len(sys.argv)>2 else .83; U=4; AX,AY=160,73
leer=np.array(Image.open(sys.argv[1]).convert('RGB').resize((320,144),Image.LANCZOS)).astype(float)
def holen(n): return np.array(Image.open(io.BytesIO(subprocess.check_output(['git','show',f'9a439fe5:adventure/gfx/{n}.png']))).convert('RGB'))
for i in range(3):
    a=holen(f'nah_mira_{i}'); b=cv2.resize(a,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC); m=np.full(b.shape[:2],cv2.GC_BGD,'uint8')
    k=lambda x:int(x*U); m[k(1):k(144),k(112):k(208)]=cv2.GC_PR_BGD; cv2.ellipse(m,(k(160),k(45)),(k(39),k(30)),0,0,360,cv2.GC_PR_FGD,-1)
    for e in ([(125,4),(147,22),(126,32)],[(195,4),(173,22),(194,32)]): cv2.fillPoly(m,[np.array(e)*U],cv2.GC_PR_FGD)
    cv2.ellipse(m,(k(160),k(45)),(k(31),k(23)),0,0,360,cv2.GC_FGD,-1); cv2.fillPoly(m,[np.array([(138,68),(182,68),(194,144),(126,144)])*U],cv2.GC_FGD); cv2.fillPoly(m,[np.array([(128,8),(142,22),(129,28)])*U],cv2.GC_FGD); cv2.fillPoly(m,[np.array([(193,8),(178,22),(191,28)])*U],cv2.GC_FGD)
    cv2.grabCut(b[...,::-1].copy(),m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); M=((m==1)|(m==3)).astype('uint8'); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((5,5))); n,L,st,_=cv2.connectedComponentsWithStats(M); M=(L==1+np.argmax(st[1:,4])).astype('uint8')
    if i==0: Mk=M
    M=M|Mk; M=cv2.GaussianBlur(M.astype('float32'),(0,0),1.2)
    # Farbe des leeren Raums rundherum angleichen
    nah=cv2.dilate((M>.3).astype('uint8'),np.ones((61,61)))>0; rand=cv2.resize((nah&(M<.02)).astype('uint8'),(320,144))>0; p=np.zeros_like(leer)
    for c in range(3): x,y=leer[...,c][rand],a[...,c][rand].astype(float); p[...,c]=np.clip((leer[...,c]-x.mean())*min(1.3,y.std()/x.std())+y.mean(),0,255)
    ma=cv2.resize(M,(320,144),interpolation=cv2.INTER_AREA); dk=cv2.resize(cv2.dilate((M>.05).astype('uint8'),np.ones((13,13))).astype('float32'),(320,144),interpolation=cv2.INTER_AREA); dk=np.minimum(1,dk); R=np.zeros((144,320),'float32'); R[0:82,106:205]=1; R=np.clip(cv2.GaussianBlur(R,(0,0),1.5),0,1); dk=np.maximum(dk*(np.arange(144)[:,None]<84),R)[...,None]
    grund=a*(1-dk)+p*dk; Y,X=np.mgrid[0:144,0:320]
    kr=np.clip((Y-66-((X-160)/20.)**2*-3)/4,0,1); rumpf=(np.where(Y>84,1,ma)*np.clip((Y-65)/4,0,1))[...,None]; o=grund*(1-rumpf)+a*rumpf
    # Kopf: Farben mit Deckkraft skalieren
    hm=ma*np.clip((74-Y)/5,0,1); T=np.float32([[S,0,AX*(1-S)],[0,S,AY*(1-S)]]); big=cv2.resize(a.astype('float32')*hm[...,None].astype('float32'),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); bm=cv2.resize(hm.astype('float32'),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    nw,nh=round(320*S),round(144*S); kb=cv2.resize(big,(nw,nh),interpolation=cv2.INTER_AREA); km=np.clip(cv2.resize(bm,(nw,nh),interpolation=cv2.INTER_AREA),0,1); x0,y0=round(AX*(1-S)),round(AY*(1-S))
    bl=cv2.GaussianBlur(kb,(0,0),.8); kb=np.clip(kb+.45*(kb-bl),0,255*km[...,None]); H=np.zeros((144,320,3)); HM=np.zeros((144,320,1)); H[y0:y0+nh,x0:x0+nw]=kb; HM[y0:y0+nh,x0:x0+nw,0]=km
    o=o*(1-HM)+H; Image.fromarray(np.clip(o,0,255).round().astype('uint8')).save(f'adventure/gfx/nah_mira_{i}.png')
