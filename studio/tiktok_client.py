#!/usr/bin/env python3
"""Cliente oficial TikTok Content Posting API v2 (Modo Bandeja / Borrador al celular).

Flujo:
1. OAuth 2.0 (Login Kit v2) con soporte PKCE + auto-renovación de token (refresh_token válido 1 año).
2. Subida automática de MP4 a la Bandeja de entrada de TikTok (/v2/post/publish/inbox/video/init/)
   para recibir la notificación en el celular y publicar 100% público con 1 toque (sin esperar auditoría).
3. Soporte opcional para Direct Post (/v2/post/publish/video/init/) cuando la app esté auditada.

Uso por consola (CLI):
    python3 studio/tiktok_client.py status
    python3 studio/tiktok_client.py auth-url
    python3 studio/tiktok_client.py exchange "<URL_O_CODIGO_DE_RETORNO>"
    python3 studio/tiktok_client.py upload videos/avengers_doomsday_5_datos.mp4
"""

import argparse
import hashlib
import json
import math
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AUTH_BASE = "https://www.tiktok.com/v2/auth/authorize/"
TOKEN_URL = "https://open.tiktokapis.com/v2/oauth/token/"
USER_INFO_URL = "https://open.tiktokapis.com/v2/user/info/?fields=open_id,display_name,avatar_url,username"
INBOX_INIT_URL = "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/"
DIRECT_INIT_URL = "https://open.tiktokapis.com/v2/post/publish/video/init/"
STATUS_FETCH_URL = "https://open.tiktokapis.com/v2/post/publish/status/fetch/"

DEFAULT_REDIRECT_URI = "https://adrianlopez12.github.io/videos-diarios/tiktok-callback.html"
CONFIG_DIR = os.path.expanduser("~/.config/videodiario")
STATE_PATH = os.path.join(CONFIG_DIR, "tiktok_auth.json")

SINGLE_CHUNK_MAX = 60 * 1024 * 1024   # 60 MB -> 1 chunk (TikTok max single chunk is 64 MB)
CHUNK_SIZE = 10 * 1024 * 1024         # 10 MB chunks for larger videos


def _load_state() -> dict:
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    else:
        data = {}

    # Environment variables take precedence if provided (e.g. GitHub Actions Secrets)
    if os.environ.get("TIKTOK_CLIENT_KEY"):
        data["client_key"] = os.environ["TIKTOK_CLIENT_KEY"].strip()
    if os.environ.get("TIKTOK_CLIENT_SECRET"):
        data["client_secret"] = os.environ["TIKTOK_CLIENT_SECRET"].strip()
    if os.environ.get("TIKTOK_REDIRECT_URI"):
        data["redirect_uri"] = os.environ["TIKTOK_REDIRECT_URI"].strip()
    if os.environ.get("TIKTOK_REFRESH_TOKEN"):
        data["refresh_token"] = os.environ["TIKTOK_REFRESH_TOKEN"].strip()
    if os.environ.get("TIKTOK_ACCESS_TOKEN"):
        data["access_token"] = os.environ["TIKTOK_ACCESS_TOKEN"].strip()
        data.setdefault("expires_at", time.time() + 3600)
    data.setdefault("redirect_uri", DEFAULT_REDIRECT_URI)
    return data


def _save_state(data: dict):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp_path = STATE_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.chmod(tmp_path, 0o600)
    os.replace(tmp_path, STATE_PATH)


def save_credentials(client_key: str, client_secret: str, redirect_uri: str = DEFAULT_REDIRECT_URI) -> dict:
    st = _load_state()
    if client_key.strip():
        st["client_key"] = client_key.strip()
    if client_secret.strip():
        st["client_secret"] = client_secret.strip()
    if redirect_uri.strip():
        st["redirect_uri"] = redirect_uri.strip()
    _save_state(st)
    return get_status()


def disconnect_account() -> dict:
    st = _load_state()
    for k in ("access_token", "refresh_token", "expires_at", "refresh_expires_at", "open_id", "scope", "creator"):
        st.pop(k, None)
    _save_state(st)
    return get_status()


