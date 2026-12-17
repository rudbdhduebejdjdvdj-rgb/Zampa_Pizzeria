# ULTRON

Asistente doméstico local para macOS. Incluye un panel web y un servidor MCP independiente para conectar herramientas locales a **Qwen Chat**.

## Integración con Qwen Chat

ULTRON MCP expone herramientas mediante **Streamable HTTP** en:

`http://127.0.0.1:8001/mcp`

Configuración en Qwen Chat:
- Nombre: `ULTRON`
- Descripción: `Herramientas locales del Mac: cámara, micrófono, audio, sistema y estado de TV.`
- Tipo: `Streamable HTTP`
- URL: `http://127.0.0.1:8001/mcp`

El servidor debe estar ejecutándose en el mismo Mac que Qwen Chat. La dirección 127.0.0.1 solo funciona desde ese Mac. Qwen decide cuándo invocar herramientas; el servidor MCP no inyecta mensajes en una conversación abierta ni sustituye el chat de Qwen.

## Herramientas MCP incluidas

- `mac_system_status`: versión del sistema, batería y memoria.
- `mac_audio_devices`: dispositivos de audio reconocidos por macOS.
- `mac_microphone_status`: dispositivos de entrada; no graba.
- `mac_microphone_level`: mide nivel durante 1-5 segundos y descarta el audio. No transcribe todavía.
- `mac_speak`: habla por los altavoces con `say`.
- `mac_get_volume` / `mac_set_volume`: volumen de salida.
- `mac_camera_status`, `mac_camera_start`, `mac_camera_stop`: control de cámara.
- `mac_camera_snapshot`: devuelve una imagen puntual a Qwen; no la guarda.
- `ultron_tv_status`: prueba conectividad TCP; no controla la TV.

## Instalación en Mac

Requisitos: macOS, Python 3.11+.

```bash
git clone https://github.com/rudbdhduebejdjdvdj-rgb/Zampa_Pizzeria.git ultron
cd ultron
bash scripts/install_mac.sh
```

El instalador crea un entorno virtual y descarga dependencias. No hace falta arrancar Ollama para usar las herramientas MCP.

## Arranque

Abre una terminal y ejecuta:

```bash
bash scripts/run_mcp.sh
```

Deja esa terminal abierta. En Qwen Chat añade la configuración anterior y conecta el servidor.

El panel web antiguo puede arrancarse en otra terminal con `bash scripts/run.sh` y abrirse en `http://127.0.0.1:8000`. Su chat Ollama es independiente; para conversar con Qwen Chat utiliza Qwen Chat.

## Cámara y micrófono

La primera vez, macOS puede pedir permisos a Terminal/Python. Si no aparece el aviso, revisa Ajustes del Sistema > Privacidad y seguridad > Cámara y Micrófono. La cámara solo se activa cuando Qwen invoca la herramienta correspondiente. El micrófono solo se mide cuando Qwen solicita `mac_microphone_level`; el audio se descarta al terminar. La transcripción de voz aún no está implementada.

## Seguridad y límites

- Servidor ligado a `127.0.0.1`; no lo expongas a Internet.
- No hay ejecución arbitraria de terminal ni acceso general a archivos.
- Cámara bajo petición, sin grabación continua ni almacenamiento de capturas.
- El test de la TV solo comprueba TCP; protocolo VIDAA y comandos no están validados.
- Si Qwen Chat se ejecuta en otro dispositivo, 127.0.0.1 no apunta al Mac servidor. No abras el MCP a la red sin añadir autenticación.

## Arquitectura

- `ultron/app.py`: API y panel web existentes.
- `ultron/mcp_server.py`: herramientas MCP de macOS.
- `web/`: interfaz.
- `config/`: reglas.
- `esp32/`: futura terminal física, separada del dron.
