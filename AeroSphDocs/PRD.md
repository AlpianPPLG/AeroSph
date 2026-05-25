# Product Requirements Document (PRD) - AeroSPH

**Version**: 1.1.0  
**Date**: 26 Mei 2026  
**Status**: ⏳ Approved for Development (LaTeX Stack Update)

---

## 1. Executive Summary

**AeroSPH** adalah solusi *toolchain* dan mesin simulasi cairan real-time bertenaga GPU yang ditargetkan untuk *game developers*, *graphics engineers*, dan *technical artists*. Dengan menggabungkan performa tinggi HLSL Compute Shader, fleksibilitas otomatisasi Python, dan keindahan pelaporan teks otomatis **LaTeX**, proyek ini memungkinkan pengguna mensimulasikan ratusan ribu partikel cairan interaktif, merendernya secara realistis, mengotomatisasi proses pra-kalkulasi, serta menyusun dokumen analisis performa PDF berstandar cetak secara otomatis.

Tujuan utama proyek ini adalah menyediakan fondasi simulasi hidrodinamika partikel (*SPH*) yang solid, efisien, mudah dioptimalkan, serta memiliki pipeline otomatisasi pengujian shader secara offline dan dokumentasi ilmiah otomatis yang mempercepat proses iterasi pengerjaan grafis.

---

## 2. Objectives & Key Goals

*   **GPU Physics Offloading**: Mengurangi beban pemrosesan CPU utama hingga $\ge 95\%$ dengan melakukan komputasi fisika cairan SPH secara paralel penuh di GPU.
*   **Pipeline Modernization**: Menggantikan keterbatasan sistem otomatisasi build tradisional dengan skrip Python CLI interaktif untuk validasi sintaks shader offline, generasi Signed Distance Field (SDF), dan otomatisasi *baking* aset.
*   **High Fidelity Fluid Reconstruction**: Menyediakan sistem rendering cairan berkualitas tinggi menggunakan teknik *Screen-Space Fluid Shading* di Unity URP, membebaskan sistem dari beban meshing 3D dinamis yang mahal.
*   **Automated Scientific Reporting**: Menyediakan pustaka generator laporan bertenaga LaTeX yang menyusun file analisis PDF secara offline berisi metrik frame rate, penggunaan VRAM, dan konfigurasi parameter fisik secara instan.

---

## 3. User Roles

Sistem AeroSPH dirancang untuk mengakomodasi peran khusus dalam tim pengembang grafis:

### A. Graphics Engineer (Shader Developer)
*   **Kebutuhan**: Penulisan kernel HLSL Compute Shader yang bersih, optimalisasi memori Structured Buffers, dan pengurutan partikel paralel di GPU.
*   **Interaksi**: Memeriksa performa alokasi register GPU secara instan via modul CLI Python `validate` serta mengekspor data run-time ke generator laporan LaTeX.

### B. Technical Artist (Visual & Shading)
*   **Kebutuhan**: Kustomisasi visual air (warna air, transparansi Fresnel, kekuatan pembiasan cahaya, kehalusan efek filter bilateral) tanpa merusak kode fisika cairan.
*   **Interaksi**: Melakukan konfigurasi material visualisasi melalui properti material ShaderLab di Unity Inspector.

### C. Build & Pipeline Engineer (DevOps)
*   **Kebutuhan**: Memastikan kode shader grafis selalu aman dari error kompilasi lintas platform grafis API (Vulkan/Metal/DX), dan menyusun dokumen laporan performa bulanan secara otomatis.
*   **Interaksi**: Menjalankan perintah ekspor data, tes otomatis, dan pembuatan PDF laporan simulasi menggunakan skrip otomatisasi Python dalam rantai CI/CD.

---

## 4. Fitur Utama & Matriks Prioritas

Fitur-fitur AeroSPH dikelompokkan ke dalam tiga kategori prioritas utama: **P0** (Mutlak untuk MVP), **P1** (Kebutuhan Sistem Lanjut), dan **P2** (Opsional/Masa Depan).

