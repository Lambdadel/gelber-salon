"""Halbmasken aus eigener Canva-Zeichnung je Figur (Seite und vorn): blatt2.jpg wurde auf die Köpfe der fünf Figuren gemalt.
   Schritt 1 (--blatt): Maske samt Goldrand, Auge und Band freistellen, Lage zum Kopf messen. Schritt 2: in alle Bilder der Figuren einsetzen (Lagesuche aus masken.py)."""
import numpy as np,os,sys,json,cv2
from PIL import Image
from scipy import ndimage as nd
import masken as M
MD=M.MD; N=['hale','marchand','morrow','albers','ashby']
BOX=dict(hale=((136,45,206,135),(144,522,260,606),(55,85,140,106)),marchand=((498,62,566,145),(465,540,575,606),(395,98,508,125)),morrow=((830,70,890,145),(828,540,934,606),(745,100,838,118)),albers=((1208,42,1266,120),(1144,522,1252,606),(1128,80,1214,98)),ashby=((1510,58,1572,138),(1506,538,1616,604),(1413,93,1518,112)))
if '--blatt' in sys.argv:
    im=np.array(Image.open(sys.argv[1]).convert('RGB').resize((3400,1716),Image.LANCZOS)).astype(float); R={}
    for j,n in enumerate(N):
        s=Image.open(f'{M.G}spr_{n}@100.png').convert('RGBA'); w=s.width//25
        for k,(f,art) in enumerate(((8,'s'),(10,'f'))):
            c=s.crop((f*w,0,f*w+w,s.height)); b=c.getbbox(); hb=np.array(c)[b[1]:b[1]+29,:,3]>60; xs=np.where(hb.any(0))[0]   # Büste im Spielbild
            x0,x1=j*680,min(3400,j*680+680); y0,y1=(0,700) if k==0 else (920,1660); q=im[y0:y1,max(0,x0-10):x1]; bg=np.median(q[:,:12].reshape(-1,3),0) if j else np.array((95,110,100.)); d=np.abs(q-np.array((93,110,99.))).sum(2)>70
            L,a=nd.label(nd.binary_opening(d,iterations=3)); z=nd.sum(L>0,L,range(1,a+1)); o=nd.find_objects(L)[int(np.argmax(z))]; X0,X1,Y0=o[1].start+max(0,x0-10),o[1].stop+max(0,x0-10),o[0].start+y0; Y1=o[0].stop+y0
            # Kopfmitte statt Gesamtbreite: Nachbarfiguren berühren sich teils, deshalb Maßstab aus der Höhe
            k_y=(Y1-Y0)/29.; kopf=lambda A:np.where(A[2:12].any(0))[0]
            hs=kopf(hb); hg=nd.binary_opening(d,iterations=3)[Y0-y0+int(2*k_y):Y0-y0+int(12*k_y)]; hx=np.where(hg.mean(0)>.02)[0]+max(0,x0-10); k_x=(hx[-1]+1-hx[0])/(hs[-1]+1-hs[0])
            B=[2*v for v in BOX[n][k]]; p=im[B[1]:B[3],B[0]:B[2]]; iv=(p[...,0]>175)&(p[...,1]>160)&(p[...,2]>125)&(p[...,0]-p[...,2]<80)&(p[...,1]>p[...,0]*.85); iv=nd.binary_opening(iv,iterations=1)
            L,a=nd.label(nd.binary_dilation(iv,iterations=9)); z=nd.sum(iv,L,range(1,a+1)); g=(L==int(np.argmax(z))+1)&nd.binary_opening(iv,iterations=2); yy,xq=np.where(g)
            hu=cv2.convexHull(np.stack([xq,yy],1).astype('int32')); m=np.zeros(g.shape,'uint8'); cv2.fillPoly(m,[hu],1); m=(m>0)&(np.abs(p-np.array((93,110,99.))).sum(2)>60); m=nd.binary_opening(m,iterations=2); m=nd.binary_dilation(m,iterations=3)
            A=np.zeros(im.shape[:2]); A[B[1]:B[3],B[0]:B[2]][m]=255
            if k==0: V=[2*v for v in BOX[n][2]]; u=im[V[1]:V[3],V[0]:V[2]]; r=nd.binary_opening((u.max(2)<78),iterations=2); t=A[V[1]:V[3],V[0]:V[2]]; t[r&(t==0)]=254
            ys,xx=np.where(A>0); a0,a1,b0,b1=ys.min(),ys.max()+1,xx.min(),xx.max()+1; fx=hs[0]+(b0-hx[0])/k_x; fy=b[1]+(a0-Y0)/k_y; W=round((b1-b0)/k_x*12); H=round((a1-a0)/k_y*12)
            rgb=np.array(Image.fromarray(im[a0:a1,b0:b1].astype('uint8')).resize((W,H),Image.LANCZOS)); al=np.array(Image.fromarray(A[a0:a1,b0:b1].astype('uint8')).resize((W,H),Image.NEAREST)); Image.fromarray(np.dstack([rgb,al]),'RGBA').save(f'{MD}neu_{n}_{art}.png'); R[n+art]=[round(fx*12,1),round(fy*12,1)]; print(n,art,'Maßstab',round(k_x,1),round(k_y,1),'Lage',round(fx,1),round(fy,1),'Größe',round(W/12,1),round(H/12,1))
    json.dump(R,open(MD+'neu.json','w')); sys.argv.remove('--blatt')
