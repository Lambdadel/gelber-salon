"""Sauberer Gang aus zwei Canva-Teilen (Oberkörper ohne Beine, ein gerades Bein, beide nach rechts blickend).
   Acht Phasen: Ferse setzt auf, Fuß flach, Fuß rollt ab, Bein schwingt mit gebeugtem Knie nach vorn. Erzeugt spr_<name>@<L>.png wie die übrigen Figuren
   (Bild 0-7 Gang, 8/9 und der Rest stehend).
   puppe_gang.py <blatt.jpg> <name> <Anteil Oberkörper an der Höhe> <Beinmaß 1=gleicher Maßstab> <Hüfte x Anteil> <halbe Schrittweite Anteil> <Saumschwung Anteil> [Größenfaktor=1]
   Drittes Teil in der Mitte = einzelner Arm: ARM="<Schulter x Anteil>,<Schulter y Anteil>,<Ausschlag Grad>" als Umgebungsvariable, dann schwingen beide Arme gegengleich."""
import sys,math,numpy as np
from PIL import Image
from scipy import ndimage as nd
big,name=sys.argv[1:3]; T,BM,HX,AW,SCHW=map(float,sys.argv[3:8]); GF=float(sys.argv[8]) if len(sys.argv)>8 else 1
import os; ARM=[float(v) for v in os.environ["ARM"].split(",")] if os.environ.get("ARM") else None; G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx/'); HH=900
im=np.array(Image.open(big).convert('RGB').resize((1600,1600),Image.LANCZOS)).astype(float)
bg=np.median(np.concatenate([im[:40].reshape(-1,3),im[-40:].reshape(-1,3)]),0); d=np.sqrt(((im-bg)**2).sum(2))
# Grund: nur mit dem Rand verbundene oder eindeutig grundfarbene Flächen; weicher Rand, Farbsaum herausrechnen
fest=d>95; L,n=nd.label(fest,np.ones((3,3))); s=nd.sum(fest,L,range(1,n+1)); keep=np.argsort(s)[-(3 if ARM else 2):]+1; m=np.isin(L,keep); m=m|(nd.binary_fill_holes(m)&(d>38)); L,n=nd.label(m,np.ones((3,3)))
m=nd.binary_opening(m,iterations=1); gr=m&(d<60); innen=nd.binary_erosion(m,iterations=4)&~nd.binary_dilation(gr,iterations=3); ix=nd.distance_transform_edt(~innen,return_indices=True)[1]; im=np.where(innen[...,None],im,im[ix[0],ix[1]])
if bg[0]-bg[1]>60: # rosa Grund schimmert durch Schleier und Glas: entfärben
    ro=(np.minimum(im[...,0],im[...,2])-im[...,1])>14; gr2=im.min(2)*.8+10; im=np.where(ro[...,None],gr2[...,None],im)
