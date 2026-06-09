"""
command_service.py
Motor de comandos do Pambo — interpreta linguagem natural e executa ações no sistema.
"""

import os
import re
import subprocess
import shutil
import platform
import datetime
import pyperclip
import psutil
import pyautogui

# ─── helpers ────────────────────────────────────────────────────────────────

def _run(cmd: str) -> str:
    """Executa um comando shell e retorna stdout."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip() or result.stderr.strip()

def _open_app(name: str) -> str | None:
    apps = {
        "chrome":       "start chrome",
        "firefox":      "start firefox",
        "edge":         "start msedge",
        "notepad":      "start notepad",
        "bloco de notas": "start notepad",
        "calculadora":  "start calc",
        "calc":         "start calc",
        "explorador":   "start explorer",
        "explorer":     "start explorer",
        "word":         "start winword",
        "excel":        "start excel",
        "powerpoint":   "start powerpnt",
        "vscode":       "start code",
        "spotify":      "start spotify",
        "discord":      "start discord",
        "task manager": "start taskmgr",
        "gerenciador de tarefas": "start taskmgr",
        "paint":        "start mspaint",
        "cmd":          "start cmd",
        "terminal":     "start cmd",
        "powershell":   "start powershell",
    }
    for keyword, command in apps.items():
        if keyword in name:
            os.system(command)
            return f"✅ Abrindo {keyword}..."
    return None

# ─── handlers de intenção ───────────────────────────────────────────────────

def _handle_hora(msg: str) -> str | None:
    if any(w in msg for w in ["horas", "hora", "que horas", "horário"]):
        now = datetime.datetime.now()
        return f"🕐 São {now.strftime('%H:%M')} de {now.strftime('%d/%m/%Y')}."
    return None

def _handle_data(msg: str) -> str | None:
    if any(w in msg for w in ["que dia", "data de hoje", "qual a data", "hoje é"]):
        now = datetime.datetime.now()
        dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        return f"📅 Hoje é {dias[now.weekday()]}, {now.strftime('%d/%m/%Y')}."
    return None

def _handle_sistema(msg: str) -> str | None:
    if any(w in msg for w in ["bateria", "battery"]):
        bat = psutil.sensors_battery()
        if bat:
            estado = "carregando" if bat.power_plugged else "descarregando"
            return f"🔋 Bateria: {bat.percent:.0f}% ({estado})."
        return "🔋 Sem informação de bateria."

    if any(w in msg for w in ["memória", "memoria", "ram"]):
        mem = psutil.virtual_memory()
        return (f"💾 RAM: {mem.used / 1e9:.1f} GB usados de "
                f"{mem.total / 1e9:.1f} GB ({mem.percent}%).")

    if any(w in msg for w in ["cpu", "processador", "processor"]):
        cpu = psutil.cpu_percent(interval=0.5)
        return f"⚙️ CPU: {cpu}% de uso."

    if any(w in msg for w in ["disco", "disk", "armazenamento", "storage"]):
        disk = psutil.disk_usage("/")
        return (f"💿 Disco: {disk.used / 1e9:.1f} GB usados de "
                f"{disk.total / 1e9:.1f} GB ({disk.percent}%).")

    if any(w in msg for w in ["ip", "endereço de rede"]):
        import socket
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        return f"🌐 IP local: {ip} ({hostname})."

    if any(w in msg for w in ["processos", "processos ativos", "rodando"]):
        procs = [p.name() for p in psutil.process_iter() if p.status() == "running"][:10]
        return "🔄 Processos ativos:\n" + "\n".join(f"  • {p}" for p in procs)

    return None

def _handle_volume(msg: str) -> str | None:
    if "mudo" in msg or "silenciar" in msg or "silêncio" in msg:
        pyautogui.press("volumemute")
        return "🔇 Som silenciado."
    if "aumentar volume" in msg or "subir volume" in msg:
        for _ in range(5):
            pyautogui.press("volumeup")
        return "🔊 Volume aumentado."
    if "diminuir volume" in msg or "baixar volume" in msg:
        for _ in range(5):
            pyautogui.press("volumedown")
        return "🔉 Volume diminuído."
    return None

def _handle_clipboard(msg: str) -> str | None:
    if any(w in msg for w in ["o que está na área de transferência",
                               "o que tem no clipboard", "clipboard", "copiar texto"]):
        texto = pyperclip.paste()
        if texto:
            preview = texto[:200] + ("..." if len(texto) > 200 else "")
            return f"📋 Área de transferência:\n{preview}"
        return "📋 A área de transferência está vazia."
    return None

def _handle_screenshot(msg: str) -> str | None:
    if any(w in msg for w in ["screenshot", "captura de tela", "printscreen", "print screen"]):
        path = os.path.join(os.path.expanduser("~"), "Desktop",
                            f"pambo_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        pyautogui.screenshot(path)
        return f"📸 Screenshot guardado em:\n{path}"
    return None

def _handle_ficheiros(msg: str) -> str | None:
    # listar pasta
    m = re.search(r"lista(?:r)? (?:a pasta|o diretório|ficheiros em|arquivos em)?\s*[\"']?([^\"\'\n]+)[\"']?", msg)
    if m:
        folder = m.group(1).strip()
        if os.path.isdir(folder):
            items = os.listdir(folder)[:20]
            return f"📁 Conteúdo de {folder}:\n" + "\n".join(f"  • {i}" for i in items)
        return f"❌ Pasta não encontrada: {folder}"

    # abrir pasta
    m = re.search(r"abre?r? (?:a pasta|o diretório)?\s*[\"']?([^\"\'\n]+)[\"']?", msg)
    if m:
        folder = m.group(1).strip()
        if os.path.isdir(folder):
            os.startfile(folder)
            return f"📂 Abrindo pasta: {folder}"

    # criar pasta
    m = re.search(r"cria(?:r)? (?:a pasta|o diretório|pasta)?\s*[\"']?([^\"\'\n]+)[\"']?", msg)
    if m:
        folder = m.group(1).strip()
        os.makedirs(folder, exist_ok=True)
        return f"✅ Pasta criada: {folder}"

    # apagar ficheiro
    m = re.search(r"apaga(?:r)?|deleta(?:r)? (?:o ficheiro|o arquivo)?\s*[\"']?([^\"\'\n]+)[\"']?", msg)
    if m:
        path = m.group(1).strip()
        if os.path.isfile(path):
            os.remove(path)
            return f"🗑️ Ficheiro apagado: {path}"
        return f"❌ Ficheiro não encontrado: {path}"

    return None

def _handle_web(msg: str) -> str | None:
    # pesquisar no Google
    m = re.search(r"pesquisa(?:r)?(?:\s+no\s+google)?\s+(.+)", msg)
    if m:
        query = m.group(1).strip().replace(" ", "+")
        os.system(f"start https://www.google.com/search?q={query}")
        return f"🔍 A pesquisar: {m.group(1).strip()}"

    # abrir URL
    m = re.search(r"abre?r?\s+(https?://\S+|www\.\S+)", msg)
    if m:
        url = m.group(1)
        if not url.startswith("http"):
            url = "https://" + url
        os.system(f"start {url}")
        return f"🌐 Abrindo: {url}"

    # YouTube
    m = re.search(r"(?:tocar|reproduzir|abrir)\s+(?:no youtube)?\s*(.+)\s+(?:no youtube|youtube)", msg)
    if not m:
        m = re.search(r"youtube\s+(.+)", msg)
    if m:
        query = m.group(1).strip().replace(" ", "+")
        os.system(f"start https://www.youtube.com/results?search_query={query}")
        return f"▶️ A procurar no YouTube: {m.group(1).strip()}"

    return None

def _handle_sistema_controlo(msg: str) -> str | None:
    if any(w in msg for w in ["desligar o computador", "desligar pc", "shutdown"]):
        os.system("shutdown /s /t 10")
        return "⚠️ O computador vai desligar em 10 segundos. Diz 'cancelar desligamento' para cancelar."
    if any(w in msg for w in ["cancelar desligamento", "cancel shutdown"]):
        os.system("shutdown /a")
        return "✅ Desligamento cancelado."
    if any(w in msg for w in ["reiniciar", "restart", "reiniciar o computador"]):
        os.system("shutdown /r /t 10")
        return "♻️ O computador vai reiniciar em 10 segundos."
    if any(w in msg for w in ["bloquear", "lock", "bloquear ecrã", "bloquear tela"]):
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "🔒 Ecrã bloqueado."
    if any(w in msg for w in ["hibernar", "hibernate", "suspender"]):
        os.system("shutdown /h")
        return "💤 A hibernar o sistema."
    return None

def _handle_notificacao(msg: str) -> str | None:
    m = re.search(r"(?:lembra(?:r)?-?me|define(?:r)? alarme|alarme)\s+(?:de|para|em)?\s*(.+)", msg)
    if m:
        # placeholder — pode integrar win10toast no futuro
        return f"⏰ Lembrete anotado: {m.group(1).strip()} (notificações nativas em breve)."
    return None

# ─── ponto de entrada ────────────────────────────────────────────────────────

def handle_command(msg: str) -> str | None:
    msg_lower = msg.lower().strip()

    handlers = [
        _handle_hora,
        _handle_data,
        _handle_sistema,
        _handle_volume,
        _handle_clipboard,
        _handle_screenshot,
        _handle_web,
        _handle_ficheiros,
        _handle_sistema_controlo,
        _handle_notificacao,
        lambda m: _open_app(m),
    ]

    for handler in handlers:
        result = handler(msg_lower)
        if result is not None:
            return result

    return None