LAGE=json.load(open(MD+'neu.json')); BILD={}
def mask(c,L,side,n,dx,dy):
    art='s' if side else 'f'; B=BILD.setdefault((n,art),np.array(Image.open(f'{MD}neu_{n}_{art}.png')).astype(float)); X0,Y0=LAGE[n+art]; k=L/100; f=12/k; q=c.load(); g=f*f; ks=np.array(c)[...,3]>60; P0=[]
    for y in range(int(Y0/f)-1,int((Y0+B.shape[0])/f)+2):
        for x in range(int(X0/f)-1,int((X0+B.shape[1])/f)+2):
            b=B[max(0,round(y*f-Y0)):max(0,round((y+1)*f-Y0)),max(0,round(x*f-X0)):max(0,round((x+1)*f-X0))]; X,Y=x+dx,y+dy
            if not b.size or not(0<=X<c.width and 0<=Y<c.height): continue
            m=b[...,3]==255; r=b[...,3]==254
            if m.sum()>.5*g: P=b[m][:,:3]; dk=P.max(1)<105; P0.append((X,Y,P,dk.mean()))
            elif r.sum()>.3*g and ks[Y,X]: p=q[X,Y]; q[X,Y]=tuple(int(.25*z+.75*w) for z,w in zip(p,(34,30,38)))+(255,)
    if not P0: return c
    xs=[p[0] for p in P0]; mi=(min(xs)+max(xs))/2; D={(X,Y):d for X,Y,P,d in P0}; A=set()
    for S in ([D] if side else [{k:v for k,v in D.items() if k[0]<mi},{k:v for k,v in D.items() if k[0]>mi}]):
        if not S: continue
        best=max(S,key=S.get)
        if S[best]>.06: A.add(best); A|={k for k,v in S.items() if v>(.42 if side else .5)}
    M0={(X,Y) for X,Y,_,_ in P0}
    if L>=44 and not side:   # vorn: zwei getrennte Augen gleicher Höhe und Breite, Steg in der Mitte und Rand außen bleiben hell
        W=max(xs)-min(xs)+1; ya=sorted(Y for X,Y in A); yb=ya[len(ya)//2] if ya else min(Y for X,Y in M0)+2; br=1 if W<9 else 2; a0=min(xs)+1; A={(X,Y) for X in list(range(a0,a0+br))+list(range(max(xs)-br,max(xs))) for Y in ([yb] if L<90 else [yb,yb+1])}&M0
    if L>=44 and side and A:   # Seite: ein Auge, höchstens zwei Punkte
        k=sorted(A,key=lambda t:-D.get(t,0)); X,Y=k[0]; A={(X,Y)}|({(X,Y+1)}&M0 if L>=70 else set())
    for X,Y,P,d in P0:
        h=P[P.max(1)>=105]; h=h if len(h) else P; l=h.mean()
        if (X,Y) in A: v=np.array((38,28,34.))
        else:
            w=min(244,max(150,(l-196)*1.35+226)); v=np.array((w,w*.975,w*.915))
            if (X,Y-1) not in M0 and L>=60: v=v*.9*np.array((1,.95,.8))   # Goldrand oben
        q[X,Y]=tuple(int(z) for z in v)+(255,)
    for X,Y in M0:   # Schlagschatten unter der Maske
        if (X,Y+1) not in M0 and 0<=Y+1<c.height and ks[Y+1,X] and L>=40: p=q[X,Y+1]; q[X,Y+1]=tuple(int(z*.68) for z in p[:3])+(p[3],)
    return c
M.mask=mask
if __name__=='__main__':
    for n in ([a for a in sys.argv[1:] if a in N] or []):
        for L in ([76] if "--kurz" in sys.argv else M.LV):
            M.sheet(n,'',25,[(i,'s') for i in range(10)]+[(10,'f'),(11,'f')]+[(i,'f') for i in range(13,19)],L); M.sheet(n,'_act',6,[(0,'s'),(1,'s'),(2,'f'),(3,'f')],L); M.sheet(n,'_act2',6,[(0,'s'),(1,'s'),(4,'f'),(5,'f')],L)
            if n=='albers':
                w=Image.open(f'{M.G}spr_albers_L@{L}.png'); b=Image.open(f'{M.G}spr_albers@{L}.png');cnt=round(w.width/(b.width/25)); M.sheet(n,'_L',cnt,[(i,'s') for i in range(min(cnt,10))],L,True); M.sheet(n,'_actL',2,[(0,'s'),(1,'s')],L,True); M.sheet(n,'_act2L',2,[(0,'s'),(1,'s')],L,True)
