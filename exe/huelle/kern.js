// Der Gelbe Salon – Startfenster mit Patcher. Das Spiel selbst ist die Browserversion (adventure/),
// mitgeliefert unter resources/game; neuere Dateien holt der Patcher von GitHub nach userData/patch.
const { app, BrowserWindow, ipcMain, protocol, net, shell, screen } = require('electron');
const path = require('path'), fs = require('fs'), crypto = require('crypto'), { pathToFileURL } = require('url');

// Aufgerufen von exe/main.js. Alles in diesem Ordner erneuert sich selbst (huellePatchen), main.js dagegen steckt fest in der EXE.
module.exports = (UMG) => {
const REPO = 'Lambdadel/gelber-salon', ZWEIG = 'main', ORDNER = ['adventure', 'audio'];
const API = 'https://api.github.com/repos/' + REPO, RAW = 'https://raw.githubusercontent.com/' + REPO + '/' + ZWEIG + '/';
const RES = UMG.RES;
const BASIS = path.join(RES, 'game');
let PATCH, STAND, standDatei, basisBaum = {}, start = null, spiel = null;

protocol.registerSchemesAsPrivileged([{ scheme: 'salon', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, corsEnabled: true } }]);
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');

const kennung = (b) => ORDNER.map(o => (b.sha && b.sha[o]) || '').join('-');
function ladeStand() {
  PATCH = path.join(app.getPath('userData'), 'patch'); standDatei = path.join(app.getPath('userData'), 'stand.json');
  try { basisBaum = JSON.parse(fs.readFileSync(path.join(RES, 'tree.json'), 'utf8')); } catch (_) { basisBaum = { sha: {}, dateien: {} }; }
  try { STAND = JSON.parse(fs.readFileSync(standDatei, 'utf8')); } catch (_) { STAND = null; }
  // Nach einer neuen EXE mit neuerem Grundstand: alte Patches verwerfen, der Patcher gleicht neu ab.
  if (!STAND || STAND.basis !== kennung(basisBaum)) { try { fs.rmSync(PATCH, { recursive: true, force: true }); } catch (_) {} STAND = { basis: kennung(basisBaum), sha: Object.assign({}, basisBaum.sha), dateien: {}, zeit: 0 }; }
}
const speichereStand = () => { try { fs.mkdirSync(path.dirname(standDatei), { recursive: true }); fs.writeFileSync(standDatei, JSON.stringify(STAND)); } catch (_) {} };
const sicher = (p) => { const n = path.posix.normalize('/' + p).slice(1); return n && !n.startsWith('..') && !path.isAbsolute(n) ? n : null; };
function ort(rel) { if (STAND.dateien[rel]) { const p = path.join(PATCH, rel); if (fs.existsSync(p)) return p; } return path.join(BASIS, rel); }
const blobSha = (buf) => crypto.createHash('sha1').update('blob ' + buf.length + '\0').update(buf).digest('hex');
// Einstellungen aus dem Startfenster und aus den Optionen im Spiel. musik/fx null = noch nie verstellt, dann gilt, was im Spiel eingestellt ist.
const E0 = { anzeige: 'voll', groesse: '1280x800', format: 'rahmen', musik: null, fx: null, tempo: 0, neues: 'auto' };
const ERLAUBT = { anzeige: ['voll', 'fenster'], groesse: ['960x600', '1280x800', '1600x1000', '1920x1200', 'max'], format: ['rahmen', 'schwarz', 'ganz', 'strecken'], tempo: [0, 5000, 2000, 1000, 500], neues: ['auto', 'aus'] };
let EIN = Object.assign({}, E0), einDatei;
const gueltig = (k, v) => (k === 'musik' || k === 'fx') ? v === null || (typeof v === 'number' && v >= 0 && v <= 1) : !!(ERLAUBT[k] && ERLAUBT[k].includes(v));
function ladeEin() { einDatei = path.join(app.getPath('userData'), 'einstellungen.json'); try { const d = JSON.parse(fs.readFileSync(einDatei, 'utf8')); for (const k in E0) if (k in d && gueltig(k, d[k])) EIN[k] = d[k]; } catch (_) {} }
function setzeEin(k, v) {
  if (!(k in E0) || !gueltig(k, v) || EIN[k] === v) return; EIN[k] = v;
  try { fs.mkdirSync(path.dirname(einDatei), { recursive: true }); fs.writeFileSync(einDatei, JSON.stringify(EIN)); } catch (_) {}
  if (spiel && !spiel.isDestroyed()) { if (k === 'anzeige' && spiel.isFullScreen() !== (v === 'voll')) spiel.setFullScreen(v === 'voll'); spiel.webContents.send('einst', EIN); }
  if (k === 'neues' && v === 'auto') suche();
}
function fensterMass() { const a = screen.getPrimaryDisplay().workAreaSize, [w, h] = (EIN.groesse === 'max' ? '1280x800' : EIN.groesse).split('x').map(Number), k = Math.min(1, a.width / w, (a.height - 40) / h); return { width: Math.round(w * k), height: Math.round(h * k) }; }
const melde = (o) => { if (start && !start.isDestroyed()) start.webContents.send('stand', o); };

