// Der Gelbe Salon – Startfenster mit Patcher. Das Spiel selbst ist die Browserversion (adventure/),
// mitgeliefert unter resources/game; neuere Dateien holt der Patcher von GitHub nach userData/patch.
const { app, BrowserWindow, ipcMain, protocol, net, shell } = require('electron');
const path = require('path'), fs = require('fs'), crypto = require('crypto'), { pathToFileURL } = require('url');

const REPO = 'Lambdadel/gelber-salon', ZWEIG = 'main', ORDNER = ['adventure', 'audio'];
const API = 'https://api.github.com/repos/' + REPO, RAW = 'https://raw.githubusercontent.com/' + REPO + '/' + ZWEIG + '/';
const RES = app.isPackaged ? process.resourcesPath : __dirname;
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
const melde = (o) => { if (start && !start.isDestroyed()) start.webContents.send('stand', o); };

async function holeJson(url) { const r = await net.fetch(url, { headers: { 'User-Agent': 'gelber-salon-patcher', 'Accept': 'application/vnd.github+json' } }); if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }

async function patchen() {
  melde({ text: 'Suche nach Neuerungen …', anteil: null });
  // Fester Stand: Commit lesen und alles ueber dessen Kennung laden. Ueber den Zweignamen liefert GitHub frisch geaenderte Dateien minutenlang noch alt aus.
  const kopf = await holeJson(API + '/commits/' + ZWEIG); if (!kopf || !kopf.sha || !kopf.commit || !kopf.commit.tree) throw new Error('Stand unklar');
  const RAWFEST = 'https://raw.githubusercontent.com/' + REPO + '/' + kopf.sha + '/';
  const wurzel = await holeJson(API + '/git/trees/' + kopf.commit.tree.sha);
  const neu = {}, soll = {};
  for (const o of ORDNER) {
    const e = (wurzel.tree || []).find(x => x.path === o && x.type === 'tree'); if (!e) throw new Error('Ordner fehlt');
    neu[o] = e.sha; if (e.sha === STAND.sha[o]) continue;
    const baum = await holeJson(API + '/git/trees/' + e.sha + '?recursive=1'); if (baum.truncated) throw new Error('Liste unvollständig');
    for (const b of baum.tree) if (b.type === 'blob') soll[o + '/' + b.path] = b.sha;
  }
  const hat = (p) => STAND.dateien[p] || basisBaum.dateien[p];
  const fehlt = Object.keys(soll).filter(p => hat(p) !== soll[p]);
  if (!fehlt.length) { STAND.sha = neu; STAND.zeit = Date.now(); speichereStand(); melde({ text: 'Das Spiel ist auf dem neuesten Stand.', anteil: 1, fertig: true }); return 0; }
  let n = 0, offen = 0;
  for (const p of fehlt) {
    const rel = sicher(p); if (!rel) continue;
    melde({ text: 'Lade Neuerungen: ' + (n + 1) + ' von ' + fehlt.length, anteil: n / fehlt.length });
    try {
      const r = await net.fetch(RAWFEST + rel.split('/').map(encodeURIComponent).join('/') + '?s=' + soll[p].slice(0, 8), { headers: { 'User-Agent': 'gelber-salon-patcher' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const buf = Buffer.from(await r.arrayBuffer());
      if (blobSha(buf) !== soll[p]) throw new Error('Prüfsumme');
      const ziel = path.join(PATCH, rel); fs.mkdirSync(path.dirname(ziel), { recursive: true }); fs.writeFileSync(ziel + '.neu', buf); fs.renameSync(ziel + '.neu', ziel);
      STAND.dateien[p] = soll[p];
    } catch (_) { offen++; }
    n++; if (n % 25 === 0) speichereStand();
  }
  if (!offen) STAND.sha = neu; STAND.zeit = Date.now(); speichereStand();
  melde(offen ? { text: (fehlt.length - offen) + ' Dateien erneuert, ' + offen + ' folgen beim nächsten Start.', anteil: 1, fertig: true }
              : { text: fehlt.length + (fehlt.length === 1 ? ' Datei' : ' Dateien') + ' erneuert. Das Spiel ist auf dem neuesten Stand.', anteil: 1, fertig: true });
  return fehlt.length - offen;
}

function startFenster() {
  start = new BrowserWindow({ width: 960, height: 540, frame: false, resizable: false, show: false, backgroundColor: '#0b0a08', icon: path.join(__dirname, 'img', 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false } });
  start.loadFile(path.join(__dirname, 'launcher.html'));
  start.once('ready-to-show', () => start.show());
  start.webContents.once('did-finish-load', () => { patchen().catch(() => melde({ text: 'Keine Verbindung zu GitHub. Das Spiel startet mit dem vorhandenen Stand.', anteil: 1, fertig: true, offline: true })); });
  start.on('closed', () => { start = null; });
}
function spielFenster(voll) {
  spiel = new BrowserWindow({ width: 1280, height: 720, minWidth: 640, minHeight: 400, fullscreen: !!voll, show: false, autoHideMenuBar: true, backgroundColor: '#000000', icon: path.join(__dirname, 'img', 'icon.png'),
    webPreferences: { contextIsolation: true, nodeIntegration: false, autoplayPolicy: 'no-user-gesture-required' } });
  spiel.setMenu(null);
  spiel.loadURL('salon://spiel/__rahmen/spiel.html');
  spiel.once('ready-to-show', () => { spiel.show(); if (start) start.close(); });
  spiel.webContents.on('before-input-event', (ev, inp) => { if (inp.type === 'keyDown' && (inp.key === 'F11' || (inp.key === 'Enter' && inp.alt))) { spiel.setFullScreen(!spiel.isFullScreen()); ev.preventDefault(); } });
  spiel.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  spiel.on('closed', () => { spiel = null; });
}

app.whenReady().then(() => {
  ladeStand();
  protocol.handle('salon', (req) => {
    const u = new URL(req.url); let rel = decodeURIComponent(u.pathname).replace(/^\/+/, '');
    if (rel.startsWith('__rahmen/')) { const n = sicher(rel.slice(9)); if (!n || !/^(spiel\.html|img\/[\w.-]+)$/.test(n)) return new Response('', { status: 404 }); return net.fetch(pathToFileURL(path.join(__dirname, n)).toString()); }
    if (rel.endsWith('/')) rel += 'index.html';
    const n = sicher(rel); if (!n) return new Response('', { status: 404 });
    const p = ort(n); if (!fs.existsSync(p)) return new Response('', { status: 404 });
    return net.fetch(pathToFileURL(p).toString());
  });
  ipcMain.handle('info', () => ({ version: app.getVersion(), stand: String(STAND.sha.adventure || '').slice(0, 7), zeit: STAND.zeit }));
  ipcMain.on('spielen', (_e, voll) => { if (!spiel) spielFenster(voll); });
  ipcMain.on('schliessen', () => app.quit());
  startFenster();
});
app.on('window-all-closed', () => app.quit());
