# VideoDiario Studio

Generador de videos animados diarios (9:16, 1:1 y 16:9) con **voces neuronales gratuitas en español** (Microsoft Edge TTS) y soporte opcional para APIs de pago (ElevenLabs / OpenAI).

## Usar voces neuronales GRATIS directo en la app (recomendado)

```bash
cd /home/antigravity/daily-video-studio
pip install -r requirements.txt
python3 server.py
```

Luego abre `http://localhost:8000` en tu navegador. En la pestaña **Voz**:
1. Elige una voz neuronal gratis en español (Ecuador, México, Colombia, Argentina, EE.UU. Latino o España).
2. Ajusta la velocidad si lo deseas.
3. Pulsa **Generar Voz Gratis (Edge TTS)**.

La narración se descarga al navegador, ajusta automáticamente la duración del video, sincroniza el resaltado karaoke por palabra (cuando la versión de `edge-tts` soporta `WordBoundary`) y baja la música de fondo al 25% durante la exportación HD.

## Usar sin servidor (solo HTML)

Puedes abrir `index.html` directamente en tu navegador y usar:
- **Copiar Guion** + generadores web gratis (**Kokoro Web** o **Edge TTS Online**) para bajar tu `.mp3` y arrastrarlo a la app.
- **Grabar Micrófono** directamente.
- **Leer Guion** con las voces gratis del navegador para probar ritmo.
- **API Opcional (ElevenLabs / OpenAI)** cuando decidas usar una clave propia.
