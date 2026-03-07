const { app, BrowserWindow, session } = require("electron")

function createWindow() {
  const win = new BrowserWindow({
    width: 400,
    height: 900,
    x: 20,
    y: 20,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    resizable: false,
    hasShadow: false,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
      autoplayPolicy: 'no-user-gesture-required'
    }
  })

  win.setIgnoreMouseEvents(true)
  win.loadFile("index.html")
  
  // Buka DevTools untuk debugging
  win.webContents.openDevTools({ mode: "detach" })
  
  // Log ketika halaman sudah siap
  win.webContents.on('did-finish-load', () => {
    console.log('✅ Window loaded successfully')
  })

  // Izinkan akses mikrofon otomatis
  session.defaultSession.setPermissionCheckHandler((webContents, permission) => {
    if (permission === 'media') return true;
    return false;
  });
  
  // Log jika ada error
  win.webContents.on('console-message', (event, level, message, line, sourceId) => {
    console.log(`Console [${level}]:`, message)
  })
}

app.whenReady().then(createWindow)

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})