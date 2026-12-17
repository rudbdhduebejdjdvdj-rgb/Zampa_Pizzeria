# ULTRON — plan de implementación

Este plan convierte la arquitectura en entregas verificables. El orden evita mezclar problemas de audio, cámara, IA y domótica.

## Fase 0 — Base estable (prioridad inmediata)
- [x] Conservar FastAPI, panel web, Ollama/Qwen y MCP existentes.
- [x] Mantener el MCP limitado a localhost.
- [ ] Unificar configuración en variables/documento de configuración y evitar rutas absolutas.
- [ ] Añadir diagnóstico único de Core, Ollama/modelo, MCP, permisos y TV.
- [ ] Añadir pruebas de humo para endpoints y reglas de seguridad.

**Aceptación:** una orden de arranque inicia el Core; el panel muestra qué servicios están realmente disponibles; ningún estado se marca como listo si solo se ha comprobado el puerto.

## Fase 1 — Conversación por voz
- [x] Captura de micrófono desde el panel con inicio/parada explícitos y manejo de permisos del navegador.
- [x] Transcripción local con faster-whisper en modo pulsar-para-hablar (dependencia opcional).
- [x] Respuesta de Qwen por Ollama y lectura con TTS para el flujo pulsar-para-hablar.
- [ ] Historial de sesión y botón para borrar.
- [ ] Pruebas con español y ruido doméstico.

**Aceptación:** el flujo pulsar-para-hablar está implementado; falta probarlo en el Mac real con el micrófono y descargar el modelo Whisper. La escucha permanente queda para la fase 2.

## Fase 2 — Activación "Ultron" e identidad de voz
- [ ] Conseguir/entrenar un modelo real de wake word para "Ultron".
- [ ] Detector en segundo plano con buffer circular y botón físico/visual de silencio.
- [ ] Verificación de hablante local, inscripción voluntaria y borrado del perfil.
- [ ] Indicador visible cuando el micrófono está escuchando.
- [ ] No usar speaker matching como autenticación de acciones sensibles.

**Aceptación:** solo el modelo entrenado para "Ultron" activa la sesión; se puede pausar el micrófono y borrar el perfil de voz.

## Fase 3 — Visión y gestos con modelos existentes
- [x] Integrar MediaPipe Gesture Recognizer (modelo oficial de tarea) para sus clases soportadas en el navegador.
- [x] Integrar Pose Landmarker Lite opcional para seguimiento corporal en el navegador.
- [ ] Separar gestos estáticos de movimientos/desplazamientos; no fingir que un clasificador de manos reconoce swipes.
- [ ] Calibración y umbrales configurables; confianza mínima y opción de desactivar.
- [ ] No grabar ni guardar frames por defecto.

**Aceptación:** la UI muestra etiqueta y confianza con el modelo oficial; los gestos no soportados aparecen como no reconocidos. Pendiente de prueba física en el Mac y ajuste de rendimiento.

## Fase 4 — Cámara iPhone + Mac
- [ ] Cliente PWA para iPhone con permisos explícitos.
- [ ] Transporte local cifrado HTTPS/WSS, token de sesión y límite de frecuencia.
- [ ] Selector de fuente: Mac, iPhone o ambas.
- [ ] Procesamiento concurrente con colas acotadas para evitar consumir toda la RAM.
- [ ] Indicadores de cámara activa y botón de desconexión.

**Aceptación:** ambas cámaras pueden enviar frames a la vez en la red local, sin exponer el servicio a Internet.

## Fase 5 — Domótica Hisense
- [ ] Identificar firmware/servicio y protocolo VIDAA exacto del 50A7GQ.
- [ ] Validar emparejamiento y comandos no destructivos.
- [ ] Implementar adaptador con lista permitida, timeout y confirmación.
- [ ] Mantener diagnóstico TCP separado del estado de control real.

**Aceptación:** cada comando permitido se prueba en la TV real y se verifica su resultado.

## Fase 6 — Memoria, automatizaciones y terminal física
- [x] Historial conversacional SQLite local (últimos 40 mensajes) con borrado desde el panel.\n- [ ] Memoria semántica de largo plazo con inspección y edición.
- [ ] Automatizaciones con disparadores, condiciones, historial y confirmación.
- [ ] Panel visual para crear y probar reglas.
- [ ] ESP32 independiente como terminal opcional; no reutilizar la placa soldada al dron.

**Aceptación:** el historial conversacional ya es local y borrable. La memoria semántica y las automatizaciones seguirán pendientes hasta su implementación y prueba.

## Restricciones de recursos
El Mac tiene memoria limitada. Priorizar una sola inferencia pesada a la vez, frames reducidos, colas pequeñas y modelos ligeros. No cargar Whisper, SpeechBrain y varios modelos de visión simultáneamente sin medir RAM/CPU primero.