async function holeJson(url) { const r = await net.fetch(url, { headers: { 'User-Agent': 'gelber-salon-patcher', 'Accept': 'application/vnd.github+json' } }); if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }

// Startfenster und Patcher selbst erneuern: exe/huelle aus demselben Commit, gilt ab dem nächsten Start.
async function huellePatchen(wurzel, RAWFEST) {
  const z = UMG.zettel, x = (wurzel.tree || []).find(e => e.path === 'exe' && e.type === 'tree'); if (!x || !z.basis) return false;
  const h = ((await holeJson(API + '/git/trees/' + x.sha)).tree || []).find(e => e.path === 'huelle' && e.type === 'tree');
  if (!h || h.sha === z.sha || z.schlecht.includes(h.sha)) return false;
  if (h.sha !== z.basis) {
    const baum = await holeJson(API + '/git/trees/' + h.sha + '?recursive=1'); if (baum.truncated) return false;
    const ziel = path.join(UMG.DATEN, 'huelle', h.sha), neu = ziel + '.neu'; fs.rmSync(neu, { recursive: true, force: true });
    for (const b of baum.tree) {
      if (b.type !== 'blob') continue; const rel = sicher(b.path); if (!rel) return false;
      let buf = null; try { buf = fs.readFileSync(path.join(__dirname, rel)); } catch (_) {}
      if (!buf || blobSha(buf) !== b.sha) { const r = await net.fetch(RAWFEST + 'exe/huelle/' + rel.split('/').map(encodeURIComponent).join('/')); if (!r.ok) return false; buf = Buffer.from(await r.arrayBuffer()); }
      if (blobSha(buf) !== b.sha) return false;
      fs.mkdirSync(path.dirname(path.join(neu, rel)), { recursive: true }); fs.writeFileSync(path.join(neu, rel), buf);
    }
    fs.rmSync(ziel, { recursive: true, force: true }); fs.renameSync(neu, ziel);
  }
  z.sha = h.sha; z.versuche = 0; UMG.schreibe(); return true;
}

