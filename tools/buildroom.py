# python3 buildroom.py spec.json  -> baut Hintergrund (optional), Möbel und JS-Block (tools/rooms/<room>.js)
import sys, json, subprocess, numpy as np
from PIL import Image
S=json.load(open(sys.argv[1])); R=S['room']
GF='/home/claude/gelber-salon/adventure/gfx/'
if 'bgsrc' in S:
    im=Image.open(S['bgsrc']).convert('RGB'); W=S['w']
    im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
    top=S.get('bgtop',0); im=im.crop((0,top,W,top+144)); im.save('/tmp/_bg.png')
    subprocess.run(['python3','/home/claude/adv/import_wide.py','/tmp/_bg.png',S['bg'],str(W),'96',str(S.get('br',1.12))],check=True)
spec=dict(room=R,scale=S['scale'],props=[p for p in S['props'] if 'src' in p])
json.dump(spec,open('/tmp/_pp.json','w'))
subprocess.run(['python3','/home/claude/gelber-salon/tools/proproom.py','/tmp/_pp.json'],check=True)
P={o['id']:o for o in json.load(open('/tmp/_pp.out.json'))}
props=[]
for p in S['props']:
    o=P[p['id']]; d=dict(id=o['id'],img=o['img'],x=o['x'],y=o['y'],base=o['base'],foot=o['foot'])
    props.append(d)
hot={}
for hid,h in S['hot'].items():
    h=dict(h)
    if isinstance(h.get('r'),str): h['r']=P[h['r']]['rect']
    if 'p' in h:
        r=P[h.pop('p')]['rect']; f=h.pop('sub'); w=r[2]-r[0]; hh=r[3]-r[1]
        h['r']=[round(r[0]+f[0]*w),round(r[1]+f[1]*hh),round(r[0]+f[2]*w),round(r[1]+f[3]*hh)]
    hot[hid]=h
cfg=dict(bg=S['bg'],w=S['w'],scale=S['scale'],walk=S['walk'],props=props,hot=hot,go=S.get('go',{}))
for k in ('actors','amb','ambOver'):
    if k in S: cfg[k]=S[k]
js=f'layerRoom("{R}",'+json.dumps(cfg,separators=(',',':'))+');\n'+S.get('extra','')+'\n'
open(f'/home/claude/gelber-salon/tools/rooms/{R}.js','w').write(js); print(js[:200])
