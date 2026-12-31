import json,re,sys,time
# python3 build.py <src.html> <cockpit-index.html> <sheets.json> <ziel>
src,cock,sheets,out=sys.argv[1:]
c=open(cock).read()
def blk(a,b):
    i=c.index(a);j=c.index(b,i)+len(b);return c[i:j]
data=blk('const H = {','\n};')+'\nObject.values(H).forEach(h=>{ if(!h.img) h.img="p"+h.p; });\n'+blk('const NSC={','\n};')+'\n'+blk('const AUDIO={','\n};')+'\nconst SHEETS='+json.dumps(json.load(open(sheets)),ensure_ascii=False)+';'
open(out,'w').write(open(src).read().replace('/*__DATA__*/',data).replace('__BUILD__',str(int(time.time()))))
