from PIL import Image
import numpy as np
from scipy import ndimage as nd
R='/home/user/gelber-salon/adventure/gfx/'; L='/tmp/w/lauf/'; D='/tmp/claude-tool-results/013879cf-47fa-53d6-9e8e-86b25a9c553b/'
def unpm(o,hardthr=None):
    o=o.astype(float); A=o[...,3:]/255; rgb=np.where(A>0,o[...,:3]/np.maximum(A,1e-3),0).clip(0,255)
    if hardthr is not None: h=(A[...,0]>hardthr); return np.dstack([rgb*h[...,None],h*255]).astype('uint8')
    return np.dstack([rgb,o[...,3]]).astype('uint8')
sheet=Image.new('RGB',(960,144*4),(0,0,0))
for i,n in enumerate(['1','2','4','5','6']):
    im=Image.open(L+'fxp%s.jpg'%n).convert('RGB'); im.thumbnail((1280,640)); a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    k=g-np.maximum(r,b); al=np.clip(1-(k-10)/90,0,1)
    # grosses zusammenhaengendes Gruen der Mitte sicher leer
    a[...,1]=np.minimum(g,np.maximum(r,b)+6)
    pm=np.dstack([a*al[...,None],al*255]).astype('uint8'); o=np.asarray(Image.fromarray(pm,'RGBA').resize((320,144),Image.LANCZOS))
    out=Image.fromarray(unpm(o),'RGBA'); out.save(R+'fx_panik%s.png'%n)
    al2=np.asarray(out)[...,3]; print(n,'mitte alpha',al2[40:104,90:230].mean().round(1),'rand',al2[:10].mean().round(1))
    for j,bgc in enumerate([(30,40,60),(220,220,200)]):
        bg=Image.new('RGBA',(320,144),bgc+(255,)); bg.alpha_composite(out); sheet.paste(bg.convert('RGB'),((i%3)*320,(i//3)*288+j*144))
sheet.save('fxsheet.png')
# Teilchenblaetter
def parts(src,out,mag=False,size=9):
    im=Image.open(D+src).convert('RGB'); a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    key=(np.minimum(r,b)-g) if mag else (g-np.maximum(r,b)); fg=key<40
    fg=nd.binary_opening(fg,iterations=1); Lb,kk=nd.label(nd.binary_dilation(fg,iterations=2)); ob=nd.find_objects(Lb); sz=nd.sum(fg,Lb,range(1,kk+1)); idx=[i for i in range(kk) if sz[i]>40]
    idx.sort(key=lambda i:ob[i][1].start); print(out,len(idx))
    sh=Image.new('RGBA',(size*len(idx),size),(0,0,0,0))
    for n,i in enumerate(idx):
        sl=ob[i]; m=(Lb[sl]==i+1)&fg[sl]; c=a[sl].copy()
        if mag: pass
        else: c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2])+6)
        c=np.dstack([c*m[...,None],m*255.0]); h,w=c.shape[:2]; s=(size-1)/max(w,h); W,H=max(2,round(w*s)),max(2,round(h*s))
        q=np.asarray(Image.fromarray(c.astype('uint8'),'RGBA').resize((W,H),Image.LANCZOS))
        sh.alpha_composite(Image.fromarray(unpm(q,0.45),'RGBA'),(n*size+(size-W)//2,(size-H)//2))
    sh.save(R+out+'.png'); big=Image.new('RGBA',(sh.width*8,size*16),(30,40,60,255)); big.paste(Image.new('RGBA',(sh.width*8,size*8),(220,220,200,255)),(0,size*8)); x=sh.resize((sh.width*8,size*8),0); big.alpha_composite(x); big.alpha_composite(x,(0,size*8)); big.save(out+'_x8.png')
parts('mcp-Canva-blob-1798722779782-8w75ka-370194ec.png','fx_scheine')
parts('mcp-Canva-blob-1798722779477-eti2fn-a8db2eb5.png','fx_tang',mag=True)
parts('mcp-Canva-blob-1798722780421-ayxdi1-3879fe2b.png','fx_zettel',size=10)
# Icons
for src,out in [('mcp-Canva-blob-1798722780494-alaxi5-2eed6fa9.png','it_traumtau'),('mcp-Canva-blob-1798722780131-ucw6cf-31ca0581.png','it_traumfeder')]:
    im=Image.open(D+src).convert('RGB'); a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    key=np.minimum(r,b)-g; alpha=np.clip(1-(key-25)/50,0,1)
    ys,xs=np.where(alpha>0.5); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    rgba=np.dstack([a*alpha[...,None],alpha*255])[y0:y1,x0:x1]
    sc=min(26/(x1-x0),18/(y1-y0)); W,H=max(1,round((x1-x0)*sc)),max(1,round((y1-y0)*sc))
    pm=np.asarray(Image.fromarray(rgba.astype('uint8'),'RGBA').resize((W,H),Image.LANCZOS))
    o=Image.fromarray(unpm(pm,0.5),'RGBA'); c=Image.new('RGBA',(30,20),(0,0,0,0)); c.alpha_composite(o,((30-W)//2,(20-H)//2)); c.save(R+out+'.png')
    bg=Image.new('RGBA',(240,160),(26,37,48,255)); bg.alpha_composite(c.resize((240,160),Image.NEAREST)); bg.save(out+'_x8.png')
S=Image.new('RGB',(960,480),(0,0,0)); y=0
for f in ['fx_scheine_x8.png','fx_tang_x8.png','fx_zettel_x8.png']:
    im=Image.open(f).convert('RGB'); im.thumbnail((700,110)); S.paste(im,(0,y)); y+=112
S.paste(Image.open('it_traumtau_x8.png').convert('RGB').resize((180,120)),(720,0)); S.paste(Image.open('it_traumfeder_x8.png').convert('RGB').resize((180,120)),(720,130)); S.save('klein.png')
