# System Audit — PHASE 1

Tanggal audit: 2026-12-09
Data mentah: [`config/system-capabilities.json`](../config/system-capabilities.json)

Semua angka di bawah berasal dari perintah yang benar-benar dijalankan di container ini.
Nilai API key tidak pernah dibaca atau dicatat; yang diperiksa hanya ada atau tidaknya variabel.

## 1. Lingkungan

| Item | Hasil |
|---|---|
| Jenis | Container cloud Claude Code. Sementara: dibuang setelah sesi tidak aktif |
| OS | Ubuntu 24.04.5 LTS, kernel 6.18, x86_64 |
| CPU | Intel Xeon 2.10 GHz, 4 core |
| RAM | 15 GB |
| GPU | **Tidak ada.** CUDA tidak tersedia. Encoder NVENC ada di FFmpeg tapi tidak bisa dipakai |
| Penyimpanan | 51 GB kosong dari 252 GB |
| Node.js / npm | 22.23.5 / 10.9.9 |
| Python / pip | 3.13.18 / 24.0 |
| Claude Code | 2.1.340 |

## 2. Tools yang sudah terpasang (tidak diinstal ulang)

| Tool | Versi | Status | Catatan |
|---|---|---|---|
| FFmpeg | 6.1.1 | ✅ | libx264, libx265, AAC, libass (burn-in subtitle), zscale |
| FFprobe | 6.1.1 | ✅ | |
| Whisper | 20250625 | ✅ | CPU. Model `tiny` dan `small` sudah diunduh. Transkripsi Indonesia + word timestamps terbukti jalan |
| HyperFrames | 0.10.28 | ✅ | Preset render 4K ada. TTS Kokoro terpasang |
| Chrome | 158 | ✅ | Dipakai HyperFrames untuk render |
| Docker | 29.9.3 | ⚠️ | Terpasang, daemon tidak berjalan |
| ImageMagick, jq, git | — | ✅ | |
| sox, Real-ESRGAN | — | ❌ | Tidak ada upscaler AI lokal |

Filter FFmpeg yang dibutuhkan QC semuanya tersedia:
`blackdetect`, `freezedetect`, `silencedetect`, `ebur128`, `loudnorm`, `astats`, `signalstats`.

**Skill HyperFrames belum terpasang.** Prompt meminta skill itu dibaca sebelum membuat komposisi.
Panduan HyperFrames menyerahkan pemasangannya kepada pengguna:
`npx hyperframes skills update` (memasang ke `~/.claude/skills`).

## 3. Benchmark render 4K (CPU)

| Encoder | Waktu encode 5 detik video 4K 30 fps | Rasio |
|---|---|---|
| H.264 (libx264, preset medium) | 11,7 s | ~2,3× durasi video |
| H.265 (libx265, preset medium) | 22,4 s | ~4,5× durasi video |

Render HyperFrames 4K belum diuji. Render 1080p sebelumnya berjalan normal.
Perkiraan: video 4K berdurasi 60 detik butuh beberapa menit encode di CPU ini. Itu layak, tapi tidak cepat.

## 4. API credentials

| Variabel | Status |
|---|---|
| `OPENAI_API_KEY` | belum diset |
| `GEMINI_API_KEY` / `GOOGLE_API_KEY` | belum diset |
| `GOOGLE_APPLICATION_CREDENTIALS` / `GOOGLE_CLOUD_PROJECT` (Vertex AI) | belum diset |
| `RUNWAYML_API_SECRET` | belum diset |
| `ELEVENLABS_API_KEY` | belum diset |
| File `.env` | tidak ada. `.env.example` yang ada berisi variabel Solidity/IBC, bukan provider AI |

## 5. Akses jaringan ke provider

| Host | Status |
|---|---|
| `generativelanguage.googleapis.com` (Gemini API) | ✅ terjangkau |
| `*aiplatform.googleapis.com` (Vertex AI / Veo) | ✅ terjangkau |
| `api.openai.com` | ❌ diblokir proxy |
| `api.dev.runwayml.com` | ❌ diblokir proxy |
| `api.elevenlabs.io` | ❌ diblokir proxy |
| `huggingface.co`, `cdn.jsdelivr.net` | ❌ diblokir proxy |
| Situs dokumentasi provider (curl) | ❌ diblokir. Verifikasi dokumentasi di PHASE 3 perlu jalur lain |

## 6. Repositori

Repo ini adalah **template aplikasi Solidity IBC** (Hardhat + Foundry).
Folder `config/` dan `scripts/` sudah dipakai untuk konfigurasi Polymer.
Belum ada `.claude/` atau `CLAUDE.md`.
Struktur yang diminta (`config/`, `scripts/`, `assets/`, `tests/`, …) akan tercampur dengan kode kontrak.

## 7. Kesimpulan audit

Bisa dikerjakan sekarang tanpa biaya:
- Seluruh pemrosesan lokal: FFmpeg, FFprobe, Whisper, HyperFrames, TTS Kokoro.
- Approval controller, cost management, QC, agents, skills, dan tes dengan mock provider.
- Render 4K H.264/H.265 di CPU.

Terhambat sampai ada tindakan pengguna:
- Semua provider berbayar: belum ada API key.
- OpenAI, Runway, ElevenLabs: host-nya juga diblokir jaringan.
- Upscaling AI: hanya ada upscaling klasik FFmpeg (lanczos), yang tidak menambah detail.
