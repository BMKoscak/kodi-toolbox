# -*- coding: utf-8 -*-
"""Smart Home / Discord webhook builder & dispatcher + LAN Phone Remote HTTP server."""

import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import socket
import time
import urllib.request


TIMEOUT_CHOICES = [3, 5, 10]

PHONE_REMOTE_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kodi Toolbox · Phone Remote</title>
<style>
  body{margin:0;padding:24px;background:#0A0A0A;color:#F2F0EC;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .wrap{max-width:460px;margin:0 auto}
  .bar{width:64px;height:4px;background:#FF6A3D;border-radius:2px;margin-bottom:14px}
  h1{margin:0 0 6px;font-size:1.5rem} p{color:#A6A29B;margin:0 0 20px;font-size:.9rem}
  .card{background:#141413;border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:18px;margin-bottom:16px}
  input{width:100%;box-sizing:border-box;padding:11px 12px;border-radius:10px;border:1px solid #333;background:#0A0A0A;color:#F2F0EC;margin:6px 0 12px}
  button{width:100%;padding:12px;border-radius:999px;border:0;background:#FF6A3D;color:#0A0A0A;font-weight:700;font-size:.95rem;cursor:pointer}
  button.sec{background:#242321;color:#F2F0EC;margin-top:8px}
  #status{font-family:monospace;font-size:.82rem;color:#A6A29B;min-height:1.2em}
</style>
</head>
<body>
<div class="wrap">
  <div class="bar"></div>
  <h1>Kodi Phone Remote</h1>
  <p>Beam a video or webpage straight to your TV.</p>
  <div class="card">
    <label>PIN / Token (if configured)</label>
    <input id="pin" type="password" placeholder="Optional PIN">
    <label>Video or Web Page URL</label>
    <input id="url" type="url" placeholder="https://...">
    <button onclick="send('/play', {url: val('url')})">Play / Open on Kodi</button>
  </div>
  <div class="card">
    <label>On-Screen TV Notification</label>
    <input id="msg" type="text" placeholder="Dinner is ready!">
    <button onclick="send('/notify', {message: val('msg')})">Send Toast to TV</button>
    <button class="sec" onclick="send('/random', {})">Spin What to Watch</button>
  </div>
  <p id="status"></p>
</div>
<script>
function val(id){return document.getElementById(id).value}
async function send(ep, body){
  body.token = val('pin');
  const st = document.getElementById('status');
  try{
    const r = await fetch(ep,{method:'POST',headers:{'Content-Type':'application/json','X-Kodi-Token':val('pin')},body:JSON.stringify(body)});
    const j = await r.json();
    st.textContent = r.ok ? ('OK: ' + (j.status || 'done')) : ('Error ' + r.status + ': ' + (j.error || 'denied'));
  }catch(e){ st.textContent = 'Failed: ' + e; }
}
</script>
</body>
</html>
"""


def build_webhook_payload(event: str, item: dict = None, device_name: str = "Kodi") -> dict:
    item = item or {}
    media_type = (item.get("type") or "unknown").lower()
    title = item.get("title") or item.get("label") or "Unknown"
    return {
        "event": event,
        "media_type": media_type,
        "title": title,
        "showtitle": item.get("showtitle") or "",
        "season": int(item.get("season", 0) or 0),
        "episode": int(item.get("episode", 0) or 0),
        "year": int(item.get("year", 0) or 0),
        "device": device_name,
        "timestamp": int(time.time()),
    }


def format_target_body(url: str, payload: dict) -> bytes:
    if "discord.com/api/webhooks/" in url.lower() or "discordapp.com/api/webhooks/" in url.lower():
        show = f"{payload['showtitle']} — " if payload.get("showtitle") else ""
        msg = f"**{payload['device']}** `{payload['event'].upper()}`: {show}{payload['title']}"
        return json.dumps({"content": msg}).encode("utf-8")
    return json.dumps(payload).encode("utf-8")


def dispatch_webhooks(urls: list, payload: dict, timeout: int = 5) -> list:
    results = []
    for raw_url in urls or []:
        url = (raw_url or "").strip()
        if not url.startswith(("http://", "https://")):
            continue
        body = format_target_body(url, payload)
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json", "User-Agent": "KodiWebhookBridge/2.0"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                results.append({"url": url, "ok": True, "status": getattr(resp, "status", 200)})
        except Exception as exc:
            results.append({"url": url, "ok": False, "error": str(exc)})
    return results


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        finally:
            s.close()
    except Exception:
        return "127.0.0.1"


class _ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def create_lan_server(host: str, port: int, pin_token: str, action_handler):
    """Create a pure-Python ThreadingHTTPServer for the Phone Remote."""
    expected_pin = (pin_token or "").strip()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _send_json(self, code: int, obj: dict) -> None:
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path == "/ping":
                self._send_json(200, {"status": "ok", "service": "service.webhookbridge"})
                return
            if self.path == "/":
                raw = PHONE_REMOTE_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(min(length, 65536)) if length > 0 else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    data = {}
            except Exception:
                data = {}

            if expected_pin:
                supplied = (self.headers.get("X-Kodi-Token") or str(data.get("token") or "")).strip()
                if not hmac.compare_digest(supplied, expected_pin):
                    self._send_json(403, {"error": "invalid_pin"})
                    return

            if self.path in ("/play", "/notify", "/random"):
                res = action_handler(self.path, data)
                self._send_json(200, res if isinstance(res, dict) else {"status": "ok"})
                return
            self._send_json(404, {"error": "not_found"})

    return _ReusableThreadingHTTPServer((host, int(port)), Handler)
