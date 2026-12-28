# Prüft umgebaute Räume: Größen (Höhe+Breite) vs. reale Maße, Möbel vor Türen, Möbel in der Wand, blockierte Türwege; macht Vergleichsbilder
import json, glob, os, sys, re, base64, io
from PIL import Image
from playwright.sync_api import sync_playwright
T='/home/claude/gelber-salon/tools/'; G='/home/claude/gelber-salon/adventure/gfx/'
D=json.load(open(T+'check/dims.json'))
rooms=sys.argv[1:] or [os.path.basename(f)[:-10] for f in sorted(glob.glob(T+'rooms/*.spec.json'))]
src={}
for r in rooms:
    S=json.load(open(T+f'rooms/{r}.spec.json'))
    for p in S.get('props',[]): src[(r,p['id'])]=os.path.basename(p['src'])[:-4]
DOOR=re.compile(r'Tür|Tor\b|Portal|Ausgang|Treppe|Stiege|Durchgang|Flur|Gang|Halle|Salon|Galerie|Küche|Hof|Straße|Zimmer|hinaus|zurück',re.I)
rep=[]; os.makedirs('/tmp/cmp',exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page()
    pg.goto('http://localhost:8765/adventure/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{ window.AUTO=setInterval(()=>{ if(sayResolve) sayResolve(); if(mode==='cine') endCine(); if(dlg) dlg.resolve(dlg.opts[0].k); },30); mode='play'; startGame('hale'); }"); pg.wait_for_timeout(2500)
    for r in rooms:
        pg.evaluate(f"async()=>{{ busy=false; await Promise.race([gotoRoom('{r}',ROOMS['{r}'].walk?[ROOMS['{r}'].walk[0][0]+20,ROOMS['{r}'].walk[0][1]-4]:[100,130],'front'),new Promise(q=>setTimeout(q,3000))]); busy=false; }}")
        info=pg.evaluate("""()=>{ const R=ROOMS[ST.room]; const W=R.walk.map(p=>p.slice());
          const top=x=>{ for(let y=0;y<144;y++) if(inPoly(x,y,W)) return y; return 999; };
          return {sp:(R.sprites||[]).filter(s=>s.layer).map(s=>({id:s.id,img:s.img,x:s.x,y:s.y,base:s.base,ch:76*roomScale(s.base),top:top(Math.round(s.x+ (IMG[s.img]&&IMG[s.img].width||0)/2))})),
            hot:R.hot.filter(h=>Array.isArray(h.r)&&typeof h.r[0]==='number').map(h=>({id:h.id,n:h.n||'',r:h.r,exit:!!h.exit,walk:h.walk||null})),
            blocks:(R.blocks||[]).map(q=>q.r) }; }""")
        for s in info['sp']:
            im=Image.open(G+s['img']+'.png').convert('RGBA'); bb=im.getbbox()
            if not bb: continue
            vx0,vy0,vx1,vy1=s['x']+bb[0],s['y']+bb[1],s['x']+bb[2],s['y']+bb[3]
            hm=(bb[3]-bb[1])/s['ch']*1.75; wm=(bb[2]-bb[0])/s['ch']*1.75
            k=src.get((r,s['id']),''); d=D.get(k)
            if d:
                if abs(hm/d[0]-1)>0.12: rep.append((r,s['id'],'GRÖSSE',f'Höhe {hm:.2f} m statt ~{d[0]} m ({(hm/d[0]-1)*100:+.0f} %)'))
                if abs(wm/d[1]-1)>0.25: rep.append((r,s['id'],'GRÖSSE',f'Breite {wm:.2f} m statt ~{d[1]} m ({(wm/d[1]-1)*100:+.0f} %)'))
            if s['base']<s['top']-2 and s['top']<999: rep.append((r,s['id'],'WAND',f'steht bei y={s["base"]:.0f}, Boden beginnt erst bei y={s["top"]}'))
            for h in info['hot']:
                if not (h['exit'] or DOOR.search(h['n'])) : continue
                x0,y0,x1,y1=h['r']; ox=max(0,min(x1,vx1)-max(x0,vx0)); oy=max(0,min(y1,vy1)-max(y0,vy0)); A=max(1,(x1-x0)*(y1-y0))
                if ox*oy/A>0.15 and s['base']>=y1-8: rep.append((r,s['id'],'TÜR',f'verdeckt {ox*oy/A*100:.0f} % von „{h["n"]}“'))
        for h in info['hot']:
            if not h['walk'] or not (h['exit'] or DOOR.search(h['n'])): continue
            wx,wy=h['walk']
            for q in info['blocks']:
                if q[0]<=wx<=q[2] and q[1]<=wy<=q[3]: rep.append((r,h['id'],'WEG',f'Laufziel von „{h["n"]}“ liegt in einem Möbel'))
        # Vergleichsbilder: Figur direkt neben jedem Möbel
        tiles=[]
        for s in info['sp']:
            im=Image.open(G+s['img']+'.png'); bb=im.getbbox()
            if not bb: continue
            fx=s['x']+bb[2]+7; fy=s['base']
            pg.evaluate(f"()=>{{ Object.keys(actors).forEach(k=>{{ if(k!=='me') delete actors[k]; }}); const m=actors.me; m.x={fx}; m.y={fy}; m.face='left'; m.walking=false; m.path=null; }}"); pg.wait_for_timeout(260)
            d=pg.evaluate("()=>scv.toDataURL()"); shot=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB')
            cx=int(s['x']+bb[2]/2+6); x0=max(0,min(shot.width-120,cx-60)); tiles.append(shot.crop((x0,0,x0+120,144)))
        if tiles:
            c=Image.new('RGB',(120*len(tiles),144)); [c.paste(t,(i*120,0)) for i,t in enumerate(tiles)]
            c.resize((c.width*2,288),Image.NEAREST).save(f'/tmp/cmp/{r}.png')
    b.close()
print(len(rep),'Auffälligkeiten')
for x in rep: print(' | '.join(x))