if 'pfarrer' in name: gn=(im[...,1]-np.maximum(im[...,0],im[...,2]))>6; im=np.where(gn[...,None],im.min(2)[...,None]*.7,im)   # grüner Saum an schwarzem Stoff
L,n=nd.label(m,np.ones((3,3))); s=nd.sum(m,L,range(1,n+1)); bb=nd.find_objects(L); two=sorted(np.argsort(s)[-(3 if ARM else 2):],key=lambda i:bb[i][1].start)
def teil(i): b=bb[i]; return np.dstack([im[b],np.where(L[b]==i+1,255.,0)])
K,B=map(teil,(two[0],two[-1])); AR=teil(two[1]) if ARM else None
def skal(a,f): p=a.copy(); p[...,:3]*=p[...,3:]/255; h,w=round(a.shape[0]*f),round(a.shape[1]*f); q=np.dstack([np.array(Image.fromarray(p[...,i].astype('float32')).resize((w,h),Image.BICUBIC)) for i in range(4)]); q=np.clip(q,0,255); A=q[...,3:]/255; q[...,:3]=np.where(A>.02,q[...,:3]/np.maximum(A,.02),0); return np.clip(q,0,255)
f=HH*T/K.shape[0]; K=skal(K,f); AR=skal(AR,f) if ARM else None; B=skal(B,f*BM); bh,bw=B.shape[:2]; KN,AN=.50,.885
al=B[...,3]>128; cx=np.zeros(bh); 
for y in range(bh): r=np.where(al[y])[0]; cx[y]=(r[0]+r[-1])/2 if len(r) else (cx[y-1] if y else bw/2)
ya=round(bh*AN); r=np.where(al[ya-6])[0]; ank=(r[0]+r[-1])/2; cx[ya:]=ank; a0=cx[round(bh*.06)]; cx[:ya]=nd.gaussian_filter1d(cx,bh*.05)[:ya]; cx=nd.gaussian_filter1d(cx,8)
fuss=np.where(al[round(bh*.97):].any(0))[0]; HEEL,BALL,AH=fuss[0]-ank+6,(fuss[-1]-ank)*.62,bh-ya      # Lage von Ferse und Ballen zum Knöchel
l1=bh*(KN-.06); l2=bh*(AN-KN); W=int(HH*1.0); X0=W//2
def rot(x,y,w): c,s=math.cos(w),math.sin(w); return x*c-y*s, x*s+y*c
STAND=.60; A=HH*AW
def fusspunkt(p):
    """Phase -> (Knöchel x, Knöchel y über Boden, Fußwinkel; positiv = Spitze unten)"""
    p%=1
    if p<STAND:
        q=p/STAND; gx=A-2*A*q; w=-20*(1-q/.18) if q<.18 else 0 if q<.58 else 38*((q-.58)/.42)**1.4
        w=math.radians(w); px=HEEL if w<0 else BALL; dx,dy=rot(-px,-AH,w); return gx+px+dx, dy, w
    q=(p-STAND)/(1-STAND); x0,y0,w0=fusspunkt(STAND-1e-6); x1,y1,w1=fusspunkt(0); e=q*q*(3-2*q); return x0+(x1-x0)*e, y0+(y1-y0)*e-math.sin(math.pi*q)*HH*.028, w0*(1-min(1,q*1.5))+(w1)*max(0,(q-.55)/.45)
def bein(C,hx,hy,ph,dun,gx):
    ax,ay,fw=fusspunkt(ph); ax+=gx; ay+=HH; dx,dy=ax-hx,ay-hy; D=min(math.hypot(dx,dy),(l1+l2)*.9985); w=math.atan2(dx,dy); b=math.acos(max(-1,min(1,(l1*l1+D*D-l2*l2)/(2*l1*D))))
    t1=w+b; kx,ky=hx+l1*math.sin(t1),hy+l1*math.cos(t1); ex,ey=hx+D*math.sin(w),hy+D*math.cos(w); t2=math.atan2(ex-kx,ey-ky)
    # Winkel entlang des Beins weich überblenden, Mittellinie aufsummieren
    U=3; y=np.arange(bh*U)/U; sm=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1)); th=t1+(t2-t1)*sm(bh*(KN-.07),bh*(KN+.07),y)
    fuw=-fw; th=th+(fuw-th)*sm(bh*(AN-.035),bh*(AN+.02),y); MX=np.cumsum(np.sin(th))/U; MY=np.cumsum(np.cos(th))/U; i0=int(bh*.06*U); MX+=hx-MX[i0]; MY+=hy-MY[i0]; ia=int(ya*U); MX+=(ex-MX[ia])*sm(0,bh*AN,y); MY+=(ey-MY[ia])*sm(0,bh*AN,y)
    xs=np.arange(bw*U)/U; yy=np.minimum(y.astype(int),bh-1); S=B[yy][:,np.minimum(xs.astype(int),bw-1)]; off=xs[None,:]-cx[yy][:,None]; OX=MX[:,None]+off*np.cos(th)[:,None]; OY=MY[:,None]-off*np.sin(th)[:,None]
    k=S[...,3]>128; ox=np.round(OX[k]).astype(int); oy=np.round(OY[k]).astype(int); g=(ox>=0)&(ox<W)&(oy>=0)&(oy<HH+30); Z=np.zeros((HH+30,W,4)); c=S[k][g]; c[:,:3]*=dun; c[:,3]=255; Z[oy[g],ox[g]]=c
    # kleine Löcher schließen
    l=Z[...,3]>0; z=nd.binary_closing(l,iterations=3)&~l; ix=nd.distance_transform_edt(~l,return_indices=True)[1]; Z[z]=Z[ix[0][z],ix[1][z]]; l=Z[...,3]>0; C[l]=Z[l]
