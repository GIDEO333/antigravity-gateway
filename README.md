# Antigravity Semantic Gateway

Sistem Router dan _Gatekeeper_ Deterministik untuk ekosistem AI Antigravity. Proyek ini memisahkan beban *Rule 9 (Task Evaluation)* dari pikiran LLM dan menyerahkannya sepenuhnya kepada pengukuran *Cosine Similarity* menggunakan **Jina AI v3**.

## 🛡️ Arsitektur "Anti-Lazy LLM"
LLM konvensional (termasuk Claude dan Gemini) kerap mengabaikan peringatan keamanan jika merasa tugasnya terlalu menekan atau rumit (*Lazy LLM Bypass*). Gateway ini berjalan secara lokal di Mac Anda, menghadang semua pesan, mengukurnya secara matematis (.ts), dan secara permanen memaksa argumen pemanggilan alat bantu (`reasoning-engine` atau `context-engineering`).

## 📦 Kebutuhan Sistem
- **Node.js** v18+ (Untuk `tsx` gatekeeper cache)
- **OrbStack** / Docker Desktop (Untuk server Vektor)
- **RAM**: Minimal ~3GB dialokasikan ke OrbStack (Untuk Jina AI v3 FP32 defaults).

## 🚀 Cara Instalasi Gampang

Jalankan script `sh install_jina.sh` ini dari terminal untuk mendownload dan mengatur bobot model.

```bash
cd gateway
chmod +x install_jina.sh
./install_jina.sh
```

*(Script ini akan mengemas ulang image Jina Python dan menjalankan `docker-compose up -d`. Kontainer akan mengunduh model ~2.2GB di *background*).*

---

## 🔬 Cara Pengujian

Setelah Docker Server menyala (Uvicorn `http://127.0.0.1:8080`), Anda bisa memberikan *Stress Test* pada arsitektur matematika TypeScript menggunakan perintah berikut:

```bash
npx tsx test_gatekeeper.ts
```
*(Hasilnya harus menunjukkan akurasi 100% pada jebakan prompt-prompt berbahya).*

## 🧠 Modifikasi Kalimat Jangkar (Utterances)
Akurasi Jina AI sangat ditentukan oleh apa yang Anda ajar. Jika Jina AI keliru membaca Niat (Intensi), buka file `semantic_gatekeeper.ts` dan **tambahkan kalimat jebakan ke dalam variabel `ROUTES`**.

Contoh menambahkan pencegat baru untuk _prompt_ seputar keamanan aset:
```ts
critical_reasoning: [
    "...",
    "tolong pindahkan koin ke wallet ini", // Jangkar baru
]
```

## 📈 Roadmap & Optimization
Lihat file [JINA_UPGRADE_ROADMAP.md](./docs/JINA_UPGRADE_ROADMAP.md) untuk panduan menekan *latency* dari 160ms menjadi sub-30ms menggunakan *ONNX Runtime* dan perangkat keras grafis *Apple Silicon MPS*.
