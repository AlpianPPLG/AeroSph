# Development Roadmap & Metrics - AeroSPH

**Version**: 1.1.0  
**Date**: 26 Mei 2026  
**Status**: Planning Approved (LaTeX Stack Update)

---

## 1. Timeline Overview (5-Week Plan)

Proyek AeroSPH dipecah menjadi 5 fase mingguan yang sangat terfokus. Setiap hari memiliki sasaran kerja konkret yang dirancang untuk membangun sistem simulasi cairan real-time bertenaga GPU, otomatisasi pipeline Python, dan laporan PDF ilmiah otomatis via LaTeX.

```
Mulai
  │
  ├── [Minggu 1] Inisialisasi Proyek, CPU-GPU Driver, & Spawn Partikel
  │
  ├── [Minggu 2] Fisika SPH & Neighbor Search (Spatial Grid Hashing)
  │
  ├── [Minggu 3] Python Automation Tooling, SDF Voxelizer, & LaTeX Reporter
  │
  ├── [Minggu 4] Rekonstruksi Cairan (Screen-Space Fluid ShaderLab)
  │
  └── [Minggu 5] Headless Simulator, Profiling GPU, & Kompilasi Laporan PDF Final
  │
Selesai
```

**Total Durasi**: 5 Minggu  
**Target Rilis**: 30 Juni 2026  

---

## 2. Rincian Pengembangan Harian (Day-by-Day Breakdown)

### 🎯 Minggu 1: Inisialisasi Proyek & CPU-GPU Driver Link
Fokus pada penyiapan repositori, inisialisasi virtual environment Python, penyiapan proyek Unity URP, dan pengalokasian memori buffer GPU.

*   **Day 1: Penyiapan Workspace & Rantai Alat Python**
    *   [ ] Buat virtual environment Python dan pasang pustaka pembantu.
        ```bash
        python -m venv .venv
        .venv\Scripts\activate  # On macOS/Linux: source .venv/bin/activate
        pip install numpy scipy click tqdm colorama jinja2
        ```
    *   [ ] Buat struktur folder proyek lengkap (AeroSphDocs, tools, templates, unity-project).
    *   [ ] Konfigurasi file lokal `config.json` berdasarkan path local Unity dan binary `pdflatex`.
*   **Day 2: Inisialisasi Unity Project & Universal Render Pipeline**
    *   [ ] Buat proyek Unity 2022.3 LTS baru bertipe URP.
    *   [ ] Konfigurasi parameter pipeline grafis (nyalakan Custom Render Features, nonaktifkan HDR/MSAA berlebih jika diperlukan).
*   **Day 3: C# Driver System & Alokasi ComputeBuffer**
    *   [ ] Tulis file C# `SPHSystem.cs` untuk mengelola daur hidup memory buffer GPU.
    *   [ ] Definisikan struct partikel di C# (`GPUParticle`) yang selaras secara biner (48 bytes) dengan HLSL.
*   **Day 4: Shader Spawn Partikel Awal**
    *   [ ] Tulis kernel `Init` di compute shader `SPHSimulation.compute` untuk inisialisasi koordinat partikel secara dinamis.
*   **Day 5: Visualisasi Partikel Sederhana (Sphere Drawing)**
    *   [ ] Gunakan C# `Graphics.DrawProceduralIndirect` untuk merender posisi partikel secara instan tanpa memindahkannya ke CPU.
*   **Deliverables**:
    *   Development environment Python & Unity terintegrasi.
    *   Wadah partikel cairan ter-spawn sukses di GPU buffers.

---

### 🎯 Minggu 2: Neighbor Search & SPH Physics Kernel
Fokus utama pada matematika SPH dan optimasi pencarian tetangga partikel menggunakan algoritma Hashing spasial 3D secara paralel di GPU.

*   **Day 1: Algoritma Spatial Grid Hashing (HLSL)**
    *   [ ] Tulis algoritma perhitungan koordinat grid 3D integer dari posisi partikel: $\mathbf{g} = \lfloor \mathbf{x} / h \rfloor$.
    *   [ ] Buat fungsi hash untuk memetakan koordinat 3D tersebut ke index hash sel tunggal.
*   **Day 2: Bitonic Sort di GPU**
    *   [ ] Tulis / porting algoritma Bitonic Sort ke Compute Shader untuk mengurutkan buffer hash partikel secara paralel.
*   **Day 3: Pemetaan Rentang Sel (Cell Start/End)**
    *   [ ] Tulis kernel pemetaan rentang untuk mengisi array index `CellStartEnd` mencatat awal/akhir partikel per hash sel.
