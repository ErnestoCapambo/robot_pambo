import { app, BrowserWindow, ipcMain, session } from "electron";
import path from "path";

let mainWindow: BrowserWindow | null = null;

const PYTHON_URL = "http://localhost:8000";

function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 960,
    height: 700,
    minWidth: 700,
    minHeight: 500,
    title: "Pambo",
    frame: false,         // janela sem bordas nativas — estilo custom
    transparent: false,
    backgroundColor: "#0d0d1a",
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  // Concede microfone automaticamente — dois handlers são necessários para ficheiros locais (file://)
  // 1) check: chamado antes do pedido, diz ao Chromium que a permissão já está aprovada
  session.defaultSession.setPermissionCheckHandler(
    (_webContents, permission) => permission === "media"
  );
  // 2) request: chamado quando o renderer invoca getUserMedia
  session.defaultSession.setPermissionRequestHandler(
    (_webContents, permission, callback) => {
      callback(permission === "media");
    }
  );

  mainWindow.loadFile(path.join(__dirname, "../renderer/index.html"));

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  createWindow();
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});

// ─── IPC: mensagem de texto ───────────────────────────────────────────────

ipcMain.handle("send-message", async (_event, message: string) => {
  try {
    const res = await fetch(`${PYTHON_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await res.json() as { response: string };
    return data.response;
  } catch {
    return "⚠️ Serviço offline. Certifica-te que o Python está a correr.";
  }
});

// ─── IPC: áudio → Whisper offline → resposta ─────────────────────────────

ipcMain.handle("send-voice", async (_event, audioBuffer: ArrayBuffer) => {
  try {
    const buffer = Buffer.from(audioBuffer);

    // Usa FormData nativa do Node 18+ (disponível no Electron 28+)
    const { Blob: NodeBlob } = await import("buffer");
    const blob = new NodeBlob([buffer], { type: "audio/webm" });
    const form = new globalThis.FormData();
    form.append("file", blob, "audio.webm");

    const res = await fetch(`${PYTHON_URL}/voice`, {
      method: "POST",
      body: form,
    });

    const data = await res.json() as { transcript: string; response: string };
    return data;
  } catch {
    return {
      transcript: "",
      response: "⚠️ Serviço de voz offline. Certifica-te que o Python está a correr.",
    };
  }
});

// ─── IPC: controlo da janela (frameless) ──────────────────────────────────

ipcMain.on("window-minimize", () => mainWindow?.minimize());
ipcMain.on("window-maximize", () => {
  if (mainWindow?.isMaximized()) mainWindow.unmaximize();
  else mainWindow?.maximize();
});
ipcMain.on("window-close", () => mainWindow?.close());