async function patchen() {
  melde({ text: 'Suche nach Neuerungen …', anteil: null });
  // Fester Stand: Commit lesen und alles ueber dessen Kennung laden. Ueber den Zweignamen liefert GitHub frisch geaenderte Dateien minutenlang noch alt aus.
  const kopf = await holeJson(API + '/commits/' + ZWEIG); if (!kopf || !kopf.sha || !kopf.commit || !kopf.commit.tree) throw new Error('Stand unklar');
  const RAWFEST = 'https://raw.githubusercontent.com/' + REPO + '/' + kopf.sha + '/';
  const wurzel = await holeJson(API + '/git/trees/' + kopf.commit.tree.sha);
  let huelleNeu = false; try { huelleNeu = await huellePatchen(wurzel, RAWFEST); } catch (_) {}
  const zusatz = huelleNeu ? ' Das Startfenster erneuert sich beim nächsten Start.' : '';
  const neu = {}, soll = {};
  for (const o of ORDNER) {
    const e = (wurzel.tree || []).find(x => x.path === o && x.type === 'tree'); if (!e) throw new Error('Ordner fehlt');
    neu[o] = e.sha; if (e.sha === STAND.sha[o]) continue;
    const baum = await holeJson(API + '/git/trees/' + e.sha + '?recursive=1'); if (baum.truncated) throw new Error('Liste unvollständig');
    for (const b of baum.tree) if (b.type === 'blob') soll[o + '/' + b.path] = b.sha;
  }
  const hat = (p) => STAND.dateien[p] || basisBaum.dateien[p];
  const fehlt = Object.keys(soll).filter(p => hat(p) !== soll[p]);
  if (!fehlt.length) { STAND.sha = neu; STAND.zeit = Date.now(); speichereStand(); melde({ text: 'Das Spiel ist auf dem neuesten Stand.' + zusatz, anteil: 1, fertig: true }); return 0; }
  let n = 0, offen = 0, zeiger = 0, frei = 0;
  const hole = async (p) => {
    const rel = sicher(p); if (!rel) return;
    try {
      const r = await net.fetch(RAWFEST + rel.split('/').map(encodeURIComponent).join('/') + '?s=' + soll[p].slice(0, 8), { headers: { 'User-Agent': 'gelber-salon-patcher' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const buf = Buffer.from(await r.arrayBuffer());
      if (EIN.tempo) frei = Math.max(frei, Date.now()) + buf.length / EIN.tempo;   // KB/s = Bytes je Millisekunde
      if (blobSha(buf) !== soll[p]) throw new Error('Prüfsumme');
      const ziel = path.join(PATCH, rel); fs.mkdirSync(path.dirname(ziel), { recursive: true }); fs.writeFileSync(ziel + '.neu', buf); fs.renameSync(ziel + '.neu', ziel);
      STAND.dateien[p] = soll[p];
    } catch (_) { offen++; }
    n++; if (n % 25 === 0) speichereStand();
    melde({ text: 'Lade Neuerungen: ' + n + ' von ' + fehlt.length, anteil: n / fehlt.length });
  };
  // Ohne Grenze sechs Dateien gleichzeitig, mit Grenze eine nach der anderen und dazwischen warten.
  const arbeiter = async (nr) => {
    while (zeiger < fehlt.length && EIN.neues !== 'aus') {
      if (EIN.tempo) { if (nr) { await new Promise(z => setTimeout(z, 300)); continue; } while (EIN.tempo && frei > Date.now()) await new Promise(z => setTimeout(z, Math.min(200, frei - Date.now()))); }
      if (zeiger < fehlt.length) await hole(fehlt[zeiger++]);
    }
  };
  melde({ text: 'Lade Neuerungen: 0 von ' + fehlt.length, anteil: 0 });
  await Promise.all([0, 1, 2, 3, 4, 5].map(arbeiter));
  if (n < fehlt.length) { STAND.zeit = Date.now(); speichereStand(); melde({ text: 'Angehalten nach ' + n + ' von ' + fehlt.length + ' Dateien.', anteil: n / fehlt.length, fertig: true }); return n; }
  if (!offen) STAND.sha = neu; STAND.zeit = Date.now(); speichereStand();
  melde(offen ? { text: (fehlt.length - offen) + ' Dateien erneuert, ' + offen + ' folgen beim nächsten Start.', anteil: 1, fertig: true }
              : { text: fehlt.length + (fehlt.length === 1 ? ' Datei' : ' Dateien') + ' erneuert. Das Spiel ist auf dem neuesten Stand.' + zusatz, anteil: 1, fertig: true });
  return fehlt.length - offen;
}

let sucht = false, nochmal = false;
async function suche() {
  if (sucht) { nochmal = EIN.neues === 'auto'; return; } if (!start) return;
  if (EIN.neues === 'aus') { melde({ text: 'Neuerungen werden nicht geladen (Einstellungen).', anteil: 1, fertig: true }); return; }
  sucht = true; try { await patchen(); } catch (_) { melde({ text: 'Keine Verbindung zu GitHub. Das Spiel startet mit dem vorhandenen Stand.', anteil: 1, fertig: true, offline: true }); } sucht = false;
  if (nochmal) { nochmal = false; suche(); }
}
function startFenster() {
  start = new BrowserWindow({ width: 960, height: 540, frame: false, resizable: false, show: false, backgroundColor: '#0b0a08', icon: path.join(__dirname, 'img', 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false } });
  start.loadFile(path.join(__dirname, 'launcher.html'));
  start.once('ready-to-show', () => start.show());
  start.webContents.once('did-finish-load', () => { suche(); });
  start.on('closed', () => { start = null; });
}
function spielFenster() {
  const voll = EIN.anzeige === 'voll';
  spiel = new BrowserWindow({ ...fensterMass(), useContentSize: true, minWidth: 640, minHeight: 400, fullscreen: voll, show: false, autoHideMenuBar: true, backgroundColor: '#000000', icon: path.join(__dirname, 'img', 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'spielpreload.js'), contextIsolation: true, nodeIntegration: false, autoplayPolicy: 'no-user-gesture-required' } });
  spiel.setMenu(null);
  if (!voll && EIN.groesse === 'max') spiel.maximize();
  spiel.on('enter-full-screen', () => setzeEin('anzeige', 'voll')); spiel.on('leave-full-screen', () => setzeEin('anzeige', 'fenster'));
  spiel.loadURL('salon://spiel/__rahmen/spiel.html');
  spiel.once('ready-to-show', () => { spiel.show(); if (start) start.close(); });
  spiel.webContents.on('before-input-event', (ev, inp) => { if (inp.type === 'keyDown' && (inp.key === 'F11' || (inp.key === 'Enter' && inp.alt))) { spiel.setFullScreen(!spiel.isFullScreen()); ev.preventDefault(); } });
  spiel.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  spiel.on('closed', () => { spiel = null; });
}

app.whenReady().then(() => {
  ladeStand(); ladeEin();
  protocol.handle('salon', (req) => {
    const u = new URL(req.url); let rel = decodeURIComponent(u.pathname).replace(/^\/+/, '');
    if (rel.startsWith('__rahmen/')) { const n = sicher(rel.slice(9)); if (!n || !/^(spiel\.html|img\/[\w.-]+)$/.test(n)) return new Response('', { status: 404 }); return net.fetch(pathToFileURL(path.join(__dirname, n)).toString()); }
    if (rel.endsWith('/')) rel += 'index.html';
    const n = sicher(rel); if (!n) return new Response('', { status: 404 });
    const p = ort(n); if (!fs.existsSync(p)) return new Response('', { status: 404 });
    return net.fetch(pathToFileURL(p).toString());
  });
  ipcMain.handle('info', () => { if (UMG.laeuft === UMG.zettel.sha && UMG.zettel.versuche) { UMG.zettel.versuche = 0; UMG.schreibe(); } return ({ version: app.getVersion(), stand: String(STAND.sha.adventure || '').slice(0, 7), zeit: STAND.zeit }); });
  ipcMain.on('spielen', () => { if (!spiel) spielFenster(); });
  ipcMain.on('einst-lies', (e) => { e.returnValue = EIN; });
  ipcMain.on('einst-setze', (_e, k, v) => setzeEin(k, v));
  ipcMain.on('einst-standard', (e) => { for (const k in E0) setzeEin(k, k === 'musik' ? .7 : k === 'fx' ? .6 : E0[k]);  /* ausdrücklich setzen, sonst bliebe die im Spiel verstellte Lautstärke */  e.returnValue = EIN; });
  ipcMain.on('schliessen', () => app.quit());
  startFenster();
});
app.on('window-all-closed', () => app.quit());
};
