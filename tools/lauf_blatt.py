"""Canva-Laufblatt (4x2: Seite 1-4, vorn 1-2, hinten 1-2) -> Laufbilder 0-7 und 13-24 im 25er-Sprite. lauf_blatt.py ordner name...
ordner enthält <name>.jpg (hochskaliert) und <name>.vor.png (200-px-Vorschau mit Transparenz)."""
import sys, glob, os, cv2, numpy as np
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
G=os.path.dirname(os.path.abspath(__file__))+'/../adventure/gfx/'; W=1536
def frei(big,vor):
    b=Image.open(big).convert('RGB'); H=round(W*b.height/b.width); b=b.resize((W,H),Image.LANCZOS); v=Image.open(vor).convert('RGBA'); al=np.array(v.getchannel('A')); a=np.array(b)
    if (al>128).mean()>.9:
        ecke=np.median(np.concatenate([a[:9].reshape(-1,3),a[-9:].reshape(-1,3)]),0); hell=a.min(2)>232 if ecke.min()>232 else np.abs(a.astype(int)-ecke).max(2)<22  # einfarbiger Grund, weiß oder grau
        L,k=nd.label(hell); rand=set(np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]))-{0}; gr=nd.sum(hell,L,range(1,k+1)); sat=(a.max(2).astype(int)-a.min(2)); ms=nd.mean(sat,L,range(1,k+1)); rand|={j+1 for j in range(k) if gr[j]>350 and ecke.min()<=232 and ms[j]<sat[:9].mean()+3}; m=~np.isin(L,list(rand)); m=nd.binary_erosion(nd.binary_opening(m,iterations=2),iterations=4)  # Löcher nur bei echtem Grundgrau
    else:
        A=np.array(v.getchannel('A').resize((W,H),Image.BICUBIC)); gc=np.where(A>128,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype('uint8'); r=W//200
        gc[nd.binary_erosion(A>128,iterations=r//2+1)]=cv2.GC_FGD; gc[~nd.binary_dilation(A>128,iterations=r//2+1)]=cv2.GC_BGD
        bg=np.zeros((1,65)); fg=np.zeros((1,65)); cv2.grabCut(a[...,::-1].copy(),gc,None,bg,fg,2,cv2.GC_INIT_WITH_MASK); m=(gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD); m=nd.median_filter(m,5)
    return np.dstack([a,np.where(m,255,0).astype('uint8')])
def zellen(a):
    L,k=nd.label(a[...,3]>0,np.ones((3,3))); S=nd.sum(L>0,L,range(1,k+1)); C=nd.center_of_mass(L>0,L,range(1,k+1)); cw=a.shape[1]/4; ch=a.shape[0]/2; out=[]
    gr=[j for j,s in enumerate(S) if s>8000]; assert len(gr)>=8,len(gr)
    # nach Zeile (Schwerpunkt) und Spalte sortieren, Kleinteile der nächsten Figur zuordnen
    z=sorted(sorted(gr,key=lambda j:-S[j])[:8],key=lambda j:C[j][0]); z=sorted(z[:4],key=lambda j:C[j][1])+sorted(z[4:],key=lambda j:C[j][1])
    for j in z:
        m=L==j+1; ys,xs=np.where(m); box=(xs.min()-14,ys.min()-14,xs.max()+14,ys.max()+14)
        for q,(s,c) in enumerate(zip(S,C)):
            if q not in z and s>150 and box[0]<c[1]<box[2] and box[1]<c[0]<box[3]: m|=L==q+1
        o=a.copy(); o[~m]=0; im=Image.fromarray(o,'RGBA'); out.append(im.crop(im.getbbox()))
    return out
def klein(im,k):
    a=np.array(im).astype(float); al=a[...,3:]/255; a[...,:3]*=al; p=Image.fromarray(np.zeros((1,1),'uint8')); w,h=max(1,round(im.width*k)),max(1,round(im.height*k))
    ch=[np.array(Image.fromarray(a[...,i].astype('float32')).resize((w,h),Image.BOX if k<.5 else Image.LANCZOS)) for i in range(4)]; A=ch[3]/255; o=np.dstack([np.clip(c/np.maximum(A,.02),0,255) for c in ch[:3]]+[np.where(A>.5,255,0)]).astype('uint8'); o[o[...,3]==0]=0; return Image.fromarray(o,'RGBA')
def mitte(im,lo=.25,hi=.5):
    al=np.array(im)[...,3]>0; h=al.shape[0]; t=np.where(al[int(h*lo):int(h*hi)].any(0))[0]; return (t[0]+t[-1]+1)/2
def hoehe(im): b=im.getbbox(); return b[3]-b[1]
def baue(d,n):
    c=zellen(frei(f'{d}/{n}.jpg',f'{d}/{n}.vor.png')); ref=Image.open(f'{G}spr_{n}@100.png').convert('RGBA'); w=ref.width//25; fr=lambda i:ref.crop((i*w,0,i*w+w,ref.height))
    ks=hoehe(fr(8))/c[1].height; kv=hoehe(fr(10))/c[4].height; kh=hoehe(fr(12))/c[6].height
    # neue Bildbreite: Schrittbilder müssen ganz hineinpassen (zu beiden Seiten gleich, Figur bleibt mittig)
    halb=w/2
    for i in range(8):
        k=ks if i<4 else kv if i<6 else kh; m=mitte(c[i]); halb=max(halb,(max(m,c[i].width-m))*k+1)
    nw=int(np.ceil(halb))*2; nw=max(nw,w+(w%2)) if nw>w else w; print(n,'Breite',w,'->',nw,'Maße %.3f %.3f %.3f'%(ks,kv,kh))
    for p in glob.glob(f'{G}spr_{n}@*.png'):
        alt=Image.open(p).convert('RGBA'); zw=alt.width//25; f=alt.height/ref.height; nz=round(nw*f); nz+= (nz-zw)%2; bot=[alt.crop((i*zw,0,i*zw+zw,alt.height)).getbbox()[3] for i in(8,10,12)]; o=Image.new('RGBA',(nz*25,alt.height))
        for i in(8,9,10,11,12): o.paste(alt.crop((i*zw,0,i*zw+zw,alt.height)),(i*nz+(nz-zw)//2,0))
        g=lambda i:hoehe(alt.crop((i*zw,0,i*zw+zw,alt.height)))
        ka,kb,kc=g(8)/c[1].height,g(10)/c[4].height,g(12)/c[6].height
        def setz(q,slot,k,b,hub=0):
            s=klein(c[q],k); m=mitte(s); x=round(nz/2-m); x=max(0,min(nz-s.width,x)); y=b-s.height-hub; t=Image.new('RGBA',(nz,alt.height)); t.paste(s,(x,y)); o.paste(t,(slot*nz,0))
        for s,q in enumerate((0,0,1,1,2,2,3,3)): setz(q,s,ka,bot[0])
        for s,(q,h) in enumerate(((4,0),(4,1),(4,0),(5,0),(5,1),(5,0))):
            h=h if f>.6 else 0; setz(q,13+s,kb,bot[1],h)
            if n=='lavergne' and q==4: o.paste(o.crop((12*nz,0,13*nz,alt.height)),((19+s)*nz,0))   # Gegenstand wechselt sonst die Hand
            else: setz(q+2,19+s,kc,bot[2],h)
        o.save(p)
if __name__=='__main__':
    for n in sys.argv[2:]: baue(sys.argv[1],n)
