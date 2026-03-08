#!/bin/zsh
# ─────────────────────────────────────────────────────────────────
# Opensky Gateway — powered by LiteLLM
# Jalankan: ./start.sh
# ─────────────────────────────────────────────────────────────────

# ── Load API Keys dari .env ──────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"

if [[ -f "$ENV_FILE" ]]; then
  export $(grep -v '^#' "$ENV_FILE" | grep -v '^$' | xargs)
fi

# ── API Keys — bisa juga di-override via env var ─────────────────
# Override: export GEMINI_KEY=AIza... sebelum jalankan script ini

# ── Validasi minimal ada 1 key ───────────────────────────────────
if [[ -z "$GEMINI_KEY" && -z "$ANTHROPIC_KEY" && -z "$OPENROUTER_KEY" ]]; then
  echo "❌ ERROR: Set minimal satu API key dulu!"
  echo ""
  echo "Cara set sebelum jalankan:"
  echo "  export GEMINI_KEY=AIza_your_google_aistudio_key"
  echo ""
  echo "Atau edit file ini dan isi langsung di baris GEMINI_KEY."
  exit 1
fi

# ── Start gateway ────────────────────────────────────────────────
echo "🚀 Starting Opensky Gateway on http://localhost:4000"
echo "   API Key: sk-opensky-local"
echo "   Dashboard: http://localhost:4000/ui"
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
"$SCRIPT_DIR/venv/bin/litellm" \
  --config "$SCRIPT_DIR/config.yaml" \
  --port 4000 \
  --host 127.0.0.1 \
  --num_workers 1
