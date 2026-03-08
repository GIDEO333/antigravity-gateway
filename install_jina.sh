#!/bin/bash
# ==========================================
# Antigravity Jina AI Embeddings Setup Script
# ==========================================
# Script ini secara otomatis mengemas dan mendownload
# Jina AI v3 Text Embeddings (FP32/INT8-ready)
# ke dalam kontainer Docker lokal (OrbStack).

echo "🚀 Memulai instalasi Local Gatekeeper (Jina AI v3)..."

# 1. Pastikan Docker/OrbStack menyala
if ! docker info > /dev/null 2>&1; then
  echo "❌ Error: Docker / OrbStack tidak berjalan. Silakan nyalakan aplikasinya telerlebih dahulu."
  exit 1
fi

echo "✅ Mesin Docker terdeteksi."

# 2. Build Python FastAPI Image (Custom untuk Apple Silicon)
echo "📦 Membangun custom image untuk Jina Server..."
cd jina-server || exit 1
# Memasang requirements: sentence-transformers, fastapi, transformers<4.48.0
docker build -t gateway-jina-embeddings .

# 3. Kembali ke direktori utama gateway
cd ..

# 4. Jalankan kontainer Jina via Docker Compose
echo "🌐 Mengaktifkan Jina Microservice di port 8080..."
docker compose -f docker-compose.jina.yml up -d

echo ""
echo "==========================================================="
echo "✅ Instalasi Selesai!"
echo "Server Embeddings Anda kini menyala secara lokal di: http://localhost:8080/embed"
echo ""
echo "⚠️ PERHATIAN: Jina AI v3 memiliki bobot ~2.2GB."
echo "Proses pengunduhan model neural network Pytorch dari HuggingFace sedang berjalan"
echo "di dalam kontainer layar belakang (Background)."
echo ""
echo "👉 Untuk melihat progres download model, jalankan:"
echo "   docker logs -f antigravity-semantic-router"
echo "==========================================================="
