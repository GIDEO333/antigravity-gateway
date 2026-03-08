#!/bin/zsh
# setup_cert.sh — Install mitmproxy CA cert ke macOS Keychain
# Jalankan SEKALI sebelum pakai bridge.sh

CERT_DIR="$HOME/.mitmproxy"
CERT_PATH="$CERT_DIR/mitmproxy-ca-cert.pem"

echo "🔐 Setup mitmproxy certificate..."

# Generate cert: jalankan mitmproxy di background, tunggu cert terbuat
if [[ ! -f "$CERT_PATH" ]]; then
  echo "   Generating certificate..."
  mkdir -p "$CERT_DIR"

  # Jalankan mitmproxy di background di port yang tidak bentrok
  mitmdump --listen-port 18080 --quiet &
  MITM_PID=$!

  # Tunggu cert terbuat (max 8 detik)
  WAITED=0
  while [[ ! -f "$CERT_PATH" && $WAITED -lt 8 ]]; do
    sleep 1
    WAITED=$((WAITED + 1))
    echo "   Waiting for cert... ($WAITED/8)"
  done

  # Matikan mitmproxy background
  kill $MITM_PID 2>/dev/null
  wait $MITM_PID 2>/dev/null
fi

# Verifikasi
if [[ ! -f "$CERT_PATH" ]]; then
  echo "❌ Certificate gagal dibuat!"
  echo "   Coba manual: mitmdump --listen-port 18080 (tunggu 5 detik, lalu Ctrl+C)"
  echo "   Lalu cek: ls ~/.mitmproxy/"
  exit 1
fi

echo "✅ Certificate ada di: $CERT_PATH"
echo ""
echo "📦 Installing ke macOS Keychain (perlu password)..."
sudo security add-trusted-cert \
  -d \
  -r trustRoot \
  -k /Library/Keychains/System.keychain \
  "$CERT_PATH"

if [[ $? -eq 0 ]]; then
  echo ""
  echo "✅ Certificate berhasil di-install!"
  echo "   Sekarang jalankan: ~/gateway/bridge.sh"
else
  echo ""
  echo "⚠️  Certificate ada tapi gagal install ke Keychain."
  echo "   Bisa install manual: Keychain Access → Import → pilih $CERT_PATH → Trust Always"
fi
