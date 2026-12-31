from PIL import Image
import numpy as np
from scipy import ndimage
R='/home/user/gelber-salon/adventure/gfx/'
D='/tmp/claude-tool-results/013879cf-47fa-53d6-9e8e-86b25a9c553b/mcp-Canva-blob-'
import sys,json
J=json.loads(sys.argv[1]); OUT=sys.argv[2]
sheet=[]
for f,out,H in J:
    im0=Image.open(D+f+'.png'); print(im0.mode); A0=np.asarray(im0.convert('RGBA'))[...,3]/255.0; im=im0.convert('RGB'); a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    corner=a[2:6,2:6].mean((0,1))
    if A0.min()<0.5:
        alpha=A0.copy()
    elif corner.min()>200: # weiss
        near=(a.min(2)>215)
        lab,n=ndimage.label(near); edge=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]); edge.discard(0)
        bgm=np.isin(lab,list(edge)); alpha=1-bgm.astype(float)
    else:
        mx=np.maximum(r,b); bg=(g>mx*1.10+6)&(g>150)&(mx<150)
        alpha=1-bg.astype(float)
        fgm=alpha>0.5; inner=ndimage.binary_erosion(fgm,iterations=2); band=fgm&~inner
        sat=(g-mx)/np.maximum(g,1); spill=fgm&((band&(sat>0.16)&(g>70))|((sat>0.38)&(g>110))); ok=fgm&~spill
        idx=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True)
        a2=a[idx[0],idx[1]]; a=np.where(spill[...,None],a2*0.9,a); r,g,b=a[...,0],a[...,1],a[...,2]
    m=alpha>0.5; lab,n=ndimage.label(m)
    if n>1:
        sz=ndimage.sum(m,lab,range(1,n+1)); keep=[i+1 for i,s in enumerate(sz) if s>=max(12,sz.max()*0.004)]; m2=np.isin(lab,keep); alpha=alpha*m2
    ys,xs=np.where(alpha>0.5); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    rgba=np.dstack([a*alpha[...,None],alpha*255])[y0:y1,x0:x1]
    W=max(1,round((x1-x0)*H/(y1-y0)))
    pm=Image.fromarray(rgba.astype('uint8'),'RGBA').resize((W,H),Image.LANCZOS)
    p=np.asarray(pm).astype(float); al=p[...,3:4]/255
    rgb=np.where(al>0,p[...,:3]/np.maximum(al,1e-3),0).clip(0,255); hard=(al[...,0]>0.5)
    o=Image.fromarray(np.dstack([rgb*hard[...,None],hard*255]).astype('uint8'),'RGBA'); o.save(R+out+'.png'); print(out,W,H,(x1-x0),(y1-y0)); sheet.append(o)
S=Image.new('RGBA',(sum(s.width+8 for s in sheet),max(s.height for s in sheet)+6),(90,60,110,255)); x=4
for s in sheet: S.alpha_composite(s,(x,S.height-2-s.height)); x+=s.width+8
S2=Image.new('RGBA',S.size,(215,210,200,255)); x=4
for s in sheet: S2.alpha_composite(s,(x,S.height-2-s.height)); x+=s.width+8
B=Image.new('RGBA',(S.width,S.height*2)); B.paste(S,(0,0)); B.paste(S2,(0,S.height)); B.resize((B.width*3,B.height*3),Image.NEAREST).save(OUT)
