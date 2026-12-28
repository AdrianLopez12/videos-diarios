# VideoDiario Studio

Generador de videos animados diarios (9:16, 1:1 y 16:9) integrado con **cuatro motores gratuitos y open-source**:

1. **HyperFrames** (`npm install -g hyperframes`) — Animación determinista de composiciones HTML/CSS a MP4 (`/api/animate`)
2. **FFmpeg** (`sudo apt-get install -y ffmpeg`) — Recorte preciso y codificación de video/audio (`/api/cut`)
3. **Whisper** (`pip install faster-whisper`) — Subtítulos automáticos SRT/VTT y tiempos por palabra (`/api/subtitles`)
4. **Edge TTS** (`pip install edge-tts`) — Voces neuronales gratuitas en español con marcas karaoke (`/api/tts`)

## Instalación y ejecución

```bash
cd studio
sudo apt-get install -y ffmpeg
pip install -r requirements.txt
npm install -g hyperframes
python3 server.py
```

Luego abre `http://localhost:8000` en tu navegador. El servidor reportará el estado activo de cada motor en `GET /api/health`.

## Endpoints locales

| Ruta | Motor | Descripción |
| --- | --- | --- |
| `GET /api/health` | Todos | Estado de `edge_tts`, `ffmpeg`, `whisper` y `hyperframes` |
| `POST /api/tts` | Edge TTS | Genera audio MP3 en español con marcas de tiempo por palabra |
| `POST /api/cut` | FFmpeg | Recorta video o audio entre `start` y `end` (en segundos) |
| `POST /api/subtitles` | Whisper | Transcribe audio/video y devuelve JSON, `srt` y `vtt` |
| `POST /api/animate` | HyperFrames | Genera y renderiza una composición animada HTML a MP4 |

## Usar sin servidor (solo HTML)

También puedes abrir `index.html` directamente en tu navegador para usar el editor visual, **Grabar Micrófono**, **Leer Guion**, o **APIs opcionales**.
