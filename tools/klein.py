# Verkleinert Canva-Ausschnitte sauber (flächengemittelt, harte Kante): klein.py <quelle> <ziel> <faktor|xHOEHE>
import sys
from PIL import Image
import numpy as np
def klein(q,z,f):
  i=Image.open(q).convert('RGBA');h=int(f[1:]) if str(f)[0]=='x' else max(1,round(i.height*float(f)));w=max(1,round(i.width*h/i.height))
  a=np.asarray(i).astype('float32').copy();a[...,:3]*=a[...,3:]/255;r=Image.BOX if h<i.height*.75 else Image.LANCZOS
  o=np.stack([np.asarray(Image.fromarray(a[...,k]).resize((w,h),r)) for k in range(4)],-1);al=np.clip(o[...,3:],1,255);o[...,:3]=np.clip(o[...,:3]*255/al,0,255);o[...,3]=np.where(o[...,3]>105,255,0);Image.fromarray(o.astype('uint8')).save(z);return w,h
if __name__=='__main__': print(klein(*sys.argv[1:4]))