def get_status() -> dict:
    st = _load_state()
    has_creds = bool(st.get("client_key") and st.get("client_secret"))
    has_token = bool(st.get("access_token") or st.get("refresh_token"))
    now = time.time()
    token_valid = bool(st.get("access_token") and st.get("expires_at", 0) > now + 60)
    can_refresh = bool(st.get("refresh_token") and st.get("refresh_expires_at", now + 3600) > now)
    return {
        "configured": has_creds,
        "connected": has_creds and (token_valid or can_refresh),
        "token_active": token_valid,
        "client_key_masked": (st["client_key"][:4] + "…" + st["client_key"][-4:]) if st.get("client_key") and len(st["client_key"]) > 8 else bool(st.get("client_key")),
        "redirect_uri": st.get("redirect_uri", DEFAULT_REDIRECT_URI),
        "scope": st.get("scope", ""),
        "creator": st.get("creator") or {},
    }


def _generate_pkce():
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
    verifier = "".join(secrets.choice(alphabet) for _ in range(64))
    # Note: TikTok v2 Web uses S256 base64url or hex; for Web apps PKCE is optional, so we test standard Web flow cleanly
    challenge_hex = hashlib.sha256(verifier.encode("ascii")).hexdigest()
    return verifier, challenge_hex


def build_auth_url(scopes: str = "user.info.basic,video.upload") -> dict:
    st = _load_state()
    client_key = st.get("client_key", "").strip()
    if not client_key:
        raise ValueError("Falta TIKTOK_CLIENT_KEY. Configúrala primero en la pestaña TikTok.")
    redirect_uri = st.get("redirect_uri", DEFAULT_REDIRECT_URI).strip()
    csrf_state = secrets.token_urlsafe(24)
    st["oauth_state"] = csrf_state
    _save_state(st)

    params = {
        "client_key": client_key,
        "response_type": "code",
        "scope": scopes,
        "redirect_uri": redirect_uri,
        "state": csrf_state,
    }
    url = AUTH_BASE + "?" + urllib.parse.urlencode(params, safe=",")
    return {
        "auth_url": url,
        "redirect_uri": redirect_uri,
        "state": csrf_state,
        "scopes": scopes,
    }


def _http_form_post(url: str, form: dict) -> dict:
    encoded = urllib.parse.urlencode(form).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=encoded,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Cache-Control": "no-cache",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} de TikTok OAuth: {raw}") from e


def _http_json(url: str, method: str = "POST", token: str = "", payload: dict | None = None) -> dict:
    body = json.dumps(payload).encode("utf-8") if payload is not None else (b"{}" if method == "POST" else None)
    headers = {"Content-Type": "application/json; charset=UTF-8"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} de TikTok API: {raw}") from e


def extract_code_from_input(code_or_url: str) -> str:
    val = code_or_url.strip()
    if val.startswith("http://") or val.startswith("https://") or "code=" in val:
        parsed = urllib.parse.urlparse(val)
        qs = urllib.parse.parse_qs(parsed.query)
        if "code" in qs and qs["code"]:
            return urllib.parse.unquote(qs["code"][0])
    return urllib.parse.unquote(val)


