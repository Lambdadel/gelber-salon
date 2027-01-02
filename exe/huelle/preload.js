const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('salon', {
  info: () => ipcRenderer.invoke('info'),
  spielen: () => ipcRenderer.send('spielen'),
  schliessen: () => ipcRenderer.send('schliessen'),
  beiStand: (f) => ipcRenderer.on('stand', (_e, o) => f(o)),
  lies: () => ipcRenderer.sendSync('einst-lies'),
  setze: (k, v) => ipcRenderer.send('einst-setze', k, v),
  standard: () => ipcRenderer.sendSync('einst-standard')
});
