"""Canva-Blatt (einfarbiger Grund oder durchsichtig) -> Einzelbilder. leben_blatt.py blatt.jpg vorschau.png spalten zeilen name:zelle:hoehe:startnr:zellen ...
Alle Zellen einer Angabe bekommen denselben Maßstab: Zelle <zelle> wird <hoehe> Spielpixel hoch. zellen = a-b oder a.b.c; Ausgabe tier_<name>_<n>.png ab startnr."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from lauf_blatt import frei,klein,G
Image.MAX_IMAGE_PIXELS=None
EROS=int(os.environ.get('EROS',3)); SCHW=float(os.environ.get('SCHW',.5))   # dünne Teile (Beine, Masten): EROS=1 SCHW=.3
def fein(im,k):
    if SCHW==.5: return klein(im,k)
    a=np.array(im).astype('float32'); al=a[...,3:]/255; a[...,:3]*=al; w,h=max(1,round(im.width*k)),max(1,round(im.height*k)); ch=[np.array(Image.fromarray(a[...,i]).resize((w,h),Image.BOX)) for i in range(4)]; A=ch[3]/255
    o=np.dstack([np.clip(c/np.maximum(A,.02),0,255) for c in ch[:3]]+[np.where(A>SCHW,255,0)]).astype('uint8'); o[o[...,3]==0]=0; return Image.fromarray(o,'RGBA')
def farbfrei(big):
    b=Image.open(big).convert('RGB'); W=1536*2; b=b.resize((W,round(W*b.height/b.width)),Image.LANCZOS); a=np.array(b).astype(int)
    ecke=np.median(np.concatenate([a[:9].reshape(-1,3),a[-9:].reshape(-1,3)]),0)
    # Grundton als Farbrichtung: kräftig gesättigt in derselben Richtung wie die Ecke, auch eingeschlossen zwischen Beinen und im Bodenschatten
    c=a-a.mean(2,keepdims=True); e=ecke-ecke.mean(); cos=(c*e).sum(2)/(np.linalg.norm(c,axis=2)*np.linalg.norm(e)+1e-6); stark=np.linalg.norm(c,axis=2)/np.linalg.norm(e)
    gr=(cos>.93)&(stark>.28); gr|=np.abs(a-ecke).max(2)<30
    m=nd.binary_erosion(nd.binary_opening(~gr,iterations=1) if EROS>1 else ~gr,iterations=EROS); return np.dstack([a.astype('uint8'),np.where(m,255,0).astype('uint8')])
def blatt(big,vor):
    v=Image.open(vor)
    if v.mode=='RGBA' and (np.array(v)[...,3]>128).mean()<.9: return frei(big,vor)
    return farbfrei(big)
def zellen(a,sp,ze,mini=.0006):
    H,W=a.shape[:2]; L,k=nd.label(a[...,3]>0,np.ones((3,3))); S=nd.sum(L>0,L,range(1,k+1)); C=nd.center_of_mass(L>0,L,range(1,k+1)); out=[None]*(sp*ze)
    for q in range(sp*ze):
        j=[i for i,(s,c) in enumerate(zip(S,C)) if s>60 and int(c[0]/(H/ze))*sp+int(c[1]/(W/sp))==q]
        if not j: continue
        mx=max(S[i] for i in j); m=np.isin(L,[i+1 for i in j if S[i]>mx*.002])
        o=a.copy(); o[~m]=0; im=Image.fromarray(o,'RGBA'); out[q]=im.crop(im.getbbox())
    return out
def baue(big,vor,sp,ze,angaben,ziel=G,pre='tier_'):
    c=zellen(blatt(big,vor),sp,ze)
    for s in angaben:
        n,z,h,st,li=s.split(':'); k=float(h)/c[int(z)].height; li=[int(x) for x in li.split('.')] if '.' in li or '-' not in li else list(range(int(li.split('-')[0]),int(li.split('-')[1])+1))
        for i,q in enumerate(li):
            im=fein(c[q],k); im=im.crop(im.getbbox()); im.save(f'{ziel}{pre}{n}_{int(st)+i}.png'); print(n,int(st)+i,im.size,end=' | ')
    print()
if __name__=='__main__': baue(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5:],os.environ.get('ZIEL',G),os.environ.get('PRE','tier_'))