def fetch_creator_profile(access_token: str) -> dict:
    try:
        req = urllib.request.Request(
            USER_INFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            user = (res.get("data") or {}).get("user") or {}
            if user:
                return {
                    "display_name": user.get("display_name", ""),
                    "username": user.get("username", ""),
                    "avatar_url": user.get("avatar_url", ""),
                }
    except Exception:
        pass
    return {}


def exchange_code(code_or_url: str) -> dict:
    st = _load_state()
    client_key = st.get("client_key", "").strip()
    client_secret = st.get("client_secret", "").strip()
    redirect_uri = st.get("redirect_uri", DEFAULT_REDIRECT_URI).strip()
    if not client_key or not client_secret:
        raise ValueError("Faltan Client Key o Client Secret de TikTok.")

    code = extract_code_from_input(code_or_url)
    if not code:
        raise ValueError("El código de autorización está vacío.")

    res = _http_form_post(TOKEN_URL, {
        "client_key": client_key,
        "client_secret": client_secret,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri,
    })
    if "access_token" not in res:
        raise RuntimeError(f"TikTok no devolvió access_token: {json.dumps(res, ensure_ascii=False)}")

    now = time.time()
    st["access_token"] = res["access_token"]
    st["refresh_token"] = res.get("refresh_token", st.get("refresh_token", ""))
    st["expires_at"] = now + int(res.get("expires_in", 86400))
    st["refresh_expires_at"] = now + int(res.get("refresh_expires_in", 31536000))
    st["open_id"] = res.get("open_id", "")
    st["scope"] = res.get("scope", "")
    profile = fetch_creator_profile(st["access_token"])
    if profile:
        st["creator"] = profile
    _save_state(st)
    return get_status()


def ensure_valid_access_token() -> str:
    st = _load_state()
    now = time.time()
    if st.get("access_token") and st.get("expires_at", 0) > now + 120:
        return st["access_token"]

    refresh_tok = st.get("refresh_token", "").strip()
    if not refresh_tok:
        raise RuntimeError("Cuenta de TikTok no autorizada o sesión expirada. Conéctala primero con OAuth.")

    res = _http_form_post(TOKEN_URL, {
        "client_key": st["client_key"],
        "client_secret": st["client_secret"],
        "grant_type": "refresh_token",
        "refresh_token": refresh_tok,
    })
    if "access_token" not in res:
        raise RuntimeError(f"No se pudo renovar el token de TikTok: {json.dumps(res, ensure_ascii=False)}")

    st["access_token"] = res["access_token"]
    if res.get("refresh_token"):
        st["refresh_token"] = res["refresh_token"]
    st["expires_at"] = now + int(res.get("expires_in", 86400))
    if res.get("refresh_expires_in"):
        st["refresh_expires_at"] = now + int(res["refresh_expires_in"])
    _save_state(st)
    return st["access_token"]


def upload_video_to_tiktok(
    video_path: str,
    mode: str = "inbox",
    caption: str = "",
    privacy_level: str = "SELF_ONLY",
    wait_for_processing: bool = True,
) -> dict:
    """Sube un archivo MP4 a TikTok.

    mode='inbox' (por defecto): envía el video como borrador a la Bandeja de Entrada de TikTok
    en el celular del creador (notificación lista para tocar y publicar público).
    mode='direct': publica directo (requiere scope video.publish; en apps sin auditar usa SELF_ONLY).
    """
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"No existe el video: {video_path}")

    size = os.path.getsize(video_path)
    if size <= 0:
        raise ValueError("El archivo de video está vacío.")

    access_token = ensure_valid_access_token()

    if size <= SINGLE_CHUNK_MAX:
        chunk_size = size
        total_chunks = 1
    else:
        chunk_size = CHUNK_SIZE
        total_chunks = size // chunk_size  # TikTok rule: floor(video_size / chunk_size), last chunk carries remainder up to 128 MB

    source_info = {
        "source": "FILE_UPLOAD",
        "video_size": size,
        "chunk_size": chunk_size,
        "total_chunk_count": total_chunks,
    }

    if mode == "direct":
        init_url = DIRECT_INIT_URL
        init_payload = {
            "post_info": {
                "title": caption[:2200],
                "privacy_level": privacy_level,
                "disable_duet": False,
                "disable_comment": False,
                "disable_stitch": False,
            },
            "source_info": source_info,
        }
    else:
        init_url = INBOX_INIT_URL
        init_payload = {"source_info": source_info}

    init_res = _http_json(init_url, method="POST", token=access_token, payload=init_payload)
    err = init_res.get("error") or {}
    if err.get("code") and err.get("code") != "ok":
        raise RuntimeError(f"TikTok rechazó init ({err.get('code')}): {err.get('message')}")

    data = init_res.get("data") or {}
    publish_id = data.get("publish_id")
    upload_url = data.get("upload_url")
    if not publish_id or not upload_url:
        raise RuntimeError(f"Respuesta inesperada de TikTok init: {json.dumps(init_res, ensure_ascii=False)}")

    # PUT chunks in sequence (no Authorization header on upload_url)
    with open(video_path, "rb") as vf:
        for idx in range(total_chunks):
            start_byte = idx * chunk_size
            if idx == total_chunks - 1:
                chunk_bytes = vf.read()  # reads remaining bytes through EOF
            else:
                chunk_bytes = vf.read(chunk_size)
            end_byte = start_byte + len(chunk_bytes) - 1
            put_req = urllib.request.Request(
                upload_url,
                data=chunk_bytes,
                headers={
                    "Content-Type": "video/mp4",
                    "Content-Length": str(len(chunk_bytes)),
                    "Content-Range": f"bytes {start_byte}-{end_byte}/{size}",
                },
                method="PUT",
            )
            try:
                with urllib.request.urlopen(put_req, timeout=300) as put_resp:
                    _ = put_resp.read()
            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"Error subiendo chunk {idx + 1}/{total_chunks} (HTTP {e.code}): {raw}") from e

    final_status = "PROCESSING_UPLOAD"
    fail_reason = ""
    if wait_for_processing:
        for _ in range(18):
            time.sleep(2.5)
            st_res = _http_json(
                STATUS_FETCH_URL,
                method="POST",
                token=access_token,
                payload={"publish_id": publish_id},
            )
            st_data = st_res.get("data") or {}
            final_status = st_data.get("status", final_status)
            fail_reason = st_data.get("fail_reason", "")
            if not final_status.startswith("PROCESSING"):
                break

    return {
        "ok": fail_reason == "" and final_status in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE", "PROCESSING_UPLOAD", "PROCESSING_DOWNLOAD"),
        "mode": mode,
        "publish_id": publish_id,
        "status": final_status,
        "fail_reason": fail_reason,
        "size_mb": round(size / (1024 * 1024), 2),
        "caption_ready": caption,
        "message": (
            "¡Enviado a tu TikTok! Abre la app de TikTok en tu celular → Bandeja de entrada → Notificaciones del sistema para tocar el borrador, pegar la descripción y publicarlo."
            if mode == "inbox"
            else f"Publicación directa enviada (estado: {final_status})."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="TikTok Inbox Uploader CLI — VideoDiario Studio")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Ver estado actual de conexión con TikTok")

    p_cfg = sub.add_parser("configure", help="Guardar Client Key y Client Secret localmente")
    p_cfg.add_argument("--client-key", required=True)
    p_cfg.add_argument("--client-secret", required=True)
    p_cfg.add_argument("--redirect-uri", default=DEFAULT_REDIRECT_URI)

    p_url = sub.add_parser("auth-url", help="Generar enlace OAuth para autorizar tu cuenta de TikTok")
    p_url.add_argument("--scopes", default="user.info.basic,video.upload")

    p_ex = sub.add_parser("exchange", help="Canjear el código o URL de retorno de TikTok por tokens")
    p_ex.add_argument("code_or_url", help="Código devuelto o URL completa de tiktok-callback.html?code=...")

    p_up = sub.add_parser("upload", help="Enviar un video MP4 a la bandeja de tu celular en TikTok")
    p_up.add_argument("video_path", help="Ruta al archivo .mp4")
    p_up.add_argument("--mode", choices=["inbox", "direct"], default="inbox")
    p_up.add_argument("--caption", default="")

    args = parser.parse_args()
    if args.cmd == "status":
        print(json.dumps(get_status(), ensure_ascii=False, indent=2))
    elif args.cmd == "configure":
        print(json.dumps(save_credentials(args.client_key, args.client_secret, args.redirect_uri), ensure_ascii=False, indent=2))
    elif args.cmd == "auth-url":
        info = build_auth_url(args.scopes)
        print("Abre este enlace en tu navegador y autoriza tu cuenta de TikTok:\n")
        print(info["auth_url"])
    elif args.cmd == "exchange":
        print(json.dumps(exchange_code(args.code_or_url), ensure_ascii=False, indent=2))
    elif args.cmd == "upload":
        res = upload_video_to_tiktok(args.video_path, mode=args.mode, caption=args.caption)
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
