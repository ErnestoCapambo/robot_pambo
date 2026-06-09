/* ─── Elementos ──────────────────────────────────────────────────────────── */
const chatBox    = document.getElementById("chat-box");
const userInput  = document.getElementById("user-input");
const sendBtn    = document.getElementById("send-btn");
const micBtn     = document.getElementById("mic-btn");
const iconMic    = document.getElementById("icon-mic");
const iconStop   = document.getElementById("icon-stop");
const voiceHint  = document.getElementById("voice-hint");
const statusLbl  = document.getElementById("status-label");
const avatar     = document.getElementById("avatar");
const waveCanvas = document.getElementById("waveform");
const waveCtx    = waveCanvas.getContext("2d");

// Controlos da janela frameless
document.getElementById("btn-min")  ?.addEventListener("click", () => window.pambo?.windowControl?.("minimize"));
document.getElementById("btn-max")  ?.addEventListener("click", () => window.pambo?.windowControl?.("maximize"));
document.getElementById("btn-close")?.addEventListener("click", () => window.pambo?.windowControl?.("close"));

/* ─── Estado ─────────────────────────────────────────────────────────────── */
let isRecording = false;
let mediaRecorder = null;
let audioChunks  = [];
let analyserNode = null;
let waveAnimId   = null;
let audioCtx     = null;
let micStream    = null;

/* ─── Helpers de UI ──────────────────────────────────────────────────────── */
function setStatus(text, mode = "idle") {
  statusLbl.textContent = text;
  statusLbl.className   = "";
  avatar.className      = "";
  if (mode === "thinking") { avatar.classList.add("thinking"); statusLbl.classList.add("active"); }
  if (mode === "listening"){ avatar.classList.add("listening"); statusLbl.classList.add("listening"); }
}

function setVoiceHint(text, cls = "") {
  voiceHint.textContent = text;
  voiceHint.className   = cls;
}

function appendMessage(text, sender) {
  const el = document.createElement("div");
  el.classList.add("message", sender);
  el.textContent = text;
  chatBox.appendChild(el);
  chatBox.scrollTop = chatBox.scrollHeight;
  return el;
}

function showTyping() {
  const el = document.createElement("div");
  el.classList.add("message", "bot", "typing");
  el.innerHTML = '<div class="typing-dots"><span></span><span></span><span></span></div>';
  chatBox.appendChild(el);
  chatBox.scrollTop = chatBox.scrollHeight;
  return el;
}

/* ─── Envio de texto ─────────────────────────────────────────────────────── */
async function sendMessage(text) {
  text = (text || userInput.value).trim();
  if (!text) return;

  userInput.value = "";
  appendMessage(text, "user");
  const typing = showTyping();
  setStatus("A pensar...", "thinking");

  try {
    const response = await window.pambo.sendMessage(text);
    typing.remove();
    appendMessage(response, "bot");
  } catch (err) {
    typing.remove();
    appendMessage("⚠️ Erro ao conectar com o assistente.", "bot");
  } finally {
    setStatus("Pronto");
  }
}

sendBtn.addEventListener("click", () => sendMessage());
userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});

/* ─── Waveform visualizer ────────────────────────────────────────────────── */
function startWaveform(stream) {
  audioCtx    = new AudioContext();
  analyserNode = audioCtx.createAnalyser();
  analyserNode.fftSize = 256;
  const src = audioCtx.createMediaStreamSource(stream);
  src.connect(analyserNode);

  waveCanvas.width = waveCanvas.offsetWidth;
  waveCanvas.classList.add("active");

  const bufLen = analyserNode.frequencyBinCount;
  const dataArr = new Uint8Array(bufLen);

  function draw() {
    waveAnimId = requestAnimationFrame(draw);
    analyserNode.getByteTimeDomainData(dataArr);

    waveCtx.clearRect(0, 0, waveCanvas.width, waveCanvas.height);
    waveCtx.lineWidth   = 2;
    waveCtx.strokeStyle = "#ff4466";
    waveCtx.beginPath();

    const sliceW = waveCanvas.width / bufLen;
    let x = 0;
    for (let i = 0; i < bufLen; i++) {
      const v = dataArr[i] / 128.0;
      const y = (v * waveCanvas.height) / 2;
      i === 0 ? waveCtx.moveTo(x, y) : waveCtx.lineTo(x, y);
      x += sliceW;
    }
    waveCtx.lineTo(waveCanvas.width, waveCanvas.height / 2);
    waveCtx.stroke();
  }
  draw();
}