def arm(C,sx,sy,w,beuge,dun):
    """Arm um die Schulter gedreht (w positiv = nach vorn), Unterarm zusätzlich gebeugt"""
    h,b=AR.shape[:2]; U=3; y=np.arange(h*U)/U; j=h*.10; r=np.where(AR[int(j),:,3]>128)[0]; mx=(r[0]+r[-1])/2
    e=np.clip((y-h*.38)/(h*.16),0,1); th=w+beuge*e*e*(3-2*e); MX=np.cumsum(np.sin(th))/U; MY=np.cumsum(np.cos(th))/U; i0=int(j*U); MX+=sx-MX[i0]; MY+=sy-MY[i0]
    xs=np.arange(b*U)/U; S=AR[np.minimum(y.astype(int),h-1)][:,np.minimum(xs.astype(int),b-1)]; off=xs[None,:]-mx; OX=MX[:,None]+off*np.cos(th)[:,None]; OY=MY[:,None]-off*np.sin(th)[:,None]
    k=S[...,3]>128; ox=np.round(OX[k]).astype(int); oy=np.round(OY[k]).astype(int); g=(ox>=0)&(ox<W)&(oy>=0)&(oy<HH+30); Z=np.zeros((HH+30,W,4)); c=S[k][g]; c[:,:3]*=dun; c[:,3]=255; Z[oy[g],ox[g]]=c
    l=Z[...,3]>0; z=nd.binary_closing(l,iterations=3)&~l; ix=nd.distance_transform_edt(~l,return_indices=True)[1]; Z[z]=Z[ix[0][z],ix[1][z]]; l=Z[...,3]>0; C[l]=Z[l]
def bild(p,steht=False):
    C=np.zeros((HH+30,W,4)); bob=0 if steht else HH*.009*math.cos(4*math.pi*p); kh,kw=K.shape[:2]; oben=HH*(1-GESAMT)+bob+ (0 if steht else HH*.006)
    hx=X0; hy=HH-(l1+l2)*.995-AH+bob+(HH*.004 if steht else HH*.006)
    if ARM:
        sx,sy=hx-kw*HX+kw*ARM[0],oben+kh*ARM[1]; q=0 if steht else math.cos(2*math.pi*(p-.03)); aw=math.radians(ARM[2])
        sw1=-aw*q; sw2=aw*q; beu=lambda w:0 if steht else math.radians(6)+.55*max(0,w)
        arm(C,sx+HH*.008,sy,sw2,beu(sw2),.62)
    if steht: bein2(C,hx+HH*.012,hy,.74); bein2(C,hx-HH*.006,hy,1)
    else: bein(C,hx+HH*.006,hy,p+.5,.70,hx); bein(C,hx,hy,p,1,hx)
    k0=round(hx-kw*HX); y=np.arange(kh); sw=0 if steht else SCHW*HH*math.sin(4*math.pi*p+.9); sh=(np.clip((y/kh-.45)/.55,0,1)**1.6*sw).round().astype(int)
    # Saum: Mantelstoff wird dort, wo ein Bein vorsteht, mitgezogen statt vom Bein durchstoßen
    Le=np.full(kh,np.nan); Re=np.full(kh,np.nan); KL=np.zeros(kh); KR=np.zeros(kh)
    for i in range(kh):
        r=np.where(K[i,:,3]>128)[0]; KL[i],KR[i]=(r[0]+k0+sh[i],r[-1]+k0+sh[i]) if len(r) else (0,0); q=np.where(C[min(HH+29,int(oben)+i),:,3]>0)[0]
        if len(q): Le[i],Re[i]=q[0]-5,q[-1]+5
    g=np.clip((y/kh-.5)/.2,0,1) if SCHW>.008 else y*0
    dr=nd.gaussian_filter1d(nd.maximum_filter1d(np.nan_to_num(np.maximum(0,Re-KR)),41),14)*g; dl=nd.gaussian_filter1d(nd.maximum_filter1d(np.nan_to_num(np.maximum(0,KL-Le)),41),14)*g
    for i in range(kh):
        Y=int(oben)+i
        if SCHW>.008 and 0<=Y<HH+30 and dl[i]+dr[i]>.5:
            r=np.where(K[i,:,3]>128)[0]
            if len(r):
                a,b=KL[i]-dl[i],KR[i]+dr[i]; X=np.arange(int(a),int(b)+1); C[Y,X]=K[i,np.clip(np.round(r[0]+(X-a)/(b-a)*(r[-1]-r[0])).astype(int),r[0],r[-1])]; C[Y,X,3]=255
            continue
        if 0<=Y<HH+30:
            r=np.where(K[i,:,3]>128)[0]
            if len(r): C[Y,r+k0+sh[i]]=K[i,r]; C[Y,r+k0+sh[i],3]=255
    if ARM: arm(C,sx,sy,sw1,beu(sw1),1)
    return C
