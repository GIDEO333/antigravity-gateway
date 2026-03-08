#!/bin/zsh
# bridge.sh — Jalankan mitmproxy Antigravity Bridge

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BRIDGE_SCRIPT="$SCRIPT_DIR/antigravity_bridge.py"
CERT_PATH="$HOME/.mitmproxy/mitmproxy-ca-cert.pem"
PROXY_PORT=8080
API_PORT=9099
ANTIGRAVITY_HOST="cloudcode-pa.googleapis.com"

echo ""
echo "🌐 Antigravity mitmproxy Bridge v0.2"
echo "────────────────────────────────────"

# ── Cek mitmproxy terinstall ──────────────────────────────────────
if ! command -v mitmdump &> /dev/null; then
  echo "❌ mitmproxy belum terinstall!"
  echo "   Jalankan: brew install mitmproxy"
  exit 1
fi

# ── Cek sertifikat sudah ada ──────────────────────────────────────
if [[ ! -f "$CERT_PATH" ]]; then
  echo "⚠️  Certificate mitmproxy belum ada."
  echo "   Jalankan: ~/gateway/setup_cert.sh (hanya perlu sekali)"
  exit 1
fi

# ── Start bridge ──────────────────────────────────────────────────
echo "✅ Proxy:  http://127.0.0.1:$PROXY_PORT"
echo "✅ API:    http://127.0.0.1:$API_PORT/v1"
echo "✅ Key:    sk-antigravity-local"
echo ""
echo "📌 Buka Antigravity di terminal BARU dengan:"
echo ""
echo "   HTTPS_PROXY=\"http://127.0.0.1:$PROXY_PORT\" \\"
echo "   NODE_EXTRA_CA_CERTS=\"$CERT_PATH\" \\"
echo "   open -a \"Antigravity\""
echo ""
echo "Tekan Ctrl+C untuk stop."
echo "────────────────────────────────────"
echo ""

mitmdump \
  --listen-port $PROXY_PORT \
  --scripts "$BRIDGE_SCRIPT" \
  --allow-hosts "$ANTIGRAVITY_HOST" \
  --set console_eventlog_verbosity=warn
