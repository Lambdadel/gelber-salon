import json,re,sys,time
# python3 build.py <src.html> <cockpit-index.html> <sheets.json> <ziel>
src,cock,sheets,out=sys.argv[1:]
c=open(cock).read()
def blk(a,b):
    i=c.index(a);j=c.index(b,i)+len(b);return c[i:j]
data=blk('const H = {','\n};')+'\nObject.values(H).forEach(h=>{ if(!h.img) h.img="p"+h.p; });\n'+blk('const NSC={','\n};')+'\n'+blk('const AUDIO={','\n};')+'\nconst SHEETS='+json.dumps(json.load(open(sheets)),ensure_ascii=False)+';'
# Band 2: Handouts, Figuren und Karten
import os
OR=json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'../band2/orte.json')))
b2=json.loads(re.search(r'^const B2=(.*);$',c,re.M).group(1).replace('<\\/','</'))
T=dict(H=b2['H'],NSC=b2['NSC'],K=[])
for o in OR.values():
    W,Hh=o['masse']; q=lambda r:[round(r[0]/W,3),round(r[1]/Hh,3),round(r[2]/W,3),round(r[3]/Hh,3)]
    k=o['karte']; T['K'].append(dict(k=k,t=o['t'],r=[[n,[q(x) for x in R]] for n,R in o['raeume']],o=[q(x)+[x[4]] for x in o['objekte']],e=[[round(x/W,3),round(y/Hh,3),n] for x,y,n in o['eingang']],l=[q(g)+[g[4] or k,round(g[5]/W,3),round(g[6]/Hh,3),g[7]] for g in o['gaenge']]))
data+='\nconst B2='+json.dumps(T,ensure_ascii=False)+';\nObject.assign(H,B2.H); Object.assign(NSC,B2.NSC);'
open(out,'w').write(open(src).read().replace('/*__DATA__*/',data).replace('__BUILD__',str(int(time.time()))))
