# 📚 Index Dokumentasi - AeroSPH

**Version**: 1.1.0  
**Date**: 26 Mei 2026  
**Status**: ✅ Active Documentation

---

## Selamat Datang di AeroSphDocs

**AeroSPH** adalah proyek *Graphics & Systems Engineering* tingkat lanjut yang membangun mesin simulasi cairan berbasis **GPU-Accelerated Smoothed-Particle Hydrodynamics (SPH)** menggunakan Unity HLSL Compute Shaders, dikombinasikan dengan pipeline otomatisasi Python dan sistem pelaporan ilmiah otomatis via LaTeX.

Dokumen ini adalah pintu masuk utama (*entry point*) ke seluruh dokumentasi teknis dan perencanaan proyek AeroSPH. Semua berkas perencanaan dan spesifikasi dapat diakses dari halaman ini.

---

## 🗺️ Peta Navigasi Dokumen

### 📌 Urutan Baca yang Disarankan

Untuk memahami proyek AeroSPH secara menyeluruh, disarankan membaca dokumen dalam urutan berikut:

```
INDEX.md (Anda di sini)
    │
    ├── 1. PLANNING_SUMMARY.md   ← Mulai di sini: Gambaran umum & tech stack
    │
    ├── 2. PRD.md                ← Detail fitur, prioritas, dan batasan sistem
    │
    ├── 3. ARCHITECTURE.md       ← Spesifikasi teknis mendalam & boilerplate kode
    │
    └── 4. DEVELOPMENT_ROADMAP.md ← Rencana harian 5 minggu & manajemen risiko
```

---

## 📄 Daftar Lengkap Dokumen

### 1. [README.md](README.md)
**Kategori**: Panduan Memulai (Getting Started Guide)  
**Audiens**: Semua anggota tim & kontributor baru  
**Deskripsi**: Titik masuk utama proyek. Berisi panduan instalasi lengkap (Python `uv`, LaTeX MiKTeX/TeX Live, Unity URP), konfigurasi `config.json`, dan referensi baris perintah (CLI) Python Pipeline lengkap.  
**Topik Utama**:
- Persyaratan sistem minimum & rekomendasi hardware
- Instalasi dependensi Python via `uv`
- Panduan konfigurasi compiler LaTeX (`pdflatex`)
- Contoh penggunaan semua subcommand CLI (`validate`, `generate-sdf`, `bake`, `generate-report`)
- Struktur direktori proyek lengkap

---

