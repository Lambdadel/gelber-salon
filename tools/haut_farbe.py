"""Blasse Haut und Haare in Sonderhaltungen an die Grundfigur angleichen (nur Umfärben).  haut_farbe.py"""
import glob,re,numpy as np
from PIL import Image
G='adventure/gfx/'
def rgba(p): return np.array(Image.open(p).convert('RGBA')).astype(float)
def lum(q): return q@np.array([.3,.59,.11])
def kasten(f,a,b,c,d):      # Anteil an der Figur: Zeilen a..b, Spalten c..d
    m=f[...,3]>128; y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]; H=(np.arange(f.shape[0])-y[0])[:,None]/(y[-1]-y[0]); X=(np.arange(f.shape[1])-x[0])[None]/(x[-1]-x[0]); return m&(H>=a)&(H<b)&(X>=c)&(X<d)
def farbe(f,w,ziel,staerke=1):      # Farbton und Sättigung des Ziels, Helligkeit bleibt zum größten Teil
    q=f[w][:,:3]
    if not len(q): return
    l=lum(q); ml=np.median(l); zl=lum(np.array(ziel)); n=np.minimum(l*np.clip(zl/ml,.9,1.08),205)[:,None]*np.array(ziel)/zl; f[w,:3]=np.clip(q*(1-staerke)+n*staerke,0,255)
def haut(f): q=f[...,:3]; r,g,b=q[...,0],q[...,1],q[...,2]; return (f[...,3]>128)&(r>g+6)&(g>=b-6)&(lum(q)>78)
def sicher(p,f): Image.fromarray(f.round().astype('uint8'),'RGBA').save(p)
for L in sorted({int(re.search(r'@(\d+)',p)[1]) for p in glob.glob(G+'spr_morrow_kampf@*.png')}):
    P=lambda n:f'{G}spr_{n}@{L}.png'
    f=rgba(P('morrow_schrauben')); w=haut(f)&kasten(f,0,.22,.3,1); farbe(f,w,(214,150,112)); sicher(P('morrow_schrauben'),f)
    f=rgba(P('morrow_kampf')); w=haut(f)&(kasten(f,0,.22,.3,.75)|kasten(f,.15,.4,.84,1.01)); farbe(f,w,(214,150,112)); sicher(P('morrow_kampf'),f)
    f=rgba(P('albers_verband')); k=kasten(f,0,.2,0,1); q=f[...,:3]; m=f[...,3]>128; x=np.where(k.any(0))[0]; X=np.arange(f.shape[1])[None]; y=np.where(m.any(1))[0]; Y=(np.arange(f.shape[0])-y[0])[:,None]/(y[-1]-y[0])
    t=(X-x[0])/(x[-1]-x[0]); warm=q[...,0]>q[...,2]+8; haar=k&warm&((t<.42)|(Y<.055)); gs=haut(f)&~haar; farbe(f,haar,(196,158,88)); farbe(f,gs,(222,160,128)); sicher(P('albers_verband'),f)
    f=rgba(P('ashby_zeichnen')); w=haut(f)&kasten(f,.06,.14,.28,.6)&(lum(f[...,:3])>120); farbe(f,w,(224,160,126)); sicher(P('ashby_zeichnen'),f)
    f=rgba(P('hale_lesen')); w=haut(f)&kasten(f,.04,.15,.3,.7); farbe(f,w,(206,150,122),.8); sicher(P('hale_lesen'),f)
    f=rgba(P('hale_buch')); w=haut(f)&kasten(f,.04,.15,.3,.7); farbe(f,w,(206,150,122),.8); sicher(P('hale_buch'),f)
    f=rgba(P('price_lappen')); q=f[...,:3]; w=kasten(f,0,.062,0,1)&(q.max(2)-q.min(2)<60)&(q[...,0]<q[...,1]+14); l=lum(q); f[w,:3]=np.clip(l[w][:,None]*np.array([.6,1.18,.64])+np.array([0,14,2]),0,255); sicher(P('price_lappen'),f)
    # lose Punkte, schwebender Stiel an Oberles Koffer
    for n,gr in (('barlow_pfeife',9),):
        f=rgba(P(n)); from scipy import ndimage as nd; l,c=nd.label(f[...,3]>128,np.ones((3,3))); s=nd.sum(f[...,3]>128,l,range(1,c+1)); f[np.isin(l,[i+1 for i,v in enumerate(s) if v<=gr])]=0; sicher(P(n),f)
