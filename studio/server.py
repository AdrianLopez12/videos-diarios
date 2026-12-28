#!/usr/bin/env python3
"""Servidor local gratuito para VideoDiario Studio con Microsoft Edge TTS.

Instalación:
    pip install edge-tts

Ejecución:
    python3 server.py

Luego abre http://localhost:8000 en tu navegador.
"""

import asyncio
import base64
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

try:
    import edge_tts
    HAS_EDGE_TTS = True
except ImportError:
    HAS_EDGE_TTS = False

DEFAULT_VOICE = "es-EC-AndreaNeural"
PORT = int(os.environ.get("PORT", "8000"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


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
            # edge-tts reports offset/duration in 100-nanosecond ticks
            offset_sec = chunk.get("offset", 0) / 10_000_000.0
            dur_sec = chunk.get("duration", 0) / 10_000_000.0
            words.append({
                "text": chunk.get("text", ""),
                "start": round(offset_sec, 3),
                "end": round(offset_sec + dur_sec, 3),
            })
    return bytes(audio_bytes), words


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

    def do_OPTIONS(self):
        self._send_json(200, {"ok": True})

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/health":
            self._send_json(200, {
                "ok": True,
                "edge_tts": HAS_EDGE_TTS,
                "engine": "edge-tts",
            })
            return
        if self.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/tts":
            self._send_json(404, {"error": "Ruta no encontrada"})
            return

        if not HAS_EDGE_TTS:
            self._send_json(503, {
                "error": "edge-tts no está instalado. Ejecuta: pip install edge-tts"
            })
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            data = json.loads(raw.decode("utf-8"))

            text = str(data.get("text", "")).strip()
            if not text:
                self._send_json(400, {"error": "El texto del guion está vacío."})
                return

            voice = str(data.get("voice", DEFAULT_VOICE)).strip() or DEFAULT_VOICE
            rate = str(data.get("rate", "+0%")).strip() or "+0%"
            pitch = str(data.get("pitch", "+0Hz")).strip() or "+0Hz"

            audio_data, words = asyncio.run(
                synthesize_with_timestamps(text, voice, rate, pitch)
            )
            b64 = base64.b64encode(audio_data).decode("ascii")
            self._send_json(200, {
                "audio_base64": b64,
                "mime": "audio/mpeg",
                "voice": voice,
                "words": words,
            })
        except TypeError:
            # Older edge-tts versions without boundary kwarg fallback
            try:
                async def fallback():
                    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
                    buf = bytearray()
                    async for ch in comm.stream():
                        if ch.get("type") == "audio":
                            buf.extend(ch.get("data", b""))
                    return bytes(buf)

                audio_data = asyncio.run(fallback())
                b64 = base64.b64encode(audio_data).decode("ascii")
                self._send_json(200, {
                    "audio_base64": b64,
                    "mime": "audio/mpeg",
                    "voice": voice,
                    "words": [],
                })
            except Exception as inner_exc:
                self._send_json(500, {"error": f"Error generando voz: {inner_exc}"})
        except Exception as exc:
            self._send_json(500, {"error": f"Error generando voz: {exc}"})

    def log_message(self, format, *args):
        print(f"[VideoDiario] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    print(f"VideoDiario Studio iniciado en http://localhost:{PORT}")
    if not HAS_EDGE_TTS:
        print("AVISO: edge-tts no está instalado. Instálalo con: pip install edge-tts")
    else:
        print("Motor gratuito Microsoft Edge TTS: ACTIVO (con marcas de tiempo para karaoke)")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), StudioHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
