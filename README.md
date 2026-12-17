# ULTRON

Asistente doméstico local para macOS. El objetivo es un único sistema coordinado: Qwen local como cerebro, voz, visión, cámaras Mac/iPhone, gestos mediante modelos existentes, domótica Hisense y automatizaciones.

## Qué existe hoy

- **Core web (FastAPI):** panel local y API en `ultron/app.py`.
- **Cerebro:** chat con Ollama; modelo por defecto `qwen3:0.6b`.
- **Voz:** salida con macOS `say` y conversación por micrófono en modo pulsar-para-hablar (Whisper local opcional). No hay escucha continua ni wake word todavía.
- **MCP:** servidor Streamable HTTP para Qwen Chat en `http://127.0.0.1:8001/mcp`.
- **Herramientas MCP:** estado del Mac, dispositivos de audio, comprobación del micrófono, nivel de audio temporal, voz de salida y cámara.
- **Visión actual:** OpenCV detecta movimiento básico. No identifica personas ni reconoce gestos de mano.
- **Hisense VIDAA:** solo se comprueba conectividad TCP a `192.168.0.156:36669`; esto no significa que la TV esté emparejada ni que los comandos funcionen.

## Lo que todavía NO está implementado

- Activación permanente con la palabra "Ultron". Hace falta un modelo de wake word entrenado para esa palabra; no se sustituye por un modelo genérico.
- Verificación de identidad por voz.
- Cámara del iPhone conectada simultáneamente con la del Mac.
- Reconocimiento de gestos con MediaPipe Gesture Recognizer y seguimiento corporal con Pose Landmarker.
- Control real de la TV mediante protocolo VIDAA validado.
- Memoria persistente y editor visual de automatizaciones.

No se debe presentar ninguna de estas funciones como terminada hasta tener implementación y pruebas reales.

## Instalación

Requisitos: macOS, Python 3.11+ y Ollama instalado.

```bash
git clone https://github.com/rudbdhduebejdjdvdj-rgb/Zampa_Pizzeria.git ULTRON
cd ULTRON
bash scripts/install_mac.sh
# Opcional: habilitar conversación por voz local (descarga Whisper tiny al primer uso)
source .venv/bin/activate && python -m pip install -r requirements-voice.txt
ollama list
```

No reinstales Ollama si ya está instalado. Usa el modelo Qwen pequeño que ya tengas descargado.

## Arranque

Panel y Core:

```bash
bash scripts/run.sh
```

Abre `http://127.0.0.1:8000`.

Servidor MCP (en otra terminal, solo si vas a conectarlo a Qwen Chat):

```bash
bash scripts/run_mcp.sh
```

URL MCP: `http://127.0.0.1:8001/mcp`. El MCP se liga a localhost.

## Configuración

- `.env` contiene configuración local y no debe subirse.
- `config/ultron.example.yaml` documenta la configuración objetivo; algunas claves son futuras y todavía no las consume el código.
- No publiques tokens, contraseñas, grabaciones, embeddings de voz ni capturas privadas.

## Arquitectura y fases

Consulta:
- [Arquitectura objetivo](docs/ARCHITECTURE.md)
- [Plan de implementación y criterios de aceptación](docs/ROADMAP.md)

El orden de desarrollo es: base estable → voz → wake word e identidad → visión/gestos → iPhone + Mac → VIDAA → memoria y automatizaciones.

## Seguridad

- Mantén los servidores ligados a `127.0.0.1` durante desarrollo.
- No abras puertos del router ni expongas el panel/MCP a Internet.
- El acceso desde iPhone requerirá HTTPS/WSS, autenticación y permisos explícitos; no se habilita cambiando el host a `0.0.0.0`.
- Cámara y micrófono deben mostrar indicadores visibles y poder apagarse.
- La verificación de hablante no es autenticación fuerte. Las acciones sensibles requieren confirmación independiente.
- No hay ejecución arbitraria de terminal.

## Hardware

La carpeta `esp32/` es para una futura terminal física independiente. La ESP32 del dron no se reutiliza.