def bein2(C,hx,hy,dun): # stehend: gerades Bein
    for y in range(bh):
        Y=HH-bh+y; r=np.where(al[y])[0]
        if 0<=Y and len(r): c=B[y,r].copy(); c[:,:3]*=dun; c[:,3]=255; C[Y,(r-ank+hx).astype(int)]=c
GESAMT=1.0
F=[bild(i/8) for i in range(8)]; S=bild(0,True)
def klein(C,L,w,h):
    k=HH*GESAMT/(L*GF); P=C.copy(); P[...,:3]*=P[...,3:]/255; out=np.zeros((h,w,4)); nh=round((HH+30)/k); nw=round(W/k); q=np.dstack([np.array(Image.fromarray(P[...,i].astype('float32')).resize((nw,nh),Image.BOX)) for i in range(4)]); A_=q[...,3]/255; r=np.zeros_like(q); r[...,:3]=q[...,:3]/np.maximum(A_[...,None],.05); r[...,3]=np.where(A_>.5,255,0); r[r[...,3]==0]=0
    bod=round(HH/k); y0=h-2-bod; x0=w//2-nw//2
    for yy in range(nh):
        if 0<=yy+y0<h: a=max(0,-x0); b=min(nw,w-x0); out[yy+y0,a+x0:b+x0]=r[yy,a:b]
    # etwas mehr Zeichnung, wie bei den übrigen Figuren
    v=out[...,3]>0; bl=np.dstack([nd.gaussian_filter(np.where(v,out[...,i],0),.8)/np.maximum(nd.gaussian_filter(v.astype(float),.8),.05) for i in range(3)]); out[...,:3]=np.where(v[...,None],np.clip(out[...,:3]+.35*(out[...,:3]-bl),0,255),0); return Image.fromarray(out.astype('uint8'),'RGBA')
for LV in [28,31,34,37,40,43,46,49,52,55,58,61,64,67,70,73,76,82,88,94,100]:
    ref=Image.open(f'{G}spr_pass_herr@{LV}.png'); w=ref.width//25; h=ref.height; R=Image.new('RGBA',(w*25,h)); fr=[klein(x,LV,w,h) for x in F]; st=klein(S,LV,w,h)
    for i in range(25): R.paste(fr[i] if i<8 else st,(i*w,0))
    R.save(f'{G}spr_{name}@{LV}.png')
print(name,'Zyklus in px bei 76:',round(2*A/STAND*76*GF/HH,1))
V=Image.new('RGB',(9*300,460),(95,110,100))
for i,c in enumerate(F+[S]): q=Image.fromarray(np.clip(c,0,255).astype('uint8'),'RGBA').crop((150,0,750,930)).resize((290,450)); V.paste(q,(i*300,0),q)
V.save(f'/tmp/w/pup/v_{name}.png')
