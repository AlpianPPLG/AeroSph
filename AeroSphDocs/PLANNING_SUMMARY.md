# 📋 Planning Summary - AeroSPH

**Version**: 1.1.0  
**Date**: 26 Mei 2026  
**Status**: ✅ Planning Phase Complete - LaTeX Stack Extension Approved

---

## 🎯 Project Overview

**AeroSPH** adalah proyek Graphics & Systems Engineering tingkat lanjut yang menggabungkan kekuatan komputasi GPU paralel untuk simulasi hidrodinamika partikel (*SPH*) dengan otomatisasi toolchain berbasis Python dan sistem pelaporan ilmiah otomatis berbasis **LaTeX**. Proyek ini memecahkan bottlenecks performa yang biasa terjadi pada simulasi cairan CPU dengan memindahkan seluruh proses pencarian tetangga partikel (*neighbor search*) dan integrasi fisika ke dalam **HLSL Compute Shaders** di Unity, sementara siklus *build*, validasi sintaks shader offline, voxelization model mesh 3D menjadi Signed Distance Fields (SDF), penyiapan aset, dan penyusunan laporan PDF akademis diatur sepenuhnya menggunakan kombinasi **Python** & **LaTeX**.

### Key System Components
1.  **Fisika SPH GPU (HLSL)**: Komputasi matematis kerapatan, tekanan, gaya viskositas, tumbukan batas, dan pembaruan posisi.
2.  **URP Rendering Pipeline (ShaderLab)**: Rekonstruksi permukaan air berbasis *Screen-Space Depth* menggunakan bilateral blur filter edge-preserving.
3.  **C# Unity Engine Driver**: Manajemen daur hidup runtime, alokasi memori buffer GPU (`ComputeBuffer`), pengiriman data material, dan sinkronisasi frame.
4.  **Python & LaTeX Automation CLI**: Sistem eksternal untuk validasi kode shader, pemrosesan model mesh 3D menjadi voxel SDF, ekspor data baking headless, dan penyusunan laporan ilmiah PDF berstandar cetak secara otomatis.

---

## 📚 Indeks Dokumentasi (Documentation Index)

Seluruh rancangan perencanaan disusun dalam dokumentasi berukuran besar yang saling terhubung di direktori `AeroSphDocs/`:

*   **[README.md](README.md)**: Panduan penyiapan lingkungan lokal, instalasi dependensi via `uv`, pemasangan distribusi LaTeX, variabel konfigurasi `config.json`, dan dokumentasi baris perintah (CLI).
*   **[PRD.md](PRD.md)**: Dokumen kebutuhan produk mendalam, batasan ruang lingkup MVP, target performa hardware, matriks fitur prioritas, serta sistem penanganan masalah & kode kesalahan LaTeX.
*   **[ARCHITECTURE.md](ARCHITECTURE.md)**: Arsitektur tingkat rendah sistem komputasi paralel GPU SPH. Berisi derivasi lengkap rumus matematika kernel SPH, struktur tata letak memori buffer GPU, kode boilerplate HLSL/C#, serta arsitektur data pipeline penyusunan berkas `.tex` menggunakan Python.
*   **[DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)**: Rencana pengembangan harian yang sangat rinci selama 5 minggu (termasuk perancangan berkas template LaTeX), metrik pelacakan kemajuan, dan manajemen risiko terperinci.

---

## 🛠️ Analisis Tech Stack & Integrasi Sistem

Berikut adalah rincian fungsional dari gabungan teknologi yang digunakan dalam sistem AeroSPH:

```
                  ┌──────────────────────────────────────────────┐
                  │                 Python CLI                   │
                  │ (Pemeriksaan sintaks HLSL / Voxelizer SDF)   │
                  └──────────────────────┬───────────────────────┘
                                         │ Ekspor Aset SDF (.bin)
                                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                              Unity Engine                              │
│                                                                        │
│  ┌────────────────────────┐               ┌────────────────────────┐  │
│  │   C# Driver System     │ ──(Alokasi)──>│    VRAM GPU Buffers    │  │
│  │     SPHSystem.cs       │               │  Positions/Forces/SDF  │  │
│  └───────────┬────────────┘               └───────────┬────────────┘  │
│              │ (Dispatch Thread)                      │               │
│              ▼                                        ▼               │
│  ┌────────────────────────┐               ┌────────────────────────┐  │
│  │  HLSL Compute Shader   │ <─(Hitung SPH)─│  ShaderLab Renderer    │  │
│  │  SPHSimulation.compute │               │  ScreenSpaceFluid      │  │
│  └───────────┬────────────┘               └────────────────────────┘  │
└──────────────│────────────────────────────────────────────────────────┘
               │ (Ekspor Benchmark Data JSON)
               ▼
┌────────────────────────────────────────────────────────────────────────┐
│                          LaTeX PDF Generator                           │
│                                                                        │
│  [pipeline.py] ──> [jinja2 template engine] ──> [pdflatex compiler]   │
│         │                                               │              │
│         └──> Membaca benchmark.json                     └──> report.pdf│
└────────────────────────────────────────────────────────────────────────┘
```

### 1. Shader & Rendering (HLSL & ShaderLab)
*   **HLSL**: Digunakan untuk menulis kernel komputasi GPU (physics & spatial hashing solver).
*   **ShaderLab**: Mengontrol pass akhir material post-processing (bilateral depth blur, normal reconstruction, specular refraction) di Unity URP.

### 2. Otomatisasi & Prapemrosesan (Python 3.10+)
*   **Python**: Bertindak sebagai *orchestrator* untuk pipeline otomatisasi. Menyediakan integrasi template engine `jinja2` untuk membaca data run-time simulasi dan memasukkannya ke berkas LaTeX template.

