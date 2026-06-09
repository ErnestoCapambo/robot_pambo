"""
voice_service.py
Transcrição de voz offline usando faster-whisper (modelo tiny — ~75 MB, rápido).
"""

import os
import tempfile
from faster_whisper import WhisperModel

# Carrega o modelo uma vez — tiny é leve e rápido para pt-BR
_model: WhisperModel | None = None

def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        # "tiny" ~75MB — bom equilíbrio de velocidade/precisão offline
        # device="cpu", compute_type="int8" para rodar sem GPU
        _model = WhisperModel("tiny", device="cpu", compute_type="int8")
    return _model

def transcribe_audio(audio_bytes: bytes, extension: str = "webm") -> str:
    """Transcreve áudio bruto (bytes) para texto em português."""
    model = _get_model()

    with tempfile.NamedTemporaryFile(suffix=f".{extension}", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        segments, _ = model.transcribe(
            tmp_path,
            language="pt",
            beam_size=3,
            vad_filter=True,          # ignora silêncio
            vad_parameters={"min_silence_duration_ms": 400},
        )
        text = " ".join(seg.text.strip() for seg in segments)
        return text.strip()
    finally:
        os.unlink(tmp_path)