### A. Komputasi Fisika SPH GPU (HLSL)
| Feature ID | Feature Name | Description | Priority | Status |
| :--- | :--- | :--- | :--- | :--- |
| **PHY-01** | Density & Pressure Solver | Perhitungan kerapatan partikel ($\rho_i$) dan tekanan air ($p_i$) berdasarkan Poly6 dan Tait state equation. | P0 | ⏳ Planning |
| **PHY-02** | Viscosity & Forces Solver | Akumulasi gaya gesek internal partikel (viskositas) dan gaya luar (gravitasi bumi). | P0 | ⏳ Planning |
| **PHY-03** | Spatial Grid Hashing | Pembagian ruang 3D menjadi koordinat grid integer untuk memotong neighbor search partikel. | P0 | ⏳ Planning |
| **PHY-04** | Bitonic Sort Implementation| Pengurutan data hash partikel secara paralel di GPU untuk memfasilitasi Spatial Partitioning. | P0 | ⏳ Planning |
| **PHY-05** | Bound Collisions | Tumbukan partikel dengan dinding penampung kubik. | P0 | ⏳ Planning |
| **PHY-06** | SDF Model Collisions | Pembacaan data volumetrik 3D Texture SDF untuk deteksi tumbukan partikel cairan dengan mesh dinamis. | P1 | ⏳ Planning |

### B. Post-Processing & Rendering (ShaderLab & Custom Render Feature)
| Feature ID | Feature Name | Description | Priority | Status |
| :--- | :--- | :--- | :--- | :--- |
| **REN-01** | Sphere Billboard Pass | Menggambar setiap koordinat partikel sebagai quad 2D yang meniru bentuk bola 3D. | P0 | ⏳ Planning |
| **REN-02** | Depth Extraction | Render kedalaman billboard partikel ke dalam tekstur render tersendiri. | P0 | ⏳ Planning |
| **REN-03** | Bilateral Blur Filter | Efek blur horizontal & vertikal khusus untuk menghaluskan kedalaman partikel air tanpa meluber ke luar tepian wadah. | P0 | ⏳ Planning |
| **REN-04** | Normal Reconstruction | Menghitung vektor normal air secara dinamis berdasarkan gradient kedalaman piksel yang telah diperhalus. | P0 | ⏳ Planning |
| **REN-05** | Shading & Refraction | Penulisan pass akhir material air dengan efek pembiasan Fresnel, refleksi specular, dan pewarnaan absorbsi cahaya. | P1 | ⏳ Planning |

### C. Pipeline & Otomatisasi (Python CLI & LaTeX)
| Feature ID | Feature Name | Description | Priority | Status |
| :--- | :--- | :--- | :--- | :--- |
| **CLI-01** | Shader Offline Compiler | Pengujian kompilasi sintaks HLSL menggunakan compiler eksternal (`dxc`/`fxc`) langsung dari baris perintah Python. | P0 | ⏳ Planning |
| **CLI-02** | SDF Voxelizer Generator | Pengekstrak model mesh `.obj` menjadi representasi grid density 3D biner untuk tumbukan statis di Unity. | P1 | ⏳ Planning |
| **CLI-03** | Headless Simulation Baker | Menjalankan Unity Editor mode senyap untuk simulasi dan menulis posisi partikel per-frame ke file JSON/CSV. | P1 | ⏳ Planning |
| **CLI-04** | PDF Report Generator | Menggunakan template engine Python untuk menyuntikkan data kinerja ke file `.tex` dan mengompilasinya menjadi PDF formal via LaTeX. | P1 | ⏳ Planning |

---

## 5. Kebutuhan Non-Fungsional (Non-Functional Requirements)