*   **Day 4: Perhitungan Kerapatan & Tekanan SPH**
    *   [ ] Tulis kernel `CalculateDensityPressure` menggunakan rumus **Poly6 Kernel** terbatas pada 27 sel grid spasial.
*   **Day 5: Akumulasi Gaya & Integrasi Euler**
    *   [ ] Tulis kernel `CalculateForces` (Spiky & Viscosity kernel gradients) dan gaya gravitasi.
    *   [ ] Tulis kernel `Integrate` untuk memutakhirkan posisi partikel dengan skema integrasi waktu Euler.
*   **Deliverables**:
    *   Simulasi cairan SPH $O(N)$ berjalan stabil di GPU.

---

### 🎯 Minggu 3: Python Automation Tooling, SDF Voxelizer, & LaTeX Reporter
Fokus pada penulisan pipeline di luar Unity menggunakan Python, generator SDF, dan otomatisasi pelaporan LaTeX.

*   **Day 1: Python CLI Click & Subcommands**
    *   [ ] Buat berkas `tools/pipeline.py` sebagai pusat perintah otomatisasi.
    *   [ ] Integrasikan modul `click` untuk subcommand `validate`, `generate-sdf`, `bake`, dan `generate-report`.
*   **Day 2: Validasi Shader Offline (Offline Compiler Link)**
    *   [ ] Tulis modul Python `tools/shader_validator.py`.
    *   [ ] Hubungkan ke kompiler DXC via CLI dan parsing log output untuk verifikasi sintaks shader secara offline.
*   **Day 3: Mesh Reader & SDF Generator (Python)**
    *   [ ] Tulis modul Python parser model 3D `.obj` dan generator Signed Distance Field (SDF) 3D berbasis NumPy.
*   **Day 4: Pembuatan File Template LaTeX (.tex)**
    *   [ ] Buat berkas template LaTeX `templates/report_template.tex` menggunakan struktur dokumen IEEEtran.
    *   [ ] Konfigurasi placeholder Jinja2 (seperti `(( avg_fps ))` dan `(( vram_usage ))`) pada template.
*   **Day 5: Python LaTeX Report Builder Integration**
    *   [ ] Tulis file `tools/report_builder.py` untuk memuat data JSON, menyuntikkannya ke berkas `.tex`, memanggil `pdflatex` compiler, dan menangkap log error kompilasi.
*   **Deliverables**:
    *   Tool Python CLI `pipeline.py` dengan fungsi lengkap (termasuk kompilasi otomatis laporan PDF via LaTeX).

---

### 🎯 Minggu 4: ShaderLab Visualizer & Screen-Space Fluid Rendering
Fokus pada rekonstruksi visual partikel menjadi permukaan air cair yang mulus di Unity menggunakan Post-Processing shader.

*   **Day 1: Billboard Sphere Pass (ShaderLab)**
    *   [ ] Tulis unlit ShaderLab shader untuk menggambar koordinat partikel sebagai billboard quad dan simpan depth-nya.
*   **Day 2: Setup URP Custom Render Feature**
    *   [ ] Buat custom render feature script C# `FluidRenderer.cs` untuk memisahkan Depth Texture partikel.
*   **Day 3: Filter Bilateral Blur (Edge-Preserving Depth Smoothing)**
    *   [ ] Tulis filter bilateral blur horizontal dan vertikal di ShaderLab untuk menghaluskan kedalaman partikel air.
*   **Day 4: Rekonstruksi Vektor Normal dari Depth**
    *   [ ] Hitung turunan spasial kedalaman halus untuk membuat normal map permukaan air secara dinamis.
*   **Day 5: Shading Akhir Air (Fresnel, Refraction, & Specular)**
    *   [ ] Hitung refleksi specular air dan warna pembiasan latar belakang berdasarkan normal map air.
*   **Deliverables**:
    *   Permukaan partikel air visual fluida transparan dan memantulkan cahaya di Game View.

---

### 🎯 Minggu 5: Headless Baking, Profiling, & Kompilasi Laporan PDF Final
Menghubungkan otomatisasi pipeline Python dengan batch mode Unity, profiling GPU, dan kompilasi laporan performa PDF final via LaTeX.

*   **Day 1: Headless simulation baker di Python CLI**
    *   [ ] Hubungkan pipeline Python ke command line Batch Mode Unity Editor untuk menulis posisi partikel per-frame.
*   **Day 2: Uji Performa Simulasi & Pengumpulan Data Benchmark**
    *   [ ] Jalankan simulasi dengan menaikkan jumlah partikel (10k, 50k, 100k, 150k) dan ekspor metrik performa ke JSON.
