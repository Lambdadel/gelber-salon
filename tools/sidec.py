import math, numpy as np
from PIL import Image
UP=4
def runs(row):
    r=[];ins=False
    for x,v in enumerate(row):
        if v and not ins: s=x;ins=True
        if not v and ins: r.append((s,x));ins=False
    if ins: r.append((s,len(row)))
    return r

def place(canvas, im, dx, dy):
    canvas.alpha_composite(im, (int(dx), int(dy))) if dx>=0 and dy>=0 else canvas.paste(im,(int(dx),int(dy)),im)

def rot_layer(layer, piv, ang):
    # layer: RGBA PIL at frame size; rotate around piv by ang (radians, + = foot nach vorn/rechts)
    w,h=layer.size
    big=layer.resize((w*UP,h*UP),Image.NEAREST)
    big=big.rotate(math.degrees(ang),resample=Image.BICUBIC,center=(piv[0]*UP,piv[1]*UP))
    a=np.asarray(big).copy();
    sm=Image.fromarray(a,'RGBA')
    rgb=sm.convert('RGB').resize((w,h),Image.BOX); al=sm.split()[3].resize((w,h),Image.BOX).point(lambda v:255 if v>120 else 0)
    o=rgb.convert('RGBA'); o.putalpha(al)
    # Farbe nur aus gemitteltem RGB über opaken Pixeln: premultiply-Korrektur
    A=np.asarray(big).astype(float); al4=A[...,3:4]/255
    pm=(A[...,:3]*al4).reshape(h,UP,w,UP,3).mean((1,3)); aa=al4.reshape(h,UP,w,UP,1).mean((1,3))
    col=np.where(aa>0, pm/np.maximum(aa,1e-6),0)
    res=np.zeros((h,w,4),np.uint8); res[...,:3]=np.clip(col,0,255); res[...,3]=np.where(aa[...,0]>0.47,255,0)
    return Image.fromarray(res,'RGBA')

