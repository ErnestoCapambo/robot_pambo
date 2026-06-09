from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.voice_service import transcribe_audio
from app.use_cases.chat_use_case import handle_chat

router = APIRouter()

@router.post("/voice")
async def voice(file: UploadFile = File(...)):
    """Recebe um ficheiro de áudio, transcreve offline e processa como comando."""
    if not file.content_type or not file.content_type.startswith("audio"):
        raise HTTPException(status_code=400, detail="Ficheiro de áudio inválido.")

    audio_bytes = await file.read()
    ext = file.filename.split(".")[-1] if file.filename else "webm"

    try:
        text = transcribe_audio(audio_bytes, ext)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na transcrição: {str(e)}")

    if not text:
        return {"transcript": "", "response": "Não percebi o que disse. Tente novamente."}

    result = handle_chat(text)
    return {"transcript": text, "response": result["response"]}
