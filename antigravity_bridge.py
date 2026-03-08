"""
antigravity_bridge.py — mitmproxy addon script
================================================
Intercepts Antigravity IDE's HTTPS traffic to cloudcode-pa.googleapis.com,
then exposes an OpenAI-compatible API at localhost:9099.

Usage:
  Terminal 1: mitmdump --listen-port 8080 --scripts ~/antigravity_bridge.py
  Terminal 2: HTTPS_PROXY=http://127.0.0.1:8080 NODE_EXTRA_CA_CERTS=~/.mitmproxy/mitmproxy-ca-cert.pem open -a "Antigravity"
  Terminal 3: curl http://localhost:9099/health
"""

from mitmproxy import http
import json
import threading
import queue
import uuid
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import logging

# ─── Config ───────────────────────────────────────────────────────
ANTIGRAVITY_HOST = "cloudcode-pa.googleapis.com"
API_PORT = 9099
API_KEY = "sk-antigravity-local"       # API key yang dipakai OpenClaw/tools lain
RESPONSE_TIMEOUT = 60                  # detik

logging.basicConfig(level=logging.INFO, format="[bridge] %(message)s")
log = logging.getLogger("bridge")

# ─── Shared State ─────────────────────────────────────────────────
response_queue: queue.Queue = queue.Queue()
latest_response: dict = {}
lock = threading.Lock()


# ─── mitmproxy Addon — Intercept Antigravity Responses ───────────
class AntigravityBridge:

    def load(self, loader):
        # Start API server in background thread when mitmproxy loads the addon
        api_thread = threading.Thread(target=start_api_server, daemon=True)
        api_thread.start()
        log.info("Started background API server thread")

    def response(self, flow: http.HTTPFlow) -> None:
        host = flow.request.pretty_host
        if ANTIGRAVITY_HOST not in host:
            return

        path = flow.request.path
        content_type = flow.response.headers.get("content-type", "")

        # Filter hanya chat completion endpoints
        if not any(p in path for p in ["/chat", "/generateContent", "/streamGenerateContent", "/v1internal"]):
            return

        log.info(f"Intercepted: {flow.request.method} {path[:80]}")

        try:
            body_bytes = flow.response.get_content()
            if not body_bytes:
                return

            # Handle streaming (SSE) responses
            if "text/event-stream" in content_type or b"data:" in body_bytes[:50]:
                text = self._parse_streaming(body_bytes)
            else:
                text = self._parse_json(body_bytes)

            if text and len(text.strip()) > 0:
                log.info(f"Captured response ({len(text)} chars): {text[:80]}...")
                with lock:
                    latest_response["text"] = text
                    latest_response["ts"] = time.time()
                response_queue.put(text)

        except Exception as e:
            log.warning(f"Parse error: {e}")

    def _parse_json(self, body: bytes) -> str:
        """Parse Gemini/Antigravity JSON response → plain text."""
        try:
            data = json.loads(body.decode("utf-8", errors="replace"))
        except Exception:
            return ""

        # Format 1: Gemini generateContent → candidates[].content.parts[].text
        candidates = data.get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            return "".join(p.get("text", "") for p in parts)

        # Format 2: { content: { parts: [...] } }
        content = data.get("content", {})
        parts = content.get("parts", [])
        if parts:
            return "".join(p.get("text", "") for p in parts)

        # Format 3: { text: "..." }
        if "text" in data and isinstance(data["text"], str):
            return data["text"]

        # Format 4: Claude-style { content: [{ text: "..." }] }
        if isinstance(content, list):
            return "".join(
                block.get("text", "")
                for block in content
                if block.get("type") == "text"
            )

        return ""

    def _parse_streaming(self, body: bytes) -> str:
        """Parse SSE streaming response → concatenate all text chunks."""
        text_parts = []
        for line in body.decode("utf-8", errors="replace").split("\n"):
            line = line.strip()
            if not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if data_str in ("[DONE]", ""):
                continue
            try:
                chunk = json.loads(data_str)
                # Gemini streaming format
                candidates = chunk.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    text_parts.extend(p.get("text", "") for p in parts)
                # OpenAI-style streaming
                delta = chunk.get("choices", [{}])[0].get("delta", {})
                if "content" in delta:
                    text_parts.append(delta["content"])
            except Exception:
                continue

        return "".join(text_parts)


addons = [AntigravityBridge()]


# ─── OpenAI-Compatible HTTP Server ───────────────────────────────
class BridgeHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        log.info(f"HTTP {fmt % args}")

    def _send_json(self, status: int, data: dict):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _auth_ok(self) -> bool:
        auth = self.headers.get("Authorization", "")
        return auth == f"Bearer {API_KEY}" or API_KEY == "no-auth"

    def do_GET(self):
        if self.path == "/health":
            with lock:
                last_ts = latest_response.get("ts", 0)
            self._send_json(200, {
                "status": "ok",
                "provider": "antigravity-mitm",
                "bridge_version": "0.2.0",
                "last_response_age_s": round(time.time() - last_ts, 1) if last_ts else None,
            })
        elif self.path == "/v1/models":
            self._send_json(200, {
                "object": "list",
                "data": [{
                    "id": "antigravity",
                    "object": "model",
                    "created": 0,
                    "owned_by": "antigravity-mitm-bridge",
                    "description": "Wraps your Antigravity subscription via mitmproxy intercept",
                }],
            })
        else:
            self._send_json(404, {"error": f"Unknown route: GET {self.path}"})

    def do_POST(self):
        if not self._auth_ok():
            self._send_json(401, {"error": "Unauthorized. Set Authorization: Bearer sk-antigravity-local"})
            return

        if self.path != "/v1/chat/completions":
            self._send_json(404, {"error": f"Unknown route: POST {self.path}"})
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        try:
            payload = json.loads(body)
        except Exception:
            self._send_json(400, {"error": "Invalid JSON body"})
            return

        stream = payload.get("stream", False)
        if stream:
            self._send_json(422, {"error": "Streaming not supported in bridge v0.2. Set stream: false."})
            return

        # Drain any stale responses from queue before waiting
        while not response_queue.empty():
            try:
                response_queue.get_nowait()
            except queue.Empty:
                break

        # Wait for new Antigravity response
        req_id = str(uuid.uuid4())[:8]
        log.info(f"[{req_id}] Waiting for Antigravity response (timeout: {RESPONSE_TIMEOUT}s)...")
        log.info(f"[{req_id}] --> Now send your prompt in Antigravity chat!")

        try:
            text = response_queue.get(timeout=RESPONSE_TIMEOUT)
            log.info(f"[{req_id}] Got response ({len(text)} chars)")
        except queue.Empty:
            text = (
                "[Bridge timeout] Antigravity did not respond within "
                f"{RESPONSE_TIMEOUT}s. Make sure:\n"
                "1. Antigravity is running WITH the proxy (HTTPS_PROXY=...)\n"
                "2. You sent the prompt in Antigravity chat (or via Opensky extension)\n"
                "3. The model finished generating"
            )

        model = payload.get("model", "antigravity")
        response = {
            "id": f"chatcmpl-{req_id}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": text},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
        self._send_json(200, response)


def start_api_server():
    server = HTTPServer(("127.0.0.1", API_PORT), BridgeHandler)
    log.info(f"OpenAI-compatible API listening on http://127.0.0.1:{API_PORT}")
    log.info(f"API Key: {API_KEY}")
    server.serve_forever()


# Start API server in background thread when mitmproxy loads the addon
# (Thread is started in AntigravityBridge.load)

addons = [AntigravityBridge()]

