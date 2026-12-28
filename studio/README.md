# VideoDiario Studio

Generador de videos animados diarios (9:16, 1:1 y 16:9) integrado con **cuatro motores gratuitos y open-source** más **envío automático a la bandeja de tu celular en TikTok**:

1. **HyperFrames** (`npm install -g hyperframes`) — Animación determinista de composiciones HTML/CSS/SVG + GSAP a MP4 (`/api/animate`)
2. **FFmpeg** (`sudo apt-get install -y ffmpeg`) — Recorte preciso y codificación de video/audio (`/api/cut`)
3. **Whisper** (`pip install faster-whisper`) — Subtítulos automáticos SRT/VTT y tiempos por palabra (`/api/subtitles`)
4. **Edge TTS** (`pip install edge-tts`) — Voces neuronales gratuitas en español con marcas karaoke (`/api/tts`)
5. **TikTok Inbox API (`v2`)** (`tiktok_client.py`) — Sube el MP4 directo como borrador a la app de TikTok en tu celular (`/api/tiktok/upload`) para publicarlo **100% público** con 1 toque.

---

## Cómo conectar tu cuenta de TikTok (Opción 1: Bandeja al Celular)

1. Entra a [TikTok for Developers](https://developers.tiktok.com/apps/) → **Connect an app** (tipo **Web**).
2. En **Basic Information**, pega estas URLs HTTPS ya publicadas en tu GitHub Pages:
   - **Terms of Service URL:** `https://adrianlopez12.github.io/videos-diarios/terms.html`
   - **Privacy Policy URL:** `https://adrianlopez12.github.io/videos-diarios/privacy.html`
   - **Web / Desktop URL:** `https://adrianlopez12.github.io/videos-diarios/`
3. En **Add Products**, agrega:
   - **Login Kit** → en **Redirect URI** pega exactamente:
     `https://adrianlopez12.github.io/videos-diarios/tiktok-callback.html`
   - **Content Posting API** → activa el permiso (scope) `video.upload` (y `user.info.basic`).
4. Si usas **Sandbox** para empezar al instante sin revisión, agrega tu usuario de TikTok en **Target Users**.
5. Copia tu **Client Key** y **Client Secret** y vincúlalo desde la pestaña **TikTok** en `http://localhost:8000` (o por consola con `tiktok_client.py`).

### Uso por consola (CLI)

```bash
# 1. Guardar llaves localmente (~/.config/videodiario/tiktok_auth.json, permisos 0600)
python3 studio/tiktok_client.py configure --client-key "TU_CLIENT_KEY" --client-secret "TU_CLIENT_SECRET"

# 2. Obtener el link OAuth para autorizar tu cuenta de TikTok
python3 studio/tiktok_client.py auth-url

# 3. Pegar el código o URL devuelta tras aceptar
python3 studio/tiktok_client.py exchange "CODIGO_DEVUELTO"

# 4. Subir cualquier MP4 directo a la bandeja de tu celular en TikTok
python3 studio/tiktok_client.py upload videos/avengers_doomsday_5_datos.mp4
```

En segundos recibirás una notificación en la app de **TikTok → Bandeja de entrada → Notificaciones del sistema**: tocas el borrador, pegas tu descripción/audio si quieres y pulsas **Publicar**.

---

## Instalación y ejecución local

```bash
cd studio
sudo apt-get install -y ffmpeg
pip install -r requirements.txt
npm install -g hyperframes
python3 server.py
```

## Endpoints locales

| Ruta | Motor | Descripción |
| --- | --- | --- |
| `GET /api/health` | Todos | Estado de `edge_tts`, `ffmpeg`, `whisper`, `hyperframes` y `tiktok_connected` |
| `POST /api/tts` | Edge TTS | Genera audio MP3 en español con marcas de tiempo por palabra |
| `POST /api/cut` | FFmpeg | Recorta video o audio entre `start` y `end` (en segundos) |
| `POST /api/subtitles` | Whisper | Transcribe audio/video y devuelve JSON, `srt` y `vtt` |
| `POST /api/animate` | HyperFrames | Genera y renderiza una composición animada HTML a MP4 |
| `GET /api/tiktok/status` | TikTok v2 | Estado de conexión OAuth y lista de MP4 disponibles en `/videos` |
| `POST /api/tiktok/upload` | TikTok v2 | Sube un MP4 como borrador a la bandeja de entrada del celular |