def side_cycle(fr, origs=None):
    a=np.asarray(fr); m=a[...,3]>0; ys=np.where(m.any(1))[0]; top,bot=ys[0],ys[-1]; H=bot-top+1
    tor=m[top+int(H*.3):top+int(H*.5)]; xs=np.where(tor.any(0))[0]; cx=(xs[0]+xs[-1])/2
    # Schritt: unterste Zeile von unten, ab der es nur noch einen Lauf gibt (Schritt/Saum)
    piv=None
    for y in range(bot-2, top+int(H*.4), -1):
        rr=[r for r in runs(m[y]) if r[1]-r[0]>=1]
        if len(rr)<=1: piv=y; break
    if piv is None: piv=top+int(H*.55)
    cut=max(piv, top+int(H*.50)); cut=min(cut, top+int(H*.85)); piv=cut
    # Fuß-Positionen
    fb=m[bot-max(2,int(H*.05)):bot+1]; fx=np.where(fb.any(0))[0]
    # vorderes/hinteres Bein: rechts/links von cx (Sprite blickt nach rechts)
    feetR=[x for x in fx if x>cx]; feetL=[x for x in fx if x<cx]
    if not feetR or not feetL: return None
    fR=np.mean(feetR); fL=np.mean(feetL)
    L=bot-piv
    th_f=math.atan2(fR-cx, L); th_b=math.atan2(fL-cx, L)
    th0=(abs(th_f)+abs(th_b))/2
    w,h=fr.size
    upper=a.copy(); upper[cut+1:,:,3]=0
    legF=a.copy(); legF[:cut-1,:,3]=0
    legB=a.copy(); legB[:cut-1,:,3]=0
    # Trennlinie pro Zeile: von unten nach oben der Lücke zwischen den Beinen folgen
    bnd=np.full(h, int(round(cx)))
    last=None
    for y in range(bot, cut-2, -1):
        rr=runs(m[y])
        if len(rr)>=2:
            # größte Lücke
            gaps=[(rr[i+1][0]-rr[i][1], (rr[i][1]+rr[i+1][0])//2) for i in range(len(rr)-1)]
            b_=max(gaps)[1]; last=b_
        elif last is not None: b_=last
        else: b_=int(round(cx))
        bnd[y]=b_
    for y in range(max(0,cut-2), h):
        legF[y,:bnd[y],3]=0; legB[y,bnd[y]:,3]=0
    from scipy import ndimage
    for Lr in (legF,legB):
        mm=Lr[...,3]>0; lab,nn=ndimage.label(mm)
        if nn>1:
            sz=ndimage.sum(mm,lab,range(1,nn+1)); keep=[i+1 for i,v in enumerate(sz) if v>=sz.max()*0.35]
            Lr[...,3]=np.where(np.isin(lab,keep),Lr[...,3],0)
    # Saum der Jacke unter dem Schnitt, der nicht zum Bein gehört: Zeilen direkt unter dem Schnitt im Oberteil behalten
    UPS=None
    if origs:
        UPS=[]
        for f in origs:
            fa=np.asarray(f).copy(); fm=fa[...,3]>0
            t2=np.where(fm.any(1))[0]; t2=t2[0] if len(t2) else top
            tm=fm[t2+int(H*.3):t2+int(H*.5)]; xx=np.where(tm.any(0))[0]; ck=(xx[0]+xx[-1])/2 if len(xx) else cx
            dx=int(round(cx-ck)); fa[cut+1:,:,3]=0
            sh=np.zeros_like(fa)
            if dx>=0: sh[:,dx:]=fa[:,:w-dx]
            else: sh[:,:w+dx]=fa[:,-dx:]
            UPS.append(sh)
    def shear(L_, d_tan, lift):
        o=np.zeros_like(L_)
        knee=cut+int((bot-cut)*0.45)
        for y in range(h):
            if not L_[y,:,3].any(): continue
            sh=int(round((y-piv)*d_tan)) if y>=piv else 0
            ly=y
            if lift and y>=knee: ly=y-int(round(lift*(y-knee)/max(1,bot-knee)))
            row=L_[y]; xs=np.arange(w); nx=xs+sh; ok=(nx>=0)&(nx<w)&(row[:,3]>0)
            o[ly,nx[ok]]=row[ok]
        return o
    FH_=max(3,int(H*0.075))
    def flat(L_):
        o=L_.copy(); y0=bot-FH_
        for x in range(w):
            col=o[y0:bot+1,x]; op=np.where(col[:,3]>0)[0]
            if not len(op): continue
            low=y0+op[-1]
            if low>=bot: continue
            # nur Spalten, deren Pixel überwiegend im Fußbereich liegen (Spitze/Ferse), nicht das Schienbein
            above=o[max(0,y0-3):y0,x,3]>0
            d=bot-low
            if above.any() and d>FH_//2: d=FH_//2
            seg=o[y0:bot+1-d,x].copy(); o[y0:bot+1,x]=0; o[y0+d:bot+1,x]=seg
            if d>0 and above.any(): o[y0:y0+d,x]=o[y0-1,x]
        return o
    out=[]
    for k in range(8):
        ph=2*math.pi*k/8
        af=th0*0.9*math.cos(ph); ab=-th0*0.9*math.cos(ph)
        lf=shear(legF, math.tan(af)-math.tan(th_f), round(max(0,-math.sin(ph))*H*0.035))
        lb=shear(legB, math.tan(ab)-math.tan(th_b), round(max(0,math.sin(ph))*H*0.035))
        bob=-round((1-abs(math.cos(ph)))*max(1,H*0.012))
        c=np.zeros_like(a)
        first,second=(lb,lf) if math.cos(ph)>=0 else (lf,lb)
        for L_ in (first,second):
            L_=flat(L_) if not (L_ is lf and math.sin(ph)<-0.3) and not (L_ is lb and math.sin(ph)>0.3) else L_
            c=np.where(L_[...,3:4]>0,L_,c)
        up=UPS[k] if UPS else upper
        upb=np.zeros_like(up)
        if bob<0: upb[:bob]=up[-bob:]
        else: upb=up
        c=np.where(upb[...,3:4]>0,upb,c)
        out.append(Image.fromarray(c.astype(np.uint8),'RGBA'))
    # Stehbild: Beine senkrecht, Oberkörper aufgerichtet
    lf=flat(shear(legF,-math.tan(th_f)+0.10,0)); lb=flat(shear(legB,-math.tan(th_b)-0.10,0))
    c=np.zeros_like(a)
    for L_ in (lb,lf): c=np.where(L_[...,3:4]>0,L_,c)
    hm=m[top:top+int(H*.12)]; hx=np.where(hm.any(0))[0]; headc=(hx[0]+hx[-1])/2
    lean=(headc-cx)/max(1,(piv-top))
    us=np.zeros_like(upper)
    for y in range(h):
        if not upper[y,:,3].any(): continue
        sh=-int(round((piv-y)*lean*1.0)) if y<piv else 0
        row=upper[y]; xs=np.arange(w); nx=xs+sh; ok=(nx>=0)&(nx<w)&(row[:,3]>0); us[y,nx[ok]]=row[ok]
    c=np.where(us[...,3:4]>0,us,c)
    stand=Image.fromarray(c.astype(np.uint8),'RGBA')
    return out, stand

