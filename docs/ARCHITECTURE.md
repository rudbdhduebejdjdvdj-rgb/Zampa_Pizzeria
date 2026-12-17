# ULTRON — arquitectura objetivo

## Principio

ULTRON es un único asistente local con módulos especializados. Qwen es el cerebro conversacional; los módulos ofrecen capacidades concretas mediante interfaces internas y herramientas MCP. No se crean varios asistentes ni se duplica Ollama.

## Arquitectura

```text
Mac (runtime local)
├── ULTRON Core (FastAPI, proceso principal)
│   ├── Conversation Manager ── Ollama / Qwen
│   ├── Voice Service
│   │   ├── Wake-word detector ("Ultron", modelo personalizado)
│   │   ├── Speaker verification (perfil local, solo comodidad)
│   │   ├── Speech-to-text (Whisper local)
│   │   └── Text-to-speech (macOS say inicialmente)
│   ├── Vision Service
│   │   ├── Mac camera client
│   │   ├── iPhone camera client (PWA en HTTPS)
│   │   ├── MediaPipe Gesture Recognizer
│   │   └── MediaPipe Pose Landmarker / tracking
│   ├── Device Service
│   │   └── Hisense VIDAA adapter (solo tras validar protocolo)
│   ├── Automation Engine (reglas explícitas y confirmaciones)
│   └── Memory Store (SQLite, local y controlable)
├── MCP Server (puente de herramientas para Qwen Chat)
├── Web/PWA (panel y cliente de cámara/micrófono)
└── ESP32 terminal (proyecto separado; nunca reutilizar la placa del dron)
```

## Contratos entre módulos

- **Core:** coordina sesiones, permisos, eventos y confirmaciones. El historial conversacional se conserva en SQLite local (últimos 40 mensajes) y se puede borrar desde la UI. No es memoria semántica a largo plazo.
- **Voice:** el primer flujo implementado es pulsar-para-hablar desde el panel, transcribir localmente con faster-whisper y responder mediante Qwen + `say`. La futura capa de wake word emitirá `wake_detected`; el detector no ejecutará acciones domésticas por sí solo.
- **Vision:** recibe frames efímeros y emite detecciones estructuradas con timestamp, fuente y confianza. No guarda vídeo por defecto.
- **Gestures:** el panel web integra MediaPipe Tasks Gesture Recognizer con su modelo preentrenado; opcionalmente puede activar Pose Landmarker Lite. El procesamiento se ejecuta en el navegador y los frames no se envían al servidor. Las etiquetas disponibles son las del modelo; un gesto no soportado no se inventa.
- **Devices:** cada adaptador declara capacidades reales. La comprobación TCP de la TV no equivale a emparejamiento VIDAA ni demuestra que los comandos funcionen.
- **Automations:** solo ejecuta acciones incluidas en una lista permitida. Las acciones sensibles requieren confirmación explícita.
- **MCP:** expone las mismas capacidades autorizadas del Core a Qwen Chat; no duplica el cerebro ni expone ejecución arbitraria de terminal.

## Voz y palabra de activación

El detector de "Ultron" requiere un modelo de wake word entrenado para esa palabra. No se debe presentar un detector genérico ("Alexa", "hey jarvis", etc.) como si reconociera "Ultron". Hasta disponer del modelo correcto, la activación será manual o mediante una sesión de prueba claramente indicada.

La verificación de hablante es probabilística y no es autenticación fuerte: puede fallar y no protege frente a grabaciones o imitaciones. No autoriza compras, cerraduras ni otras acciones sensibles.

## Mac + iPhone

- El Mac es el host y ejecuta Ollama, Qwen y los servicios locales.
- La cámara del Mac se captura localmente.
- El iPhone actúa como cliente PWA y transmite frames/audio solo tras permiso explícito.
- Para acceder desde el iPhone se necesita HTTPS en la red local, autenticación por token y controles de sesión. No se debe cambiar el servidor a `0.0.0.0` ni abrir puertos al router como atajo.
- Las capturas se procesan en memoria y se descartan salvo que el usuario active expresamente una función de guardado.

## Estado actual verificado en el repositorio

- FastAPI + panel web básico: implementados.
- Chat con Ollama/Qwen: implementado en `ultron/app.py`.
- Voz de salida con `say`: implementada.
- MCP Streamable HTTP en loopback: implementado.
- Herramientas de diagnóstico de Mac, micrófono, cámara y nivel de audio: implementadas en MCP.
- Gestos: MediaPipe Gesture Recognizer integrado en el cliente web; categorías limitadas al modelo oficial. Pose Landmarker Lite disponible como opción de mayor carga. Requiere descargar WASM/modelos la primera vez y probar permisos/carga en el Mac real.
- Cámara OpenCV del servidor: seguimiento básico de movimiento, sin clasificación.
- Hisense: comprobación TCP solamente; protocolo y comandos aún no validados.
- Historial de conversación SQLite: implementado; memoria semántica a largo plazo: pendiente.\n- Wake word "Ultron", escucha continua, verificación de voz y cliente iPhone: pendientes.

## Reglas de implementación

1. Mantener Ollama y el modelo Qwen existentes; no instalar otra instancia.
2. Mantener el MCP como puente opcional para Qwen Chat y el Core como runtime doméstico.
3. No duplicar dependencias grandes sin necesidad. Instalar cada módulo por fases.
4. Cada fase incluye pruebas automatizadas y una prueba manual en el Mac antes de declararse terminada.
5. No publicar secretos, tokens, audio, embeddings de voz ni imágenes privadas en GitHub.
6. No declarar una capacidad como funcional hasta que exista código, prueba y resultado observado.
