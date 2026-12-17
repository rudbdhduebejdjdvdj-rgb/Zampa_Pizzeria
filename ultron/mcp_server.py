"""ULTRON MCP server for Qwen Chat (local macOS tools only)."""
from __future__ import annotations

import base64
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
from mcp.server.fastmcp import FastMCP, Image

from ultron.app import TV_HOST, TV_PORT, vision, tv_check

mcp = FastMCP("ULTRON", stateless_http=True)

def _run(command: list[str], timeout: int = 5) -> str:
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout or "Comando fallido").strip())
    return result.stdout.strip()

@mcp.tool()
def mac_system_status() -> dict:
    """Consulta versión de macOS, arquitectura, batería y memoria disponible."""
    data = {"system": platform.platform(), "machine": platform.machine()}
    if platform.system() == "Darwin":
        try:
            data["battery"] = _run(["pmset", "-g", "batt"])
        except Exception as exc:
            data["battery_error"] = str(exc)
        try:
            data["memory"] = _run(["vm_stat"])
        except Exception as exc:
            data["memory_error"] = str(exc)
    return data

@mcp.tool()
def mac_audio_devices() -> dict:
    """Muestra los dispositivos de audio que macOS reconoce, incluidos micrófono y altavoces."""
    if platform.system() != "Darwin":
        return {"error": "Esta herramienta está diseñada para macOS."}
    raw = _run(["system_profiler", "SPAudioDataType", "-json"], timeout=15)
    return json.loads(raw)

@mcp.tool()
def mac_microphone_status() -> dict:
    """Comprueba los dispositivos de entrada de audio disponibles. No inicia grabación."""
    if platform.system() != "Darwin":
        return {"available": False, "reason": "Requiere macOS."}
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        inputs = []
        for index, device in enumerate(devices):
            if int(device.get("max_input_channels", 0)) > 0:
                inputs.append({"index": index, "name": device["name"], "channels": int(device["max_input_channels"])})
        return {"available": bool(inputs), "input_devices": inputs,
                "note": "La primera captura puede hacer que macOS solicite permiso de micrófono."}
    except ImportError:
        return {"available": False, "reason": "Falta instalar sounddevice; ejecuta el instalador actualizado de ULTRON."}
    except Exception as exc:
        return {"available": False, "reason": str(exc)}

@mcp.tool()
def mac_microphone_level(seconds: int = 2) -> dict:
    """Mide el nivel del micrófono durante 1-5 segundos y descarta el audio; no guarda ni transcribe."""
    if seconds < 1 or seconds > 5:
        return {"error": "seconds debe estar entre 1 y 5."}
    try:
        import sounddevice as sd
        import numpy as np
        recording = sd.rec(int(seconds * 16000), samplerate=16000, channels=1, dtype="float32")
        sd.wait()
        peak = float(np.max(np.abs(recording))) if recording.size else 0.0
        rms = float(np.sqrt(np.mean(np.square(recording)))) if recording.size else 0.0
        del recording
        return {"seconds": seconds, "peak": round(peak, 5), "rms": round(rms, 5),
                "audio_saved": False, "transcription": "No incluida todavía; esta herramienta solo prueba el micrófono."}
    except ImportError:
        return {"error": "Faltan sounddevice y numpy. Ejecuta el instalador actualizado de ULTRON."}
    except Exception as exc:
        return {"error": str(exc), "hint": "Comprueba los permisos de micrófono de Terminal/Python en Ajustes del Sistema > Privacidad y seguridad > Micrófono."}

@mcp.tool()
def mac_speak(text: str) -> dict:
    """Lee un texto por los altavoces del Mac usando la voz de macOS."""
    if not text.strip():
        return {"ok": False, "error": "El texto está vacío."}
    if len(text) > 2000:
        return {"ok": False, "error": "Máximo 2000 caracteres por petición."}
    if platform.system() != "Darwin":
        return {"ok": False, "error": "Esta herramienta requiere macOS."}
    subprocess.Popen(["say", text])
    return {"ok": True, "started": True}

@mcp.tool()
def mac_get_volume() -> dict:
    """Consulta el volumen de salida actual del Mac."""
    if platform.system() != "Darwin":
        return {"error": "Requiere macOS."}
    value = _run(["osascript", "-e", "output volume of (get volume settings)"])
    return {"volume_percent": int(value)}

@mcp.tool()
def mac_set_volume(volume_percent: int) -> dict:
    """Ajusta el volumen de salida del Mac entre 0 y 100."""
    if not 0 <= volume_percent <= 100:
        return {"ok": False, "error": "El volumen debe estar entre 0 y 100."}
    if platform.system() != "Darwin":
        return {"ok": False, "error": "Requiere macOS."}
    _run(["osascript", "-e", f"set volume output volume {volume_percent}"])
    return {"ok": True, "volume_percent": volume_percent}

@mcp.tool()
def mac_camera_status() -> dict:
    """Consulta si la cámara integrada está activa en el servicio de visión de ULTRON."""
    return vision.status()

@mcp.tool()
def mac_camera_start() -> dict:
    """Activa la cámara para análisis local de movimiento. No guarda vídeo."""
    try:
        return vision.start()
    except Exception as exc:
        return {"ok": False, "error": str(exc),
                "hint": "Da permiso de cámara a Terminal/Python en Ajustes del Sistema > Privacidad y seguridad > Cámara."}

@mcp.tool()
def mac_camera_stop() -> dict:
    """Apaga la cámara de ULTRON."""
    return vision.stop()

@mcp.tool()
def mac_camera_snapshot() -> Image | dict:
    """Toma una única imagen bajo petición. La imagen se devuelve a Qwen y no se guarda en disco."""
    cap = None
    try:
        if vision.cap is not None and vision.running:
            ok, frame = vision.cap.read()
        else:
            cap = cv2.VideoCapture(int(os.getenv("CAMERA_INDEX", "0")), cv2.CAP_AVFOUNDATION)
            if not cap.isOpened():
                cap.release()
                return {"ok": False, "error": "No se pudo abrir la cámara. Comprueba permisos de macOS."}
            ok, frame = cap.read()
        if not ok:
            return {"ok": False, "error": "La cámara no devolvió una imagen."}
        frame = cv2.resize(frame, (960, 540))
        ok, encoded = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
        if not ok:
            return {"ok": False, "error": "No se pudo codificar la imagen."}
        return Image(data=encoded.tobytes(), format="jpeg")
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        if cap is not None:
            cap.release()

@mcp.tool()
def ultron_tv_status() -> dict:
    """Comprueba conectividad TCP con la TV Hisense configurada. No envía comandos."""
    return tv_check()

if __name__ == "__main__":
    # FastMCP's Streamable HTTP endpoint is /mcp. Keep it bound to loopback.
    mcp.settings.host = os.getenv("ULTRON_MCP_HOST", "127.0.0.1")
    mcp.settings.port = int(os.getenv("ULTRON_MCP_PORT", "8001"))
    mcp.settings.streamable_http_path = "/mcp"
    mcp.run(transport="streamable-http")
