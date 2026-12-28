import glob,re
p='/home/claude/gelber-salon/adventure/index.html'; h=open(p).read()
js=open('/home/claude/stil/rooms_layer.js').read()+''.join(open(f).read() for f in sorted(glob.glob('/home/claude/gelber-salon/tools/rooms/*.js')))
L=h.index('/* ================= Räume mit Möbel-Ebenen'); b=h.index('/*ROOMS_LAYER_END*/')
h=h[:L]+open('/home/claude/stil/layer.js').read()+'\n/*ROOMS_LAYER_START*/\n'+js+h[b:]
h=re.sub(r'const GFXV="[^"]*"','const GFXV="'+__import__('time').strftime('%Y%m%d%H%M')+'"',h)
open(p,'w').write(h); print('injected')
