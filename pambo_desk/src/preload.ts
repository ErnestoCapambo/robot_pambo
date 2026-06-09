import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("pambo", {
  // Mensagem de texto → Python
  sendMessage: (message: string): Promise<string> =>
    ipcRenderer.invoke("send-message", message),

  // Áudio gravado → Whisper offline → resposta
  sendVoice: (audioBuffer: ArrayBuffer): Promise<{ transcript: string; response: string }> =>
    ipcRenderer.invoke("send-voice", audioBuffer),

  // Controlo da janela frameless
  windowControl: (action: "minimize" | "maximize" | "close"): void =>
    ipcRenderer.send(`window-${action}`),
});
