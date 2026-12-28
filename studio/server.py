#!/usr/bin/env python3
"""Servidor local gratuito para VideoDiario Studio.

Motores integrados:
  - Microsoft Edge TTS  -> Voz neuronal en español (/api/tts)
  - Faster-Whisper      -> Subtítulos automáticos SRT/VTT y tiempos por palabra (/api/subtitles)
  - FFmpeg              -> Recorte y codificación de video/audio (/api/cut)
  - HyperFrames         -> Animación de composiciones HTML a MP4 (/api/animate)

Instalación:
    pip install -r requirements.txt
    sudo apt-get install -y ffmpeg
    npm install -g hyperframes

Ejecución:
    python3 server.py

Luego abre http://localhost:8000 en tu navegador.
"""

import asyncio
import base64
import html
import json
import os
import shutil
import subprocess
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

try:
    import edge_tts
    HAS_EDGE_TTS = True
except ImportError:
    HAS_EDGE_TTS = False

try:
    from faster_whisper import WhisperModel
    HAS_WHISPER = True
except ImportError:
    HAS_WHISPER = False

HAS_FFMPEG = shutil.which("ffmpeg") is not None
HAS_HYPERFRAMES = shutil.which("hyperframes") is not None

DEFAULT_VOICE = "es-EC-AndreaNeural"
PORT = int(os.environ.get("PORT", "8000"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

_whisper_cache = {}


def get_whisper_model(model_name: str = "base"):
    allowed = {"tiny", "base", "small"}
    if model_name not in allowed:
        model_name = "base"
    if model_name not in _whisper_cache:
        _whisper_cache[model_name] = WhisperModel(
            model_name,
            device="cpu",
            compute_type="int8",
        )
    return _whisper_cache[model_name]


def format_ts_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_ts_vtt(sec: float) -> str:
    return format_ts_srt(sec).replace(",", ".")


def build_srt(segments) -> str:
    lines = []
    for i, seg in enumerate(segments, start=1):
        lines.append(str(i))
        lines.append(f"{format_ts_srt(seg['start'])} --> {format_ts_srt(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def build_vtt(segments) -> str:
    lines = ["WEBVTT", ""]
    for seg in segments:
        lines.append(f"{format_ts_vtt(seg['start'])} --> {format_ts_vtt(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    return "\n".join(lines).strip() + "\n"


async def synthesize_with_timestamps(text: str, voice: str, rate: str, pitch: str):
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )
    audio_bytes = bytearray()
    words = []
    async for chunk in communicate.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_bytes.extend(chunk.get("data", b""))
        elif ctype == "WordBoundary":
            offset_sec = chunk.get("offset", 0) / 10_000_000.0
            dur_sec = chunk.get("duration", 0) / 10_000_000.0
            words.append({
                "text": chunk.get("text", ""),
                "start": round(offset_sec, 3),
                "end": round(offset_sec + dur_sec, 3),
            })
    return bytes(audio_bytes), words


def build_hyperframes_html(title: str, subtitle: str, body: str, duration: float, width: int, height: int, bg_color: str, accent: str) -> str:
    safe_title = html.escape(title or "VideoDiario Studio")
    safe_sub = html.escape(subtitle or "")
    safe_body = html.escape(body or "")
    dur = max(1.0, min(120.0, float(duration)))
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={width}, initial-scale=1.0" />
  <title>{safe_title}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      background: {bg_color};
      color: #f8f6f0;
      font-family: "Liberation Sans", system-ui, -apple-system, sans-serif;
    }}
    .stage {{
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
      text-align: center;
      padding: 8%;
      background: radial-gradient(circle at 50% 35%, rgba(240,185,90,0.18), transparent 62%), {bg_color};
    }}
    .kicker {{
      font-size: {max(18, width // 42)}px;
      letter-spacing: 0.24em;
      text-transform: uppercase;
      color: {accent};
      margin-bottom: 24px;
      opacity: 0;
      animation: fadeUp 0.9s ease-out 0.15s forwards;
    }}
    h1 {{
      font-family: "Liberation Serif", Georgia, serif;
      font-size: {max(40, width // 14)}px;
      line-height: 1.08;
      margin-bottom: 28px;
      opacity: 0;
      animation: fadeUp 1.0s ease-out 0.35s forwards;
    }}
    .divider {{
      width: 180px;
      height: 3px;
      background: {accent};
      margin: 0 auto 30px;
      transform: scaleX(0);
      animation: growX 0.9s ease-out 0.6s forwards;
    }}
    p {{
      max-width: 82%;
      font-size: {max(22, width // 34)}px;
      line-height: 1.48;
      color: #e6e2d6;
      opacity: 0;
      animation: fadeUp 1.0s ease-out 0.85s forwards;
    }}
    .bar {{
      position: absolute;
      left: 8%;
      right: 8%;
      bottom: 7%;
      height: 6px;
      background: rgba(255,255,255,0.16);
      border-radius: 99px;
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      width: 0%;
      background: {accent};
      animation: progress {dur:.2f}s linear forwards;
    }}
    @keyframes fadeUp {{
      from {{ opacity: 0; transform: translateY(28px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes growX {{
      from {{ transform: scaleX(0); }}
      to {{ transform: scaleX(1); }}
    }}
    @keyframes progress {{
      from {{ width: 0%; }}
      to {{ width: 100%; }}
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-width="{width}" data-height="{height}" data-start="0" data-duration="{dur:.2f}" class="stage">
    <div data-start="0" data-duration="{dur:.2f}" class="kicker">{safe_sub}</div>
    <h1 data-start="0" data-duration="{dur:.2f}">{safe_title}</h1>
    <div class="divider"></div>
    <p data-start="0.4" data-duration="{max(0.5, dur - 0.4):.2f}">{safe_body}</p>
    <div class="bar"><div class="bar-fill"></div></div>
  </div>
</body>
</html>
"""


class StudioHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self._send_json(200, {"ok": True})

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            self._send_json(200, {
                "ok": True,
                "edge_tts": HAS_EDGE_TTS,
                "ffmpeg": HAS_FFMPEG,
                "whisper": HAS_WHISPER,
                "hyperframes": HAS_HYPERFRAMES,
                "engine": "edge-tts",
            })
            return
        if self.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/tts":
            return self._handle_tts()
        if path == "/api/cut":
            return self._handle_cut()
        if path == "/api/subtitles":
            return self._handle_subtitles()
        if path == "/api/animate":
            return self._handle_animate()
        self._send_json(404, {"error": "Ruta no encontrada"})

    def _handle_tts(self):
        if not HAS_EDGE_TTS:
            self._send_json(503, {"error": "edge-tts no está instalado. Ejecuta: pip install edge-tts"})
            return
        try:
            data = self._read_json()
            text = str(data.get("text", "")).strip()
            if not text:
                self._send_json(400, {"error": "El texto del guion está vacío."})
                return
            voice = str(data.get("voice", DEFAULT_VOICE)).strip() or DEFAULT_VOICE
            rate = str(data.get("rate", "+0%")).strip() or "+0%"
            pitch = str(data.get("pitch", "+0Hz")).strip() or "+0Hz"
            audio_data, words = asyncio.run(synthesize_with_timestamps(text, voice, rate, pitch))
            self._send_json(200, {
                "audio_base64": base64.b64encode(audio_data).decode("ascii"),
                "mime": "audio/mpeg",
                "voice": voice,
                "words": words,
            })
        except Exception as exc:
            self._send_json(500, {"error": f"Error generando voz: {exc}"})

    def _handle_cut(self):
        if not HAS_FFMPEG:
            self._send_json(503, {"error": "ffmpeg no está instalado en el sistema."})
            return
        try:
            data = self._read_json()
            b64_in = data.get("media_base64", "")
            if not b64_in:
                self._send_json(400, {"error": "Falta media_base64 para recortar."})
                return
            ext = str(data.get("ext", ".mp4"))
            if not ext.startswith("."):
                ext = "." + ext
            start = max(0.0, float(data.get("start", 0.0)))
            end = float(data.get("end", 0.0))
            if end <= start:
                self._send_json(400, {"error": "El tiempo final debe ser mayor que el inicial."})
                return

            with tempfile.TemporaryDirectory() as tmp:
                in_path = os.path.join(tmp, f"in{ext}")
                out_ext = ".mp3" if ext.lower() in (".mp3", ".wav", ".m4a", ".ogg") else ".mp4"
                out_path = os.path.join(tmp, f"cut{out_ext}")
                with open(in_path, "wb") as f:
                    f.write(base64.b64decode(b64_in))

                cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-to", str(end), "-i", in_path]
                if out_ext == ".mp3":
                    cmd.extend(["-c:a", "libmp3lame", "-b:a", "192k", out_path])
                    mime = "audio/mpeg"
                else:
                    cmd.extend([
                        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart",
                        out_path,
                    ])
                    mime = "video/mp4"
                subprocess.check_call(cmd)
                with open(out_path, "rb") as f:
                    out_bytes = f.read()
                self._send_json(200, {
                    "media_base64": base64.b64encode(out_bytes).decode("ascii"),
                    "mime": mime,
                    "ext": out_ext,
                    "size": len(out_bytes),
                    "duration": round(end - start, 3),
                })
        except Exception as exc:
            self._send_json(500, {"error": f"Error recortando con FFmpeg: {exc}"})

    def _handle_subtitles(self):
        if not HAS_WHISPER:
            self._send_json(503, {"error": "faster-whisper no está instalado. Ejecuta: pip install faster-whisper"})
            return
        try:
            data = self._read_json()
            b64_in = data.get("media_base64", "")
            if not b64_in:
                self._send_json(400, {"error": "Falta media_base64 para transcribir."})
                return
            ext = str(data.get("ext", ".mp3"))
            if not ext.startswith("."):
                ext = "." + ext
            language = str(data.get("language", "es")).strip() or "es"
            model_name = str(data.get("model", "base")).strip() or "base"

            with tempfile.TemporaryDirectory() as tmp:
                in_path = os.path.join(tmp, f"in{ext}")
                with open(in_path, "wb") as f:
                    f.write(base64.b64decode(b64_in))

                model = get_whisper_model(model_name)
                if HAS_FFMPEG:
                    import numpy as np
                    raw_pcm = subprocess.check_output([
                        "ffmpeg", "-v", "error", "-i", in_path,
                        "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000", "-"
                    ])
                    audio_input = np.frombuffer(raw_pcm, dtype=np.float32)
                else:
                    audio_input = in_path
                seg_iter, info = model.transcribe(audio_input, language=language, word_timestamps=True)
                segments = []
                words = []
                full_text = []
                for seg in seg_iter:
                    txt = seg.text.strip()
                    full_text.append(txt)
                    segments.append({
                        "start": round(seg.start, 3),
                        "end": round(seg.end, 3),
                        "text": txt,
                    })
                    if seg.words:
                        for w in seg.words:
                            words.append({
                                "text": w.word.strip(),
                                "start": round(w.start, 3),
                                "end": round(w.end, 3),
                            })

                self._send_json(200, {
                    "language": info.language,
                    "text": " ".join(full_text).strip(),
                    "segments": segments,
                    "words": words,
                    "srt": build_srt(segments),
                    "vtt": build_vtt(segments),
                })
        except Exception as exc:
            self._send_json(500, {"error": f"Error generando subtítulos con Whisper: {exc}"})

    def _handle_animate(self):
        if not HAS_HYPERFRAMES:
            self._send_json(503, {"error": "hyperframes CLI no está instalado. Ejecuta: npm install -g hyperframes"})
            return
        try:
            data = self._read_json()
            title = str(data.get("title", "VideoDiario Studio"))
            subtitle = str(data.get("subtitle", "HISTORIA ANIMADA"))
            body = str(data.get("script", ""))
            duration = float(data.get("duration", 6.0))
            width = int(data.get("width", 1080))
            height = int(data.get("height", 1920))
            bg_color = str(data.get("bg_color", "#0b1120"))
            accent = str(data.get("accent", "#f0b95a"))

            comp_html = build_hyperframes_html(title, subtitle, body, duration, width, height, bg_color, accent)
            if not data.get("render", True):
                self._send_json(200, {"ok": True, "html": comp_html, "rendered": False})
                return

            with tempfile.TemporaryDirectory() as tmp:
                comp_dir = os.path.join(tmp, "comp")
                os.makedirs(comp_dir, exist_ok=True)
                with open(os.path.join(comp_dir, "index.html"), "w", encoding="utf-8") as f:
                    f.write(comp_html)
                out_mp4 = os.path.join(tmp, "out.mp4")
                res = subprocess.run(
                    ["hyperframes", "render", comp_dir, "-o", out_mp4],
                    capture_output=True,
                    text=True,
                    timeout=180,
                )
                if res.returncode != 0 or not os.path.exists(out_mp4):
                    self._send_json(500, {
                        "error": "No se pudo renderizar con HyperFrames (revisa que Chromium/Playwright esté disponible).",
                        "details": (res.stderr or res.stdout)[-1000:],
                        "html": comp_html,
                    })
                    return
                with open(out_mp4, "rb") as f:
                    out_bytes = f.read()
                self._send_json(200, {
                    "ok": True,
                    "rendered": True,
                    "video_base64": base64.b64encode(out_bytes).decode("ascii"),
                    "mime": "video/mp4",
                    "size": len(out_bytes),
                    "html": comp_html,
                })
        except Exception as exc:
            self._send_json(500, {"error": f"Error en HyperFrames: {exc}"})

    def log_message(self, format, *args):
        print(f"[VideoDiario] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    print(f"VideoDiario Studio iniciado en http://localhost:{PORT}")
    print(f"  - Edge TTS (voz):          {'ACTIVO' if HAS_EDGE_TTS else 'no instalado'}")
    print(f"  - FFmpeg (recorte):        {'ACTIVO' if HAS_FFMPEG else 'no instalado'}")
    print(f"  - Whisper (subtítulos):    {'ACTIVO' if HAS_WHISPER else 'no instalado'}")
    print(f"  - HyperFrames (animación): {'ACTIVO' if HAS_HYPERFRAMES else 'no instalado'}")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), StudioHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
