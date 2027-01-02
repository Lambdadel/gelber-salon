"""Gleicht Kleiderton der Laufbilder an das Standbild derselben Richtung an (nur Umfärben).
python3 tools/farbe_gleich.py name ...  (alle Größen; Maskenfassungen getrennt angeben)"""
import sys,os,glob
import numpy as np
from PIL import Image
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adventure','gfx','')
if not os.path.isdir(G): G='/home/user/gelber-salon/adventure/gfx/'
def hsv(p):
    mx=p.max(-1); mn=p.min(-1); d=mx-mn; r,g,b=p[...,0],p[...,1],p[...,2]; D=np.maximum(d,1e-9)
    h=np.where(mx==r,((g-b)/D)%6,np.where(mx==g,(b-r)/D+2,(r-g)/D+4))/6
    return np.where(d<1e-9,0,h),d/np.maximum(mx,1e-9),mx
def wahl(a,k,sat=.3):
    h,s,v=hsv(a[...,:3]/255); d=np.abs(h-k); d=np.minimum(d,1-d)
    haut=(h>.02)&(h<.11)&(v>.55)
    return (a[...,3]>40)&(d<.06)&(s>sat)&(v>.05)&~haut
def NB(n): return 10 if n.endswith('_L') else 25
def faktoren(n):
    a=np.array(Image.open(G+f'spr_{n}@100.png').convert('RGBA')).astype(float); fw=round(a.shape[1]/NB(n)); out={}
    for idx,ref in ((range(0,10),8),) if n.endswith('_L') else ((range(0,10),8),([10,11,*range(13,19)],10),([12,*range(19,25)],12)):
        F=a[:,ref*fw:(ref+1)*fw]; h,s,v=hsv(F[...,:3]/255); w=(F[...,3]>40)&(s>.3)&(v>.08)&~((h>.02)&(h<.11)&(v>.55))
        if w.sum()<60: continue
        k=(np.histogram(h[w],36,(0,1),weights=s[w])[0].argmax()+.5)/36; t=np.median(F[wahl(F,k)][:,:3],axis=0)
        for i in idx:
            B=a[:,i*fw:(i+1)*fw]; q=wahl(B,k)
            if i==ref or q.sum()<40: continue
            m=np.median(B[q][:,:3],axis=0); g=t.mean()/m.mean()
            if .93<g<1.07: continue
            c=np.clip(t/np.maximum(m,4),g*.85,g*1.18); out[i]=(k,np.clip(c,.55,1.75))
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        Fk=faktoren(n); fs=glob.glob(G+f'spr_{n}@*.png')
        for f in fs:
            a=np.array(Image.open(f).convert('RGBA')).astype(float); fw=round(a.shape[1]/NB(n))
            for i,(k,c) in Fk.items():
                B=a[:,i*fw:(i+1)*fw]; q=wahl(B,k,.22); B[q,:3]=np.clip(B[q][:,:3]*c,0,255)
            Image.fromarray(a.round().astype('uint8'),'RGBA').save(f)
        print(n,len(fs),{i:round(float(c.mean()),2) for i,(k,c) in Fk.items()})
