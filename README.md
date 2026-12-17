# ULTRON
Asistente doméstico local para macOS. Primera base de desarrollo: chat con Ollama/Qwen, voz local de salida, visión clásica OpenCV, automatizaciones y diagnóstico de Hisense VIDAA.

## Estado real de esta versión
- Chat: funcional si Ollama está instalado, activo y tiene descargado el modelo configurado.
- Voz de salida: usa `say` integrado en macOS.
- Cámara: seguimiento clásico del mayor contorno en movimiento con OpenCV; no usa IA, no identifica personas y no graba.
- VIDAA: comprueba TCP en 192.168.0.156:36669. La conexión al puerto no demuestra que el protocolo esté emparejado. No envía comandos a la TV hasta validar modelo y protocolo.
- Micrófono/STT, entrenador de gestos, editor visual y ESP32: siguientes fases, con estructura preparada.

## Instalación en Mac
Requisitos: macOS, Python 3.11+, Ollama y un modelo Qwen pequeño (para 8 GB RAM empieza por qwen3:0.6b si ya lo tienes).

```bash
git clone https://github.com/rudbdhduebejdjdvdj-rgb/Zampa_Pizzeria.git ultron
cd ultron
bash scripts/install_mac.sh
ollama list
ollama pull qwen3:0.6b
bash scripts/run.sh
```
Abre http://127.0.0.1:8000

Edita `.env` para cambiar modelo, IP de TV o cámara. El servidor escucha solo en localhost.

## Uso
1. Escribe al chat del panel: la conversación se mantiene en memoria mientras el proceso siga activo.
2. Pulsa «Leer última respuesta» para probar la voz de macOS.
3. Comprueba VIDAA para verificar conectividad.
4. Activa la cámara manualmente. OpenCV analiza movimiento en el propio Mac; puede confundir sombras, mascotas y objetos.

## Arquitectura
`ultron/app.py` contiene la API y los módulos iniciales; `web/` es el panel; `config/` contiene reglas y gestos; `esp32/` está separada para la futura terminal física.

## Seguridad
No publiques PIN, claves ni tokens. No expongas Ollama ni el panel a Internet. La cámara no guarda imágenes. No conectes acciones domésticas sensibles sin confirmaciones. La ESP32 del dron no se reutiliza.

## Próximas fases
1. Validar Qwen y el chat.
2. Añadir captura de micrófono y transcripción local continua.
3. Crear el entrenador de gestos personalizados y calibrarlo con la cámara real.
4. Identificar el modelo comercial Hisense y completar emparejamiento/control VIDAA.
5. Crear el editor visual tipo Atajos.
6. Incorporar una ESP32-S3 independiente con micrófono, altavoz y pantalla.
