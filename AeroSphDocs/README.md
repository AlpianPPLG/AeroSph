# 🌊 AeroSPH - GPU-Accelerated SPH Fluid Simulation Pipeline

Platform simulasi cairan real-time berkinerja tinggi berbasis **SPH (Smoothed-Particle Hydrodynamics)** menggunakan **HLSL Compute Shaders** di Unity, dikombinasikan dengan sistem otomatisasi pengujian, optimasi shader, ekspor data *offline*, dan penyusunan laporan akademis otomatis berbasis **Python** & **LaTeX**.

Proyek ini dirancang untuk menjembatani antara komputasi paralel GPU tingkat rendah dengan otomatisasi pipeline tingkat tinggi. Menggunakan Python sebagai *orchestrator* dan LaTeX sebagai *typesetting engine*, pengembang dapat melakukan validasi shader secara otomatis, menghasilkan Signed Distance Fields (SDF) untuk tumbukan objek kompleks, serta menghasilkan laporan performa (.pdf) berkualitas cetak ilmiah secara otomatis dari data simulasi.

[![Unity](https://img.shields.io/badge/Unity-2022.3%2B%20LTS-black.svg?style=flat&logo=unity)](https://unity.com/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=flat&logo=python)](https://www.python.org/)
[![HLSL](https://img.shields.io/badge/Language-HLSL-orange.svg?style=flat)](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/dx-graphics-hlsl)
[![LaTeX](https://img.shields.io/badge/Typesetting-LaTeX-9B0626.svg?style=flat&logo=latex)](https://www.latex-project.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=flat)](LICENSE)

---

## 🚀 Status Project

*   **Phase**: 📋 Planning Approved (LaTeX Stack Expansion)
*   **Version**: 1.1.0
*   **Target Hardware**: GPUs with Compute Shader support (DirectX 11/12, Vulkan, Metal)
*   **Last Updated**: 26 Mei 2026

---

## 🛠️ Persyaratan Sistem (System Requirements)

### Minimum Requirements
*   **OS**: Windows 10/11 (64-bit) atau macOS Monterey
*   **GPU**: NVIDIA GTX 1060 / AMD RX 580 (Dukungan Compute Shader & Shader Model 5.0)
*   **VRAM**: 4 GB atau lebih tinggi
*   **Python**: Versi 3.10.x atau lebih baru
*   **LaTeX**: Distribusi LaTeX lokal minimal (MiKTeX di Windows, TeX Live di Linux, atau MacTeX di macOS) dengan utilitas `pdflatex` terdaftar pada variabel PATH sistem.
*   **Unity**: Unity Editor 2022.3 LTS dengan Universal Render Pipeline (URP)

### Recommended Specs
*   **OS**: Windows 11 (64-bit)
*   **GPU**: NVIDIA RTX 3060 / AMD RX 6600 XT
*   **VRAM**: 8 GB atau lebih tinggi
*   **LaTeX**: Distribusi lengkap TeX Live dengan paket matematika lengkap (amsmath, physics, tikz).
*   **Python**: Versi 3.11.x dengan pengelola paket `uv`

---

## ⚙️ Panduan Instalasi & Setup Lingkungan

### Langkah 1: Kloning Repositori & Inisialisasi Struktur
Kloning repositori proyek ini dan masuk ke direktori root:
```bash
git clone https://github.com/username/aero-sph.git
cd aero-sph
```

### Langkah 2: Setup Lingkungan Python
Kami menyarankan menggunakan pengelola paket Python modern `uv` untuk instalasi dependensi secepat kilat. Jika belum terpasang, instal melalui pip:
```bash
pip install uv
```

Buat virtual environment dan pasang dependensi:
```bash
uv venv
# Aktifkan virtual environment
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# Pasang dependensi dari requirements.txt
uv pip install -r requirements.txt
```

Isi dari berkas `requirements.txt`:
```
numpy>=1.24.0
scipy>=1.10.0
click>=8.1.0
tqdm>=4.65.0
colorama>=0.4.6
pyyaml>=6.0.0
jinja2>=3.1.2
```
*(Catatan: `jinja2` digunakan oleh Python untuk menyuntikkan data kinerja simulasi secara dinamis ke berkas template `.tex` LaTeX).*

### Langkah 3: Setup Konfigurasi Global
Proyek ini mengandalkan file `config.json` pada folder root untuk melacak path eksekusi Unity dan konfigurasi compiler LaTeX. Salin file template dan sesuaikan isinya:
```bash
cp config.example.json config.json
```

Contoh isi `config.json` yang dimodifikasi:
```json
{
  "unity_path": "C:\\Program Files\\Unity\\Hub\\Editor\\2022.3.15f1\\Editor\\Unity.exe",
  "project_path": "D:\\Development\\aero-sph\\unity-project",
  "pdflatex_path": "C:\\Users\\USER\\AppData\\Local\\Programs\\MiKTeX\\miktex\\bin\\x64\\pdflatex.exe",
  "default_simulation": {
    "particle_count": 102400,
    "time_step": 0.004,
    "rest_density": 1000.0,
    "viscosity": 0.05,
    "gravity": [0.0, -9.81, 0.0]
  }
}
```

---

## 🐍 Panduan Antarmuka Baris Perintah (Python CLI Guide)

Otomatisasi sistem dikendalikan melalui `tools/pipeline.py`. 

### 1. Validasi Sintaks Shader (`validate`)
Memeriksa apakah HLSL Compute Shader Anda memiliki kesalahan sintaks sebelum Unity mencobanya untuk dikompilasi. Perintah ini memanggil kompiler shader offline:
```bash
python tools/pipeline.py validate --shader unity-project/Assets/Shaders/SPHSimulation.compute
```

### 2. Generasi SDF (Signed Distance Fields) (`generate-sdf`)
Mengonversi model mesh `.obj` menjadi representasi volumetrik Signed Distance Field dalam bentuk grid 3D berformat biner (`.bin`), yang dapat dimuat oleh Unity sebagai `Texture3D`.
```bash
python tools/pipeline.py generate-sdf --input unity-project/Assets/Models/cube.obj --output unity-project/Assets/StreamingAssets/cube_sdf.bin --resolution 64
```

### 3. Simulasi Headless & Baking (`bake`)
Menjalankan simulasi di Unity dalam mode *headless* (tanpa memuat jendela grafis editor) untuk menghitung fisika cairan dan mengekspor koordinat posisi partikel per frame ke format file eksternal.
```bash
python tools/pipeline.py bake --unity-path "C:\Program Files\Unity\Hub\Editor\2022.3.15f1\Editor\Unity.exe" --frames 300 --output exports/frame_data.json
```

### 4. Pembuatan Laporan PDF via LaTeX (`generate-report`)
Mengompilasi data mentah hasil uji performa simulasi (*benchmark data*) menjadi laporan berformat PDF formal menggunakan compiler LaTeX:
```bash
python tools/pipeline.py generate-report --data exports/benchmark.json --output reports/simulation_report.pdf
```
**Output Konsol:**
```
[INFO] Membaca data benchmark: exports/benchmark.json
[INFO] Memuat template LaTeX: templates/report_template.tex
[INFO] Menyusun data kinerja (100k partikel, Avg FPS: 62.4, GPU Latency: 5.8ms)...
[INFO] Menjalankan pdflatex compiler...
[SUCCESS] Laporan PDF simulasi berhasil dibuat di: reports/simulation_report.pdf
```

---

## 🗂️ Struktur Direktori Proyek (Project Layout)

Arsitektur struktur folder dari proyek ini diatur sebagai berikut:

```
aero-sph/
├── .venv/                     # Virtual environment Python (lokal)
│
├── AeroSphDocs/               # 📚 Dokumentasi & Perencanaan
│   ├── README.md              # File ini
│   ├── PLANNING_SUMMARY.md    # Ringkasan perencanaan & checklist
│   ├── PRD.md                 # Product Requirements Document
│   ├── ARCHITECTURE.md        # Formula matematika & arsitektur sistem
│   └── DEVELOPMENT_ROADMAP.md # Rencana pengerjaan harian & mitigasi
│
├── tools/                     # 🐍 Python Pipeline & CLI Utilities
│   ├── pipeline.py            # Entry point CLI utama
│   ├── sdf_generator.py       # Algoritma voxelizer mesh ke SDF 3D
│   ├── shader_validator.py    # Integrasi compiler DXC/FXC offline
│   ├── exporter.py            # Utilitas konversi partikel ke JSON
│   └── report_builder.py      # Generator file LaTeX (.tex) ke PDF
│
├── templates/                 # 📄 Template LaTeX & Aset Cetak
│   └── report_template.tex    # Template berkas laporan berstandar sains
│
├── unity-project/             # 🎮 Unity Engine Project
│   ├── Assets/
│   │   ├── Shaders/
│   │   │   ├── SPHSimulation.compute  # HLSL Compute Shader (Physics Kernel)
│   │   │   └── ScreenSpaceFluid.shader # ShaderLab (Visual Post-Processing)
│   │   │
│   │   ├── Scripts/
│   │   │   ├── SPHSystem.cs           # Controller C# pengelola ComputeBuffer
│   │   │   └── FluidRenderer.cs       # Custom Render Feature untuk URP
│   │
│   ├── ProjectSettings/       # Pengaturan Project Unity
│   └── Packages/              # Manifest paket Unity URP
│
├── config.json                # Konfigurasi path lokal (diabaikan git)
├── config.example.json        # Template konfigurasi path
├── requirements.txt           # File dependensi pustaka Python
└── LICENSE                    # Lisensi lisensi open-source MIT
```

---

## 📚 Panduan Navigasi Lanjutan

Untuk memahami rancangan dan detail teknis AeroSPH lebih mendalam, kami menyarankan membaca dokumen perencanaan dengan urutan berikut:

1.  **[PLANNING_SUMMARY.md](PLANNING_SUMMARY.md)**: Dapatkan gambaran umum rencana integrasi proyek dan target metrik keberhasilan.
2.  **[PRD.md](PRD.md)**: Pahami detail fungsionalitas simulasi, prioritas fitur, dan batasan perangkat keras.
3.  **[ARCHITECTURE.md](ARCHITECTURE.md)**: Pelajari derivasi matematika SPH, penulisan shader HLSL, dan layout alokasi memori buffer GPU.
4.  **[DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)**: Lihat jadwal harian yang terperinci untuk mulai menulis kode.

---
*Dibuat dengan dedikasi tinggi untuk rekayasa grafis performa tinggi.*
