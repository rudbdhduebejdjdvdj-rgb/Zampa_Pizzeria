"""Local, on-demand speech transcription for ULTRON.

This module does not keep the microphone open. The browser records only after
the user presses the microphone button and uploads one short audio clip.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _model():
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "Falta faster-whisper. Instala las dependencias opcionales con "
            "'python -m pip install -r requirements-voice.txt'."
        ) from exc

    root = Path(__file__).resolve().parents[1]
    model_name = os.getenv("ULTRON_WHISPER_MODEL", "tiny")
    download_root = root / "models" / "whisper"
    download_root.mkdir(parents=True, exist_ok=True)
    return WhisperModel(
        model_name,
        device=os.getenv("ULTRON_WHISPER_DEVICE", "cpu"),
        compute_type=os.getenv("ULTRON_WHISPER_COMPUTE", "int8"),
        download_root=str(download_root),
    )


def transcribe_audio(path: str | Path) -> str:
    """Transcribe one uploaded clip in Spanish; no audio is retained by this module."""
    segments, _info = _model().transcribe(
        str(path),
        language="es",
        beam_size=1,
        vad_filter=True,
        condition_on_previous_text=False,
    )
    return " ".join(segment.text.strip() for segment in segments).strip()