function stopWaveform() {
  if (waveAnimId) { cancelAnimationFrame(waveAnimId); waveAnimId = null; }
  waveCanvas.classList.remove("active");
  waveCtx.clearRect(0, 0, waveCanvas.width, waveCanvas.height);
  if (audioCtx) { audioCtx.close(); audioCtx = null; }
}

/* ─── Gravação de voz ────────────────────────────────────────────────────── */
function setRecordingUI(recording) {
  isRecording = recording;
  micBtn.classList.toggle("listening", recording);
  micBtn.setAttribute("aria-pressed", String(recording));
  iconMic.style.display  = recording ? "none"  : "block";
  iconStop.style.display = recording ? "block" : "none";

  if (recording) {
    setStatus("A ouvir...", "listening");
    setVoiceHint("🎙 Clica novamente para parar e enviar", "listening");
  } else {
    setStatus("A processar voz...", "thinking");
    setVoiceHint("⏳ A transcrever...", "");
  }
}

async function startRecording() {
  try {
    micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (err) {
    setVoiceHint("⚠️ Permissão de microfone negada.", "warn");
    return;
  }

  audioChunks = [];
  const options = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
    ? { mimeType: "audio/webm;codecs=opus" }
    : {};

  mediaRecorder = new MediaRecorder(micStream, options);
  mediaRecorder.addEventListener("dataavailable", (e) => {
    if (e.data.size > 0) audioChunks.push(e.data);
  });

  mediaRecorder.addEventListener("stop", async () => {
    stopWaveform();
    micStream.getTracks().forEach(t => t.stop());

    const blob       = new Blob(audioChunks, { type: mediaRecorder.mimeType || "audio/webm" });
    const arrayBuffer = await blob.arrayBuffer();

    try {
      const result = await window.pambo.sendVoice(arrayBuffer);

      if (result.transcript) {
        appendMessage(result.transcript, "user");
      }

      const typing = showTyping();
      // pequena pausa visual
      await new Promise(r => setTimeout(r, 300));
      typing.remove();
      appendMessage(result.response, "bot");
    } catch (err) {
      appendMessage("⚠️ Erro no reconhecimento de voz.", "bot");
    } finally {
      setStatus("Pronto");
      setVoiceHint("");
    }
  });

  startWaveform(micStream);
  mediaRecorder.start();
  setRecordingUI(true);
}

function stopRecording() {
  if (mediaRecorder && mediaRecorder.state !== "inactive") {
    mediaRecorder.stop();
    setRecordingUI(false);
  }
}

micBtn.addEventListener("click", () => {
  isRecording ? stopRecording() : startRecording();
});

/* ─── IPC: controlos da janela (via preload) ─────────────────────────────── */
// Exposto no preload como pambo.windowControl — mas como não está no preload atual,
// usamos ipcRenderer via postMessage alternative já coberto pelo preload existente.
// Os botões já estão wired acima via window.pambo.windowControl se existir.

/* ─── Mensagem de boas-vindas ────────────────────────────────────────────── */
window.addEventListener("DOMContentLoaded", () => {
  appendMessage(
    "Olá! Sou o Pambo 🤖\nPodes escrever ou falar comigo.\nDiz \"ajuda\" para ver tudo o que consigo fazer.",
    "bot"
  );
});
