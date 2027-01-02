// Brücke zwischen Spiel (Optionen) und den Einstellungen des Startfensters. Das Spiel erreicht sie über parent.salonSpiel.
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('salonSpiel', {
  lies: () => ipcRenderer.sendSync('einst-lies'),
  setze: (k, v) => ipcRenderer.send('einst-setze', k, v),
  beiWechsel: (f) => ipcRenderer.on('einst', (_e, o) => f(o))
});