### 3. Pelaporan Otomatis (LaTeX)
*   **LaTeX (`pdflatex`)**: Digunakan untuk menghasilkan laporan analisis kinerja formal (.pdf) berstandar akademis. LaTeX dipilih karena kemampuannya menyusun tabel performa berukuran besar, persamaan matematika, dan grafik vektor TikZ secara konsisten dan otomatis tanpa memerlukan interaksi visual (GUI).

---

## 📋 Checklist Lengkap Penyelesaian Komponen

### A. Fondasi & Alat Otomatisasi (Python, LaTeX, & Setup)
- [ ] Inisialisasi virtual environment Python dan pasang dependensi `requirements.txt` (termasuk `jinja2`).
- [ ] Konfigurasi path compiler LaTeX (`pdflatex`) lokal di berkas `config.json`.
- [ ] Penulisan skrip validator shader offline `shader_validator.py` berbasis kompilasi CLI DXC.
- [ ] Pembuatan generator Signed Distance Field `sdf_generator.py` untuk konversi model mesh `.obj` menjadi grid density 3D format biner.
- [ ] Perancangan template laporan LaTeX `report_template.tex` lengkap dengan tabel performa dan placeholder grafik.
- [ ] Penulisan skrip python `report_builder.py` untuk menyuntikkan data JSON ke template LaTeX dan memicu kompilasi PDF.

### B. Komputasi Fisika GPU (HLSL Compute Shaders)
- [ ] Struktur data partikel (`Particle` struct) di HLSL.
- [ ] Kernel inisialisasi koordinat partikel acak di GPU.
- [ ] Implementasi algoritma Spatial Grid Hashing (kalkulasi hash index per partikel).
- [ ] Integrasi GPU Bitonic Sort untuk pengurutan sel grid hash.
- [ ] Kernel kalkulasi kerapatan dan tekanan cairan menggunakan Poly6 Kernel.
- [ ] Kernel akumulasi gaya viskositas (Viscosity Kernel) dan gravitasi bumi.
- [ ] Deteksi tumbukan batas partikel dengan kotak penampung (*bound collision*).
- [ ] Sampling 3D Texture SDF untuk tumbukan dengan model mesh 3D statis.
- [ ] Integrasi Euler untuk pembaruan posisi dan kecepatan partikel.

### C. Sistem Manajemen Runtime (C# Unity Engine)
- [ ] Alokasi `ComputeBuffer` GPU untuk data partikel dan grid hashing.
- [ ] Metode `Dispatch` shader komputasi per frame di `SPHSystem.cs`.
- [ ] Pengikatan properti material visualisasi cairan dari skrip C# ke GPU.
- [ ] Sinkronisasi Delta Time ($dt$) simulasi agar stabil di berbagai spesifikasi PC.
- [ ] Skrip otomatis ekspor data partikel dari CPU jika dipicu oleh Unity headless mode.

### D. Visualisasi Cairan (ShaderLab & Post-Processing)
- [ ] Shader billboard rendering (menggambar partikel bulat di layar).
- [ ] Custom Render Pass URP untuk memisahkan Depth Texture partikel.
- [ ] Implementasi Filter Bilateral Blur untuk menghaluskan kedalaman air (*edge-preserving depth blur*).
- [ ] Rekonstruksi vektor normal piksel dari depth halus.
- [ ] Kalkulasi pembiasan (*refraction*) warna layar berdasarkan normal map air.
- [ ] Penulisan Fresnel effect dan penyerapan warna air (*Beer's Law absorption*).

---

## 📊 Target Metrik Keberhasilan (Success Metrics)

Keberhasilan proyek diukur secara ketat berdasarkan metrik teknis berikut:

### 1. Metrik Komputasi Fisika & Performa GPU
*   **Kapasitas Partikel**: Mendukung simulasi minimal **131.072 partikel** secara bersamaan.
*   **Frame Rate**: Minimum **60 FPS** (GPU RTX 3060 / RX 6600) untuk 100k partikel.
*   **Waktu Kalkulasi GPU**: Proses *Dispatch* Compute Shader selesai dalam waktu kurang dari **6.5 milidetik (ms)** per frame.

### 2. Metrik Kecepatan Otomatisasi & LaTeX PDF Pipeline
*   **Waktu Kompilasi Laporan PDF**: Kompilasi file `.tex` hasil generate menjadi laporan PDF matang menggunakan `pdflatex` selesai di bawah **5 detik**.
*   **Kesesuaian Format**: Laporan PDF yang dihasilkan harus memuat tabel perbandingan FPS rata-rata, grafik variasi partikel, dan rincian parameter matematika SPH yang disuntikkan secara dinamis tanpa kerusakan layout (*bad box / overflow warnings*).
*   **Kecepatan Voxelizer SDF**: Proses pembuatan SDF resolusi $64^3$ untuk model objek statis selesai di bawah **15 detik**.

---

## ⚠️ Batasan Sistem & Asumsi Desain (Key Constraints)

*   **LaTeX Compiler Dependency**: Kompilasi laporan otomatis mewajibkan ketersediaan binary `pdflatex` pada PATH sistem operasi Host. Jika compiler tidak ditemukan, skrip Python harus memberikan warning dan men-downgrade output laporan menjadi format teks Markdown (`.md`) mentah secara otomatis.
*   **Float Precision**: Kalkulasi SPH menggunakan presisi tunggal (`float` 32-bit) demi menjaga performa tinggi GPU.
*   **Memory Copy Minimization**: Transfer buffer data partikel dari GPU ke CPU dihindari saat runtime dan hanya dipicu secara manual ketika melakukan baking data offline.

---
*Dokumentasi ringkasan perencanaan ini menjadi panduan resmi pengerjaan proyek AeroSPH.*