### 2. [PLANNING_SUMMARY.md](PLANNING_SUMMARY.md)
**Kategori**: Ringkasan Perencanaan Eksekutif  
**Audiens**: Project Lead, Graphics Engineer, tim pengembang  
**Deskripsi**: Ringkasan high-level seluruh ekosistem proyek. Memberikan gambaran lengkap mengenai komponen sistem, analisis tech stack, checklist penyelesaian komponen, dan target metrik keberhasilan proyek yang terukur.  
**Topik Utama**:
- Diagram alir integrasi sistem (ASCII Art Architecture Diagram)
- Analisis peran setiap tech stack: HLSL, ShaderLab, Python, LaTeX
- Master checklist pengerjaan semua modul (GPU Physics, C#, ShaderLab, Python & LaTeX)
- Target metrik keberhasilan: FPS, GPU Latency, waktu kompilasi LaTeX, kecepatan Voxelizer SDF

---

### 3. [PRD.md](PRD.md)
**Kategori**: Product Requirements Document (PRD)  
**Audiens**: Graphics Engineer, Technical Artist, Build Engineer  
**Deskripsi**: Dokumen kebutuhan produk resmi. Mendefinisikan ruang lingkup MVP, peran pengguna sistem, matriks fitur berprioritas, kebutuhan non-fungsional performa, serta daftar lengkap kode error dan cara mitigasinya untuk setiap subsistem (GPU, HLSL, Python CLI, LaTeX Compiler).  
**Topik Utama**:
- Definisi 3 peran pengguna sistem (Graphics Engineer, Technical Artist, Build Engineer)
- Matriks fitur P0/P1/P2 untuk GPU Physics, Rendering ShaderLab, Python CLI & LaTeX
- Batasan Non-Fungsional: latensi GPU ≤ 6.5ms, VRAM ≤ 1.2 GB, waktu LaTeX compile ≤ 5.0 detik
- Tabel kode error terstandarisasi (`ERR_LATEX_NOT_FOUND`, `ERR_GPU_OUT_OF_MEM`, dll.)
- Future Roadmap: Multi-Phase Fluids, OpenVDB Exporter

---

### 4. [ARCHITECTURE.md](ARCHITECTURE.md)
**Kategori**: Spesifikasi Teknis & Arsitektur Sistem  
**Audiens**: Graphics Engineer, Shader Developer  
**Deskripsi**: Dokumen paling teknis. Berisi derivasi lengkap matematis SPH (Poly6, Spiky, Viscosity Kernel), diagram arsitektur GPU (CPU host ↔ VRAM ↔ Compute Shader ↔ Render Pipeline), boilerplate kode HLSL dan C#, rumus Signed Distance Field (SDF), serta template LaTeX lengkap (`report_template.tex`) untuk pipeline pelaporan PDF otomatis.  
**Topik Utama**:
- Diagram arsitektur sistem CPU (Host) ↔ GPU (Device) ↔ LaTeX PDF Generator
- Derivasi matematika: Poly6 Kernel, Spiky Kernel Gradient, Viscosity Kernel Laplacian
- Algoritma Spatial Grid Hashing: rumus fungsi hash 3D, GPU Bitonic Sort, Cell Start/End Table
- Template boilerplate HLSL `SPHSimulation.compute` (4 kernel: Init, Density, Forces, Integrate)
- Template boilerplate C# `SPHSystem.cs` (ComputeBuffer lifecycle, Dispatch loop)
- Rumus matematis SDF & pipeline Python Jinja2 → LaTeX template → `pdflatex` → PDF

---

### 5. [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)
**Kategori**: Rencana Pengembangan Harian & Manajemen Risiko  
**Audiens**: Semua anggota tim pengembang  
**Deskripsi**: Roadmap operasional proyek selama 5 minggu dengan rincian tugas harian (*day-by-day breakdown*). Setiap hari pengerjaan dilengkapi deliverable yang terukur. Berisi metrik pelacakan kemajuan, milestone kunci, dan matriks manajemen risiko teknis beserta rencana mitigasinya.  
**Topik Utama**:
- **Minggu 1**: Inisialisasi workspace, setup Python venv, setup Unity URP, alokasi ComputeBuffer, spawn partikel pertama
- **Minggu 2**: Spatial Grid Hashing HLSL, GPU Bitonic Sort, kalkulasi kerapatan (Poly6), akumulasi gaya, integrasi Euler
- **Minggu 3**: Python CLI (`click`), shader validator (DXC), SDF Generator (NumPy), Template LaTeX (`report_template.tex`), Python `report_builder.py`
- **Minggu 4**: Billboard ShaderLab pass, URP Custom Render Feature, Bilateral Blur, Normal Reconstruction, Fresnel Shading
- **Minggu 5**: Headless Baking via Python CLI, GPU Profiling, Kompilasi PDF laporan otomatis, Final Review
- Matriks 4 risiko teknis (SPH Instability, Grid Hashing Overhead, LaTeX Not Found, LaTeX Compile Fail)

---

## 🛠️ Tech Stack Summary

| Teknologi | Peran dalam Sistem | Versi Target |
| :--- | :--- | :--- |
| **HLSL** | Penulisan GPU Compute Shader (SPH Physics Kernels, Grid Hashing, Bitonic Sort) | Shader Model 5.0 (cs_5_0) |
| **ShaderLab** | Konfigurasi material & shader visual pass di Unity URP (Bilateral Blur, Fresnel, Refraction) | Unity 2022.3+ URP |
| **Python** | Orchestrator pipeline otomatisasi (CLI Click, Jinja2, SDF Voxelizer, Headless Baker, Report Builder) | Python 3.10+ |
| **LaTeX** | *Typesetting engine* otomatis untuk laporan PDF berstandar akademis dari data benchmark JSON | pdfTeX 1.40+ / MiKTeX / TeX Live |
| **C# (Unity)** | Driver sistem runtime: alokasi ComputeBuffer GPU, Dispatch loop, Custom Render Feature | Unity 2022.3 LTS |

---

## 📊 Ringkasan Target Metrik Keberhasilan

| Metrik | Target | Kondisi Pengujian |
| :--- | :--- | :--- |
| Frame Rate Simulasi | ≥ **60 FPS** | 100k partikel, GPU RTX 3060 |
| Dispatch Latency GPU | ≤ **6.5 ms** / frame | 100k partikel aktif di VRAM |
| VRAM Terpakai | ≤ **1.2 GB** | 131.072 partikel + SDF Texture3D |
| Kompilasi PDF LaTeX | ≤ **5.0 detik** | Template IEEEtran + tabel + grafik |
| Generasi SDF (64³) | ≤ **15 detik** | Model `.obj` ukuran standar |
| Kapasitas Partikel | ≥ **131.072** partikel | Simulasi penuh di GPU |

---

## 🔗 Tautan Referensi Eksternal

- [Unity Compute Shaders Documentation](https://docs.unity3d.com/Manual/class-ComputeShader.html)
- [Microsoft HLSL Reference (Direct3D)](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/dx-graphics-hlsl-reference)
- [MiKTeX Distribution (LaTeX untuk Windows)](https://miktex.org/download)
- [TeX Live Distribution (LaTeX untuk Linux/macOS)](https://www.tug.org/texlive/)
- [Python Click CLI Framework](https://click.palletsprojects.com/en/8.x/)
- [Jinja2 Templating Engine](https://jinja.palletsprojects.com/en/3.1.x/)
- [uv - Modern Python Package Manager](https://astral.sh/uv)

---

*Dokumen INDEX ini adalah panduan navigasi resmi ekosistem dokumentasi proyek AeroSPH.*  
*Perbarui dokumen ini setiap kali ada penambahan file dokumentasi baru di direktori `AeroSphDocs/`.*
