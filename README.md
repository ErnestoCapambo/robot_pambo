# Robot Pambo

Assistente virtual desktop com arquitetura em três camadas:

```
pambo_desk        → Electron + TypeScript  (UI)
pambo_node        → Node.js + TypeScript   (Bridge / API Gateway)
pambo_ia_assistent → Python + FastAPI      (IA e lógica de comandos)
```

## Fluxo de comunicação

```
[Electron UI] → IPC → [main.ts] → HTTP → [pambo_node :3001] → HTTP → [FastAPI :8000]
```

---

## Como iniciar (cada terminal separado)

### 1. Python — FastAPI
```bash
cd pambo_ia_assistent
# ative o venv
venv\Scripts\activate       # Windows
python run.py
```

### 2. Node Bridge
```bash
cd pambo_node
npm install
npm run dev
```

### 3. Electron Desktop
```bash
cd pambo_desk
yarn install
yarn dev
```

---

## Estrutura de pastas

```
pambo_desk/
├── src/
│   ├── main.ts          # processo principal Electron
│   └── preload.ts       # bridge segura para renderer
├── renderer/
│   ├── index.html
│   ├── style.css
│   └── renderer.js
├── tsconfig.json
└── package.json

pambo_node/
├── src/
│   ├── server.ts                   # entrada Express
│   ├── routes/message.ts           # rota POST /message
│   └── services/python_bridge.ts   # cliente HTTP para FastAPI
├── tsconfig.json
└── package.json

pambo_ia_assistent/
├── app/
│   ├── main.py                     # FastAPI app
│   ├── api/routes/chat.py          # rota POST /chat
│   ├── core/config.py              # configurações
│   ├── services/command_service.py # execução de comandos
│   └── use_cases/chat_use_case.py  # lógica de negócio
├── run.py
└── requirements.txt
```
