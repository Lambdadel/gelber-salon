"""Baut die Module aus Band 2 in Cockpit und Spieltisch ein. Aufruf im Repo-Wurzelordner:
   python3 tools/band2/einbau.py <Ordner band-2-paris>
Liest Texte aus quelle/buch.html, Seiten aus dem PDF, Kartengeometrie aus tools/band2/orte.json.
Schreibt img/ und den Block zwischen /*B2-ANFANG*/ und /*B2-ENDE*/ in index.html. Danach tools/tisch/build.py starten."""
import sys,json,re,glob,subprocess,tempfile,os
from bs4 import BeautifulSoup
from PIL import Image,ImageFilter
import numpy as np
Q=sys.argv[1]; OR=json.load(open('tools/band2/orte.json')); B=Q+'/quelle/bilder/'
pdf=Q+'/Band2_Paris.pdf'
s=BeautifulSoup(open(Q+'/quelle/buch.html'),'html.parser')
for a in s.select('a.sv'): a.replace_with('')
def inh(e):
    h=''.join(str(x) for x in e.contents); h=re.sub(r'</?(span|a|i)\b[^>]*>','',h); h=h.replace('<br/>',' ').replace('\xa0',' '); return re.sub(r'\s+',' ',h).strip()
def zeilen(t): return [[inh(c) for c in r.find_all('td',recursive=False)] for r in t.select('tbody > tr')]
# ---- Seiten
tmp=tempfile.mkdtemp(); N=int(re.search(r'Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',pdf],text=True)).group(1))
txt={n:re.sub(r'\s+',' ',subprocess.check_output(['pdftotext','-f',str(n),'-l',str(n),pdf,'-'],text=True)).strip() for n in range(1,N+1)}
def bild(im,name,q=84): im.convert('RGB').save(f'img/{name}.jpg',quality=q,optimize=True,progressive=True)
subprocess.check_call(['pdftoppm','-r','130','-png',pdf,tmp+'/s']); S={int(re.search(r'-(\d+)\.png',f).group(1)):f for f in glob.glob(tmp+'/s-*.png')}
for f in glob.glob('img/b[0-9]*.jpg'): os.remove(f)
# ---- Module aus dem Buch lesen
out=dict(SCENES=[],MAPS={},H={},NSC={},FOES={},BLICK={},TEXTS={},SCNSC={})
h2=[h for h in s.find_all('h2')]
start={}
for k in [k for k in OR if 'zu' not in OR[k]]:
    h=s.find('h2',id=k); tit=h.contents[0].strip(); start[k]=next(n for n in txt if txt[n].upper().startswith(tit.upper()))
ho1=next(n for n in txt if txt[n].upper().startswith('HANDOUTS'))
grenzen=sorted(start.values())+[ho1]
seiten=set(range(2,min(start.values())))
def karte(k,o,pkt):
    W,H=o['masse']; pts=[re.sub(r'^<b>\d+</b>\s*','',x) for x in inh(pkt).split(' · ')]
    K=o['karte']; out['MAPS'][k]=dict(t=o['t'],sl=K+'_Beschriftet',sp=K+'_Nebel',hell=K+'_Einrichtung',tk=K,hint=o['hint'],pts=pts)
    # Karten
    hell=Image.open(B+o['bild']+'-spieler.jpeg').convert('RGB'); bild(Image.open(B+o['bild']+'.jpeg'),K+'_Beschriftet',84); bild(hell,K+'_Einrichtung',86)
    a=np.asarray(hell).astype(float); lum=a.mean(2,keepdims=True); rs=np.random.RandomState(7)
    n=np.asarray(Image.fromarray((rs.rand(9,16)*255).astype('uint8')).resize(hell.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))).astype(float)[...,None]/255
    b=(a*.25+lum*.75)*np.array([.36,.38,.44])*(.75+.35*n)+np.array([7,7,9])*n
    if 'verbergen' in o:   # nur dieser Ausschnitt bleibt in der Nebelfassung zu ahnen
        x0,y0,x1,y1=[round(v*hell.width/W) for v in o['verbergen']]; m=np.zeros(a.shape[:2],'uint8'); m[y0:y1,x0:x1]=255; m=np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(25))).astype(float)[...,None]/255; b=b*m+np.array([9,8,8])*(1-m)
    bild(Image.fromarray(np.clip(b,0,255).astype('uint8')),K+'_Nebel',82)
    mh=round(1000*H/W); M=np.zeros((mh,1000),'uint8')
    for _,R in o['raeume']:
        for x0,y0,x1,y1 in R: M[round(y0*1000/W):round(y1*1000/W),round(x0*1000/W):round(x1*1000/W)]=255
    for x0,y0,x1,y1 in o.get('mauern',[]): M[round(y0*1000/W):round(y1*1000/W),round(x0*1000/W):round(x1*1000/W)]=0
    Image.fromarray(M).save(f'img/{K}_Sicht.png',optimize=True)
