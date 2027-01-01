const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('salon', {
  info: () => ipcRenderer.invoke('info'),
  spielen: (voll) => ipcRenderer.send('spielen', !!voll),
  schliessen: () => ipcRenderer.send('schliessen'),
  beiStand: (f) => ipcRenderer.on('stand', (_e, o) => f(o))
});
