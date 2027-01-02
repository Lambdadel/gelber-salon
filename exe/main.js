// Der Gelbe Salon – Starter. Das Startfenster samt Patcher liegt in huelle/ und kann sich selbst erneuern:
// kern.js legt eine neuere Fassung nach userData/huelle/<Kennung>, hier wird entschieden, welche startet.
// Kommt eine geladene Fassung zweimal nicht bis zum fertigen Startfenster, gilt wieder die mitgelieferte.
const { app } = require('electron');
const path = require('path'), fs = require('fs');
const RES = app.isPackaged ? process.resourcesPath : __dirname, EIGEN = path.join(__dirname, 'huelle');
const DATEN = app.getPath('userData'), ZETTEL = path.join(DATEN, 'huelle.json');
let basis = ''; try { basis = JSON.parse(fs.readFileSync(path.join(RES, 'tree.json'), 'utf8')).huelle || ''; } catch (_) {}
let z = null; try { z = JSON.parse(fs.readFileSync(ZETTEL, 'utf8')); } catch (_) {}
const schreibe = () => { try { fs.mkdirSync(DATEN, { recursive: true }); fs.writeFileSync(ZETTEL, JSON.stringify(z)); } catch (_) {} };
if (!z || z.basis !== basis) { z = { basis, sha: basis, versuche: 0, schlecht: [] }; }   // neue EXE: ihre eigene Hülle gilt
let ordner = EIGEN;
if (z.sha !== basis && /^[0-9a-f]{40}$/.test(z.sha)) {
  const d = path.join(DATEN, 'huelle', z.sha);
  if (z.versuche < 2 && fs.existsSync(path.join(d, 'kern.js'))) { ordner = d; z.versuche++; schreibe(); }
  else { z.schlecht.push(z.sha); z.sha = basis; z.versuche = 0; schreibe(); }
}
const umgebung = { RES, DATEN, zettel: z, schreibe, laeuft: ordner === EIGEN ? basis : z.sha };
try { require(path.join(ordner, 'kern.js'))(umgebung); }
catch (e) {
  if (ordner === EIGEN) throw e;
  z.schlecht.push(z.sha); z.sha = basis; z.versuche = 0; schreibe(); app.relaunch(); app.exit(0);   // sauberer Neustart mit der mitgelieferten Hülle
}