for idx,(k,o) in enumerate(OR.items()):
    if 'zu' in o: continue
    h=s.find('h2',id=k); teil=[]
    for e in h.next_siblings:
        if getattr(e,'name',None) in('h1','h2'): break
        if getattr(e,'name',None): teil.append(e)
    W,H=o['masse']; nr=k.upper(); blick=[];orte=[];ab=[];vis=[];sta=[]
    for e in teil:
        c=e.get('class') or []
        if e.name=='table' and 'blick' in c: blick=zeilen(e)
        elif e.name=='table' and 'weg' in c: ab+=zeilen(e)
        elif e.name=='table':
            for z in zeilen(e):
                if len(z)==2: orte.append(z)
                elif len(z)==4: orte.append(['Kreuzung '+z[0],' · '.join(f'{l}: {x}' for l,x in zip(('Links','Mitte','Rechts'),z[1:]))+' <i>(fett = richtig)</i>'])
                else: orte.append([z[0],' · '.join(z[1:])])
        elif 'vor' in c:
            l=e.select_one('.lab').get_text(); vis.append(dict(t=l,lab=l,read='</p><p>'.join(inh(p) for p in e.find_all('p'))))
    for a,b in blick:
        if a.startswith('Stabil'): sta=[re.sub('<[^>]+>','',x).strip(' .') for x in b.split(' · ')]
    von=start[k]; bis=next(g for g in grenzen if g>von); pg=list(range(von,bis)); seiten|=set(pg)
    tit=h.contents[0].strip()
    out['SCENES'].append(dict(part='Band 2 · Orte in Paris' if idx==0 else '',id=k,n=nr,t=tit,s=o['sub'],pages=['b%d'%n for n in pg],maps=[a for a in OR if a==k or OR[a].get('zu')==k],ho=o['ho'],music=o['music'],sta=sta,vis=vis,b2=1))
    out['BLICK'][k]=dict(blick=blick,orte=orte,ab=ab)
    out['SCNSC'][k]=o['nsc']
    mk=[(k,o)]+[(a,b) for a,b in OR.items() if b.get('zu')==k]; kb=[p for e in teil if 'kb' in (e.get('class') or []) for p in e.select('.pkt')]; assert len(mk)==len(kb),k
    for (a,b),pk in zip(mk,kb): karte(a,b,pk)
# ---- Seitenbilder (gleicher Ausschnitt wie Anhang G)
for n in sorted(seiten):
    im=Image.open(S[n]); bild(im.crop((64,73,64+946,73+1408)),'b%d'%n,80); out['TEXTS']['b%d'%n]=txt[n]
out['INTRO']=['b%d'%n for n in range(2,min(start.values()))]
# ---- Figuren und Handouts als Ausschnitte
from playwright.sync_api import sync_playwright
def shot(loc,name):
    f=tmp+'/x.png'; loc.screenshot(path=f); bild(Image.open(f),name,88)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=b.new_page(viewport=dict(width=640,height=900),device_scale_factor=2)
    g.goto('file://'+os.path.abspath(Q+'/quelle/buch.html')); g.wait_for_timeout(1200)
    for i,e in enumerate(s.select('.npc')):
        k=re.search(r'bilder/(\w+)\.jpeg',str(e)).group(1); name=e.select_one('.name').get_text(); rolle=e.select_one('.rolle').get_text()
        out['NSC'][k]=dict(n=name,s=rolle)
        shot(g.locator('.npc').nth(i),'nsc_'+k); im=Image.open(B+k+'.jpeg'); im.thumbnail((900,1200)); bild(im,'face_'+k,86)
        w=e.get_text(' '); z=lambda r:re.search(r,w).group(1)
        out['FOES'][k]=dict(n=name,ge=int(z(r'GE (\d+)')),tp=int(z(r'Trefferpunkte (\d+)')),a=re.sub(r'\s+',' ',(re.search(r'Angriffe:\s*\d+ · (.*?) · Ausweichen',w) or [0,'Greift nicht an, wehrt sich nicht'])[1]),d='Ausweichen '+re.sub(r'\s+',' ',z(r'Ausweichen (\d+\s*%)'))+' · Statur '+z(r'Statur (-?\d+)'),x='Gegner nur im Notfall')
    HO=json.load(open('tools/band2/handouts.json'))
    for k,(t,sel,*css) in HO.items():
        if css: g.add_style_tag(content=css[0])
        shot(g.locator(sel).first,'hb_'+k.lower()); out['H'][k]=dict(t=t,img='hb_'+k.lower())
    b.close()
ex=json.load(open('tools/band2/extra.json'))
for k in ex: 
    if isinstance(ex[k],dict): out.setdefault(k,{}).update(ex[k])
js='/*B2-ANFANG*/\n// erzeugt von tools/band2/einbau.py – nicht von Hand ändern\nconst B2='+json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n'+open('tools/band2/block.js').read()+'/*B2-ENDE*/\n'
c=open('index.html').read()
if '/*B2-ANFANG*/' in c: c=re.sub(r'/\*B2-ANFANG\*/.*?/\*B2-ENDE\*/\n',lambda m:js,c,flags=re.S)
else: c=c.replace('const store = (()=>',js+'const store = (()=>',1)
open('index.html','w').write(c); print('Seiten',sorted(seiten),start,{k:len(v) for k,v in out.items()})
