// Setzt Icon und Dateiangaben der EXE ohne Wine (läuft auch unter Linux).
const fs = require('fs'), path = require('path');
exports.default = async function (ctx) {
  const PE = require('pe-library'), ResEdit = require('resedit');
  const exe = path.join(ctx.appOutDir, ctx.packager.appInfo.productFilename + '.exe');
  const data = fs.readFileSync(exe), pe = PE.NtExecutable.from(data, { ignoreCert: true }), res = PE.NtExecutableResource.from(pe);
  const ico = ResEdit.Data.IconFile.from(fs.readFileSync(path.join(__dirname, 'img', 'icon.ico')));
  ResEdit.Resource.IconGroupEntry.replaceIconsForResource(res.entries, 1, 1033, ico.icons.map(i => i.data));
  const vi = ResEdit.Resource.VersionInfo.fromEntries(res.entries)[0];
  if (vi) { vi.setStringValues({ lang: 1033, codepage: 1200 }, { ProductName: 'Der Gelbe Salon', FileDescription: 'Der Gelbe Salon', CompanyName: 'Maximilian Gödicke', LegalCopyright: '© Maximilian Gödicke' }); vi.outputToResourceEntries(res.entries); }
  res.outputResource(pe); fs.writeFileSync(exe, Buffer.from(pe.generate()));
};