*   **Kinerja & Latensi**:
    *   Waktu *Dispatch* Compute Shader di GPU tidak boleh melebihi **6.5 milidetik (ms)** per frame untuk 100k partikel pada kartu grafis RTX 3060.
    *   Kecepatan kompilasi file LaTeX `.tex` menjadi PDF laporan tidak boleh melebihi **5.0 detik**.
*   **Kompatibilitas Grafis & Lingkungan**:
    *   HLSL Compute Shader harus kompatibel secara sintaks dengan DirectX Shader Model 5.0 (HLSL cs_5_0).
    *   Kompilasi PDF membutuhkan compiler LaTeX (`pdflatex`) yang kompatibel dengan standar pdfTeX 1.40+.
*   **Manajemen Memori GPU (VRAM)**:
    *   Maksimum kapasitas memori GPU teralokasi tidak boleh melebihi **1.2 GB VRAM** saat simulasi berjalan pada kapasitas partikel puncak (131.072 partikel), termasuk cache SDF Texture 3D.

---

## 6. Penanganan Masalah & Kode Error (Error Codes & Troubleshooting)

Berikut adalah daftar penanganan error terdefinisi untuk meminimalkan kegagalan sistem pada pipeline otomatisasi, GPU, dan LaTeX:

| Error Code | Error Category | Description | Mitigasi / Penanganan |
| :--- | :--- | :--- | :--- |
| **ERR_HLSL_COMPILE_FAIL** | Shader Compiler | Proses kompilasi offline shader HLSL gagal mendeteksi sintaks valid. | Hentikan pipeline otomatisasi Python, tampilkan baris kode shader yang bermasalah beserta log error compiler eksternal. |
| **ERR_GPU_OUT_OF_MEM** | GPU Allocator | VRAM GPU tidak mencukupi untuk alokasi `ComputeBuffer` atau Texture 3D. | Hentikan instansiasi scene Unity, lepaskan seluruh memori alokasi buffer grafis sebelumnya. |
| **ERR_SDF_GRID_OVERFLOW** | Voxelizer | Voxelizer Python mendeteksi ukuran mesh model `.obj` terlalu besar melebihi resolusi grid. | Normalisasi skala mesh model `.obj` ke dalam bounding box $1 \times 1 \times 1$ secara otomatis pada modul prapemrosesan Python. |
| **ERR_SPH_DIVERGED** | GPU Physics | Kecepatan partikel melonjak tak terhingga akibat gaya SPH yang tidak stabil. | Aktifkan *velocity clamping* di HLSL, paksa kecepatan maksimum partikel tidak melebihi batasan aman ($u_{max} \le 50.0$ unit/detik). |
| **ERR_LATEX_NOT_FOUND** | LaTeX Pipeline | Perintah `pdflatex` tidak ditemukan pada variabel PATH sistem operasi host. | Hentikan proses pembuatan PDF, cetak log warning, dan lakukan ekspor data *fallback* ke berkas laporan teks Markdown biasa (`.md`). |
| **ERR_LATEX_COMPILE_FAIL** | LaTeX Compiler | Proses kompilasi `.tex` oleh pdflatex menghasilkan log error (seperti syntax error atau package mismatch). | Cetak output log compiler LaTeX di terminal Python, tandai bagian baris LaTeX yang memicu overflow/syntax error untuk diinspeksi. |

---

## 7. Future Roadmap (Masa Depan)

*   **P1: Multi-Phase Fluids**: Dukungan komputasi interaksi fluida dengan berat jenis berbeda (seperti minyak dan air) menggunakan skema densitas multi-fluida.
*   **P1: Dynamic 2-Way Rigid Body Coupling**: Interaksi di mana gerakan partikel cairan dapat memicu gaya dorong pada objek rigidbody padat terapung dan sebaliknya di GPU.
*   **P2: OpenVDB Native Exporter**: Modul otomatisasi Python untuk menyusun data partikel cairan langsung ke file format industri `.vdb`.

---
*Status Dokumen: Disetujui untuk pengembangan.*
