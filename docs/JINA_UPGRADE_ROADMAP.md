# Jina AI Local Gatekeeper — Upgrade & Optimization Roadmap

Dokumen ini berisi catatan memori strategis ("Memory Anchor") mengenai arsitektur *Semantic Router Gatekeeper* berbasis *Jina AI v3* yang diimplementasikan di Gateway Antigravity.

**Kondisi Saat Ini (Tervalidasi):**
- **Deployment:** Docker Container via OrbStack (Image: `python:3.11-slim` custom build).
- **Stack:** FastAPI + `sentence-transformers` (FP32 PyTorch, `transformers<4.48.0`).
- **RAM Usage:** ~2.2GB (Tergantung caching OrbStack).
- **Latency (Kecepatan Routing):** ~160ms - 175ms per prediksi.
- **Status:** Sangat stabil dan siap produksi untuk *routing* standar sebelum menembak LLM.

---

## 🚀 3 Jalur Upgrade (Sub-50ms God Tier Optimization)

Jika di masa depan performa ~160ms dirasa kuarng cepat atau jika *Semantic Router* dihujani ribuan *request* oleh ekosistem agen otonom, berikut adalah 3 strategi mutlak untuk menekan *latency* hingga mendekati ~10ms.

### Upgrade 1: Akselerasi Hardware Native (Apple Silicon MPS / Metal)
- **Problem Saat Ini:** OrbStack (Docker Linux) di macOS saat ini **tidak mendukung** akses *pass-through* ke GPU/NPU Mac (M-Series). Beban murni diproses oleh CPU secara *brute-force*.
- **Solusi:** Keluarkan skrip Python Jina AI dari Docker. Jalankan secara *Native* di terminal macOS menggunakan environment lokal. Panggil library PyTorch dengan *device* Metal Performance Shaders (`device="mps"`).
- **Proyeksi Latency:** Turun dari ~160ms menjadi **~30ms - 50ms**.

### Upgrade 2: Kuantisasi Ekstrem Native JavaScript (ONNX INT8/INT4)
- **Problem Saat Ini:** Model *HuggingFace* bawaan Jina V3 (`jinaai/jina-embeddings-v3`) menggunakan format PyTorch (arsitektur *XLM-Roberta* modifikasi) yang cukup berat (~2.2GB).
- **Solusi:** 
  1. Unduh atau konversi bobot model Jina v3 ke format `.onnx` versi kuantisasi INT8.
  2. Ganti skrip `semantic_gatekeeper.ts` agar menggunakan library `onnxruntime-node` (`@xenova/transformers.js` jika mendukung Jina v3).
  3. Matikan kontainer Docker `jina-server` sepenuhnya. Biarkan Node.js/TypeScript menghitung vektor secara langsung di dalam *thread* yang sama!
- **Proyeksi Latency:** Turun menjadi **~10ms - 20ms** dengan pemakaian RAM anjlok seketika menjadi sub-500MB.

### Upgrade 3: Skalabilitas Pencocokan Vektor (Vector Database Local)
- **Problem Saat Ini:** Rumus `cosineSimilarity` rakitan di `semantic_gatekeeper.ts` membandingkan vektor dari *array memory* biasa. Sangat super cepat untuk 100 kalimat patokan, namun akan *bottleneck* jika patokannya mencapai ratusan ribu histori *chat*.
- **Solusi:** Hapus fungsi matematika manual TypeScript tersebut, lalu *install* database vektor riangan *in-memory* seperti **ChromaDB** versi lokal atau **Qdrant**. Pindahkan seluruh "Utterances" keamanan Rule 9 ke dalam database tersebut agar algoritma *Approximate Nearest Neighbor* (ANN) bisa mengambil alih pencocokan.

---
> **Memory Note untuk AI (Antigravity):** Jika User ("Gideon") bertanya mengenai *"memory soal jina ai lokal"*, *"latency router"*, *"cara ningkatin gatekeeper"*, atau *"upgrade arsitektur rule 9"*, Anda diwajibkan untuk mereferensikan 3 skenario *upgrade* di atas untuk melanjutkan pekerjaan.