*   **Day 3: Eksekusi Kompilasi Laporan PDF LaTeX Otomatis**
    *   [ ] Jalankan modul `generate-report` untuk mengompilasi laporan analisis kinerja formal (.pdf) berisi grafik performa dan parameter fisik simulasi.
*   **Day 4: GPU Bottleneck Profiling & Optimasi Shader**
    *   [ ] Optimalkan alokasi local memory (LDS) GPU dan kurangi penggunaan register shader untuk performa optimal.
*   **Day 5: Final Review & Dokumentasi Rilis**
    *   [ ] Bersihkan kode dari debugging log, update CHANGELOG, dan buat instruksi rilis final.
*   **Deliverables**:
    *   Sistem AeroSPH terintegrasi penuh dari command line Python hingga laporan kompilasi PDF LaTeX ilmiah otomatis.

---

## 3. Metrik Pelacakan Kemajuan (Progress Tracking)

Kemajuan proyek dilacak menggunakan pencapaian indikator kunci (*milestones*):

```
Phase 1: Inisialisasi & CPU-GPU Driver Link    [ ] 0% (Target: Akhir Minggu 1)
Phase 2: Neighbor Search & SPH Physics Kernel  [ ] 0% (Target: Akhir Minggu 2)
Phase 3: Python CLI, SDF, & LaTeX Reporter     [ ] 0% (Target: Akhir Minggu 3)
Phase 4: Screen Space Fluid ShaderLab Shading  [ ] 0% (Target: Akhir Minggu 4)
Phase 5: Headless Baking & GPU Optimization   [ ] 0% (Target: Akhir Minggu 5)

Total Progress: 0%
```

### Milestones Kunci
- [ ] **M1**: Alokasi Structured Buffer GPU SPH System selesai (Minggu 1).
- [ ] **M2**: Simulasi fisika SPH paralel berjalan stabil (Minggu 2).
- [ ] **M3**: Skrip otomatisasi validator HLSL dan parser SDF Python fungsional (Minggu 3).
- [ ] **M4**: Laporan PDF otomatis berstandar LaTeX sukses dikompilasi via Python (Minggu 3).
- [ ] **M5**: Rendering Screen Space Fluid air transparan mulus di layar (Minggu 4).
- [ ] **M6**: Ekspor Headless Baking dan benchmark komparasi 100k partikel sukses (Minggu 5).

---

## 4. Manajemen Risiko Tingkat Lanjut (Risk Management Matrix)

| Risiko Teknis | Potensi Dampak | Tingkat Risiko | Mitigasi / Contingency Plan |
| :--- | :--- | :--- | :--- |
| **Instabilitas Fisika SPH** | Cairan pecah, partikel melonjak liar. | Tinggi | Implementasikan *velocity clamping* di GPU dan pasang pembatas nilai akumulasi tekanan gas minimum. |
| **Overhead Komparasi Grid Hashing** | FPS menurun saat partikel melebihi 120k. | Sedang | Optimalkan bitonic sorting dengan pembagian sel grid yang dinamis dan batasi sorting hanya pada sel aktif. |
| **Compiler LaTeX Tidak Ditemukan** | Pipeline pembuatan PDF laporan otomatis gagal di-trigger. | Sedang | Terapkan *fallback system* di Python untuk mendeteksi ketiadaan `pdflatex` dan otomatis ekspor laporan ke format teks Markdown (.md). |
| **LaTeX Compilation Error** | Pembuatan PDF gagal karena tag markup bermasalah. | Rendah | Tangkap log compiler LaTeX, parsing syntax error di script Python, dan keluarkan notifikasi debug yang jelas di terminal. |

---

## 5. Definisi Selesai (Definition of Done - DoD)

Sebuah modul kerja dinyatakan selesai jika memenuhi kriteria berikut:
- [ ] Kode program HLSL Compute Shader dan C# berhasil dikompilasi di Unity tanpa warning kritis.
- [ ] Script Python teruji fungsionalitas CLI-nya dari terminal.
- [ ] File laporan PDF LaTeX sukses dikompilasi dari Python tanpa melahirkan error markup.
- [ ] Semua kode program ditulis dengan format penulisan bersih dan dilengkapi dokumen komentar.
- [ ] Tautan relatif antar-dokumen di dalam `AeroSphDocs/` dipastikan bekerja dengan baik.

---
*Status Roadmap: Disetujui sebagai panduan pengembangan harian resmi.*
