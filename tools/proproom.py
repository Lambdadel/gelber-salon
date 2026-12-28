# Baut Möbel-Ebenen für einen Raum: python3 proproom.py spec.json
# spec: {room, scale:[y0,s0,y1,s1], props:[{id, src, x, base, h_m, foot_d(px), flip}]}
import sys, json, subprocess, numpy as np
from PIL import Image
S=json.load(open(sys.argv[1])); y0,s0,y1,s1=S['scale']
def sc(y): t=max(0,min(1,(y-y0)/(y1-y0))); return s0+(s1-s0)*t
GF='/home/claude/gelber-salon/adventure/gfx/'
out=[]
for p in S['props']:
    k=p['src']+'.k.png'
    subprocess.run(['python3','/home/claude/stil/'+p.get('key','keyprev')+'.py',p['src'],k],capture_output=True)
    im=Image.open(k).convert('RGBA'); im=im.crop(im.getbbox())
    if p.get('flip'): im=im.transpose(Image.FLIP_LEFT_RIGHT)
    H=round(p['h_m']*76*sc(p['base'])/1.75); W=round(im.width*H/im.height)
    im=im.resize((W,H),Image.LANCZOS)
    a=np.array(im); al=a[...,3]; a[...,3]=np.where(al>110,255,0); im=Image.fromarray(a)
    rgb=im.convert('RGB').quantize(colors=48,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert('RGB')
    q=Image.merge('RGBA',(*rgb.split(),im.split()[3]))
    name=f"pl_{S['room']}_{p['id']}"; q.save(GF+name+'.png')
    x=round(p['x']-W/2); y=p['base']-H
    fd=p.get('foot_d',8); fw=p.get('foot_w',1.0)
    foot=[round(p['x']-W*fw/2),p['base']-fd,round(p['x']+W*fw/2),p['base']] if fd>0 else None
    out.append(dict(id=p['id'],img=name,x=x,y=y,base=p['base'],foot=foot,rect=[x,y,x+W,p['base']]))
    print(name,W,H,x,y)
json.dump(out,open(sys.argv[1].replace('.json','.out.json'),'w'))
