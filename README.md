# ULTRON

Asistente doméstico local para macOS. El objetivo es un único sistema coordinado: Qwen local como cerebro, voz, visión, cámaras Mac/iPhone, gestos mediante modelos existentes, domótica Hisense y automatizaciones.

## Estado real

- **Core y panel:** FastAPI local en `ultron/app.py`, panel web en `web/`.
- **Cerebro:** Ollama + modelo Qwen local; modelo por defecto `qwen3:0.6b`.
- **Voz:** salida con macOS `say`; conversación por micrófono en modo pulsar-para-hablar con Whisper local opcional.
- **MCP:** servidor Streamable HTTP para Qwen Chat en `http://127.0.0.1:8001/mcp`.
- **Visión:** MediaPipe Gesture Recognizer reconoce sus categorías preentrenadas desde la cámara del navegador; Pose Landmarker Lite es opcional. OpenCV servidor conserva detección de movimiento básico. El navegador descarga WASM/modelos la primera vez; los frames se procesan localmente y no se envían al backend.
- **Hisense VIDAA:** diagnóstico TCP únicamente. No se envían comandos porque el protocolo/emparejamiento del modelo no está validado.

### Funciones pendientes

No están implementadas todavía la palabra de activación "Ultron", escucha continua, identificación del hablante, cliente iPhone simultáneo ni control VIDAA real. El historial de chat sí se guarda localmente en SQLite y se puede borrar desde el panel; todavía no existe memoria semántica de largo plazo. El modelo MediaPipe reconoce únicamente sus categorías preentrenadas: puño cerrado, palma abierta, señalar hacia arriba, pulgar arriba/abajo, victoria e I Love You.

## Instalar o reparar dependencias

Requisitos: macOS, Python 3.11–3.13 y Ollama instalado.

```bash
bash scripts/install_mac.sh
```

El instalador conserva el entorno `.venv` existente y no reinstala Ollama. Si necesitas activar también el micrófono con Whisper local:

```bash
ULTRON_INSTALL_VOICE=1 bash scripts/install_mac.sh
```

La primera transcripción descarga el modelo Whisper `tiny` en `models/whisper/`. La primera sesión de visión descarga los componentes WASM y modelos oficiales de MediaPipe desde sus servidores.

## Actualizar una instalación existente

Desde la carpeta del proyecto:

```bash
bash scripts/update_mac.sh
```

El actualizador descarga la rama `ultron/integrated-architecture`, conserva `.env` y `.venv`, y actualiza las dependencias principales. Si quieres actualizar también Whisper:

```bash
ULTRON_INSTALL_VOICE=1 bash scripts/update_mac.sh
```

Si detecta cambios locales, los guarda temporalmente en `git stash`, actualiza y trata de restaurarlos. Si hay conflictos, la copia permanece en el stash; no la borres hasta resolverlos.

## Iniciar ULTRON

Primero abre Ollama en el Mac y comprueba que tienes el modelo configurado:

```bash
ollama list
```

Después, desde la carpeta ULTRON:

```bash
bash scripts/start_ultron.sh
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000). Para detener ULTRON, vuelve a la terminal y pulsa `Ctrl+C`.

El servidor MCP es opcional y solo hace falta si quieres conectar las herramientas a Qwen Chat. En otra terminal:

```bash
bash scripts/run_mcp.sh
```

URL MCP: `http://127.0.0.1:8001/mcp`.

## Diagnóstico

`GET /api/status` informa del estado real de Core, Ollama/modelo, voz opcional, cámara y conectividad TCP de la TV. Que la TV responda por TCP no significa que el protocolo VIDAA esté validado.

## Seguridad y privacidad

- Mantén los servicios ligados a `127.0.0.1` durante desarrollo.
- No abras puertos del router ni expongas el panel/MCP a Internet.
- El iPhone necesitará una futura conexión HTTPS/WSS autenticada; no uses `0.0.0.0` como atajo.
- Cámara y micrófono requieren permisos explícitos e indicadores visibles.
- El audio se procesa localmente y el archivo temporal de la petición se elimina al terminar.
- La verificación de hablante, cuando se añada, no será autenticación fuerte.
- No se permite ejecución arbitraria de terminal ni acciones domésticas sensibles sin confirmación.
- Los perfiles de voz, grabaciones, capturas y modelos descargados no se suben a GitHub.

## Arquitectura y fases

- [Arquitectura objetivo](docs/ARCHITECTURE.md)
- [Plan de implementación y criterios de aceptación](docs/ROADMAP.md)

La ESP32 del dron no se reutiliza. La futura terminal física usará una placa independiente.
