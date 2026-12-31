import json,re,os
from PIL import Image,ImageDraw,ImageFont
R='./';RM=json.load(open('tools/cockpit/raeume.json'))
PT=json.load(open('tools/cockpit/punkte.json'))
out=[]
def base(k): return k[2:].replace('_Spieler','')
for k,rooms in RM.items():
    b=base(k); rooms=[['Seineufer' if n=='Seeufer' else n,q] for n,q in rooms]; im=Image.open(R+f'img/{b}_Einrichtung.jpg').convert('RGB')
    if im.width>2000: im=im.resize((2000,round(im.height*2000/im.width)),Image.LANCZOS)
    W,H=im.size; fs=max(17,round(W/82)); f=ImageFont.truetype(R+'fonts/cinzel-latin-700-normal.ttf',fs)
    ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); used=[]; pts=[]; r=fs*.72; f2=ImageFont.truetype(R+'fonts/eb-garamond-latin-700-normal.ttf',round(fs*1.05))
    for i,o in enumerate(PT[b]):
        px=min(max((o[0]+o[2])/2*W,r+2),W-r-2); py=min(max((o[1]+o[3])/2*H,r+2),H-r-2); pts.append((px,py)); used.append((px-r,py-r,px+r,py+r))
    for name,rects in rooms:
        x0,y0,x1,y1=max(rects,key=lambda r:(r[2]-r[0])*(r[3]-r[1]))
        rw=(x1-x0)*W; words=name.split(' '); lines=[name]
        if d.textlength(name,font=f)>rw*0.95 and len(words)>1:
            best=min(range(1,len(words)),key=lambda i:max(d.textlength(' '.join(words[:i]),font=f),d.textlength(' '.join(words[i:]),font=f)))
            lines=[' '.join(words[:best]),' '.join(words[best:])]
        w=max(d.textlength(t,font=f) for t in lines)+fs*.9; h=len(lines)*fs*1.2+fs*.5
        cx=(x0+x1)/2*W; cy=y0*H+(y1-y0)*H*.24
        X=min(max(cx-w/2,2),W-w-2)
        best=None
        for dx,dy in sorted([(a,c) for a in (0,-.15,.15,-.3,.3) for c in (0,.1,.2,.3,.4,.5,.6,-.1,-.2)],key=lambda t:abs(t[0])*1.5+abs(t[1])):
            X=min(max(cx-w/2+dx*(x1-x0)*W,2),W-w-2); Y=min(max(cy-h/2+dy*(y1-y0)*H,2),H-h-2); box=(X,Y,X+w,Y+h)
            if not any(box[0]<u[2] and box[2]>u[0] and box[1]<u[3] and box[3]>u[1] for u in used): best=box;break
        if not best: best=box; print('Überlappung',b,name)
        used.append(best); d.rounded_rectangle(best,fs*.3,fill=(15,12,8,205),outline=(201,161,59,255),width=max(1,fs//12))
        for i,t in enumerate(lines): d.text(((best[0]+best[2])/2,best[1]+fs*.25+fs*1.2*(i+.5)),t,font=f,fill=(243,226,170,255),anchor='mm')
    for i,(px,py) in enumerate(pts):
        d.ellipse((px-r,py-r,px+r,py+r),fill=(201,161,59,255),outline=(20,16,10,255),width=max(2,fs//9)); d.text((px,py),str(i+1),font=f2,fill=(20,16,10,255),anchor='mm')
    im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'); im.save(R+f'img/{b}_Beschriftet.jpg',quality=82,optimize=True); out.append((b,os.path.getsize(R+f'img/{b}_Beschriftet.jpg')))
print(sum(x[1] for x in out)/1e6,'MB',len(out))
