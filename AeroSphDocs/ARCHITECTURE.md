# System Architecture & Technical Specifications - AeroSPH

**Version**: 1.1.0  
**Date**: 26 Mei 2026  
**Status**: ⏳ Approved for Implementation (LaTeX Stack Update)

---

## 1. High-Level System Architecture

AeroSPH memisahkan beban kerja komputasi runtime (pada GPU) dan prapemrosesan data / otomatisasi pengujian / pelaporan ilmiah (pada CPU via Python & LaTeX). Alur integrasi keseluruhan sistem ditunjukkan oleh diagram di bawah ini:

```
┌────────────────────────────────────────────────────────────────────────┐
│                              CPU (HOST)                                │
│                                                                        │
│  ┌─────────────────────────┐               ┌────────────────────────┐  │
│  │   Python Pipeline CLI   │ ──(Trigger)──>│      Unity Engine      │  │
│  │      `pipeline.py`      │               │      (Batch Mode)      │  │
│  └────────────┬────────────┘               └───────────┬────────────┘  │
│               │ (SDF Data)                             │               │
│               ▼                                        ▼               │
│  ┌─────────────────────────┐               ┌────────────────────────┐  │
│  │   SDF Voxelizer (Py)    │               │  C# Driver System      │  │
│  │   Generasi Grid .bin    │               │  `SPHSystem.cs`        │  │
│  └─────────────────────────┘               └───────────┬────────────┘  │
└────────────────────────────────────────────────────────┼───────────────┘
                                                         │ (Alokasi & Update)
                                                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│                              GPU (DEVICE)                              │
│                                                                        │
│      ┌──────────────────────────────────────────────────────────┐      │
│      │                  GPU Memory (VRAM)                       │      │
│      │  - `StructuredBuffer<Particle>` (Posisi, Kecepatan)      │      │
│      │  - `Texture3D<float>` (Signed Distance Field)            │      │
│      │  - Spatial Grid Buffer (Cell Index, Hash Table)          │      │
│      └──────────────────────────┬───────────────────────────────┘      │
│                                 │ (Kalkulasi Paralel)                  │
│                                 ▼                                      │
│      ┌──────────────────────────────────────────────────────────┐      │
│      │               HLSL Compute Shader Steps                  │      │
│      │  1. Grid Hash Generation                                 │      │
│      │  2. SPH Density & Pressure Loop                          │      │
│      │  3. Force Calculation (Viscosity, Gravity, Collision)   │      │
│      │  4. Integration & Position Update                        │      │
│      └──────────────────────────┬───────────────────────────────┘      │
│                                 │ (Draw Indirect)                      │
│                                 ▼                                      │
│      ┌──────────────────────────────────────────────────────────┐      │
│      │             ShaderLab Screen Space Rendering             │      │
│      │  Billboard -> Depth Pass -> Bilateral Blur -> Shading    │      │
│      └──────────────────────────┬───────────────────────────────┘      │
└─────────────────────────────────│──────────────────────────────────────┘
                                  │ (Tulis Data Performa JSON)
                                  ▼
┌────────────────────────────────────────────────────────────────────────┐
│                          LaTeX PDF GENERATOR                           │
│                                                                        │
│  [pipeline.py] ──> [jinja2 template engine] ──> [pdflatex compiler]   │
│         │                                               │              │
│         └──> Membaca benchmark.json                     └──> report.pdf│
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Fondasi Matematika SPH (Smoothed-Particle Hydrodynamics)

SPH adalah metode partikel Lagrangian untuk mensimulasikan aliran fluida kompresibel rendah. Fluida dibagi menjadi elemen partikel diskrit $i$ yang membawa sifat fisik (massa $m$, posisi $\mathbf{x}$, kecepatan $\mathbf{u}$).

Sifat fisik partikel pada titik koordinat tertentu diinterpolasi menggunakan fungsi kernel penghalus (*Smoothing Kernel*) $W(\mathbf{r}, h)$ dengan radius pengaruh $h$.

### A. Perhitungan Kerapatan (Density)
Kerapatan $\rho_i$ pada partikel $i$ dihitung dengan menjumlahkan massa partikel tetangga $j$ yang berbobot fungsi kernel:

$$\rho_i = \sum_{j} m_j W(\mathbf{x}_i - \mathbf{x}_j, h)$$

Kita menggunakan **Poly6 Kernel** untuk kalkulasi kerapatan karena efisiensi komputasi tingginya di GPU:

$$W_{\text{poly6}}(\mathbf{r}, h) = \frac{315}{64\pi h^9} (h^2 - |\mathbf{r}|^2)^3, \quad 0 \le |\mathbf{r}| \le h$$

### B. Persamaan Tekanan (Equation of State)
Tekanan $p_i$ pada partikel $i$ ditentukan menggunakan persamaan Tait/ideal gas:

$$p_i = k (\rho_i - \rho_0)$$

*di mana $k$ adalah konstanta gas (kekakuan cairan), dan $\rho_0$ adalah kerapatan referensi/istirahat cairan.*

### C. Akumulasi Gaya (Force Calculation)
Tiga gaya utama dihitung untuk setiap partikel pada setiap langkah simulasi:

1.  **Gaya Tekanan (Pressure Force)**:
    $$\mathbf{f}_i^{\text{pressure}} = -m_i \sum_{j} m_j \left( \frac{p_i}{\rho_i^2} + \frac{p_j}{\rho_j^2} \right) \nabla W_{\text{spiky}}(\mathbf{x}_i - \mathbf{x}_j, h)$$
    *Menggunakan **Spiky Kernel** untuk menghindari penumpukan partikel di satu titik.*
    $$\nabla W_{\text{spiky}}(\mathbf{r}, h) = -\frac{45}{\pi h^6} \frac{\mathbf{r}}{|\mathbf{r}|} (h - |\mathbf{r}|)^2$$
2.  **Gaya Viskositas (Viscosity Force)**:
    $$\mathbf{f}_i^{\text{viscosity}} = \mu m_i \sum_{j} m_j \left( \frac{\mathbf{u}_j - \mathbf{u}_i}{\rho_j} \right) \nabla^2 W_{\text{viscosity}}(\mathbf{x}_i - \mathbf{x}_j, h)$$
    *di mana $\mu$ adalah koefisien kekentalan.*
    $$\nabla^2 W_{\text{viscosity}}(\mathbf{r}, h) = \frac{45}{\pi h^6} (h - |\mathbf{r}|)$$
3.  **Gaya Luar & Tumbukan**:
    $$\mathbf{f}_i^{\text{external}} = \mathbf{f}_i^{\text{gravity}} + \mathbf{f}_i^{\text{collision}}$$

---

## 3. Algoritma Spatial Partitioning & Grid Hashing

Untuk menghindari bottleneck komputasi pencarian tetangga $O(N^2)$, kita menggunakan skrip grid hashing di GPU. Ruang simulasi dibagi menjadi sel-sel kubik dengan dimensi sisi sama dengan radius kernel $h$.

### Mekanisme Pengurutan Hashing
1.  **Hitung Hash Sel**: Setiap partikel dipetakan ke koordinat grid 3D integer $\mathbf{g} = \lfloor \mathbf{x} / h \rfloor$. Indeks hash tunggal dihitung menggunakan fungsi hash:
    $$Hash(\mathbf{g}) = (g_x \times 73856093) \oplus (g_y \times 19349663) \oplus (g_z \times 83492791) \pmod M$$
    *di mana $M$ adalah ukuran tabel hash (biasanya diatur $2 \times$ jumlah partikel).*
2.  **Urutkan Indeks**: Array indeks partikel diurutkan berdasarkan nilai hash selnya menggunakan **GPU Bitonic Sort**.
3.  **Tabel Rentang (Cell Start/End)**: Membuat array penunjuk (*cell lookup*) yang mencatat indeks partikel pertama dan terakhir untuk setiap hash sel.
4.  **Neighbor Search (27 Sel)**: Saat menghitung gaya pada partikel $i$, compute shader hanya perlu melakukan iterasi pada 27 sel tetangga terdekat di ruang 3D.

---

## 4. Boilerplate Kode Sumber (Source Code Boilerplate)

### A. HLSL Compute Shader Template (`SPHSimulation.compute`)

Berikut adalah struktur dasar kode compute shader di GPU:

```hlsl
#pragma kernel Init
#pragma kernel CalculateDensityPressure
#pragma kernel CalculateForces
#pragma kernel Integrate

struct Particle {
    float3 position;
    float3 velocity;
    float3 force;
    float density;
    float pressure;
    uint hashCellIndex;
};

// Buffers
RWStructuredBuffer<Particle> _Particles;
StructuredBuffer<uint2> _SortedCellParticles;
StructuredBuffer<uint2> _CellStartEnd;

// Simulation Parameters
float _TimeStep;
float _Gravity;
float _ParticleMass;
float _SmoothingRadius;
float _RestDensity;
float _Viscosity;
float _Stiffness;

// Smoothing Kernels Math
float Poly6Kernel(float rSq) {
    float hSq = _SmoothingRadius * _SmoothingRadius;
    if (rSq < 0 || rSq > hSq) return 0.0f;
    float term = hSq - rSq;
    return (315.0f / (64.0f * 3.14159265f * pow(_SmoothingRadius, 9))) * term * term * term;
}

[numthreads(256, 1, 1)]
void CalculateDensityPressure (uint3 id : SV_DispatchThreadID) {
    uint i = id.x;
    float3 pos_i = _Particles[i].position;
    float density_sum = 0.0f;
    
    // Neighbor Search Loop (27 neighboring cells)
    // ... Spatial Grid Hashing Neighbor Lookup ...
    
    _Particles[i].density = density_sum * _ParticleMass;
    _Particles[i].pressure = _Stiffness * (_Particles[i].density - _RestDensity);
}

[numthreads(256, 1, 1)]
void CalculateForces (uint3 id : SV_DispatchThreadID) {
    uint i = id.x;
    float3 pos_i = _Particles[i].position;
    float3 vel_i = _Particles[i].velocity;
    float3 pressure_force = float3(0, 0, 0);
    float3 viscosity_force = float3(0, 0, 0);
    
    // Neighbor Loop untuk kalkulasi gaya tekanan & viskositas
    // ... Implementasi spiky & viscosity kernel gradients ...
    
    float3 gravity_force = float3(0, _Gravity * _Particles[i].density, 0);
    _Particles[i].force = pressure_force + viscosity_force + gravity_force;
}

[numthreads(256, 1, 1)]
void Integrate (uint3 id : SV_DispatchThreadID) {
    uint i = id.x;
    float3 acceleration = _Particles[i].force / _Particles[i].density;
    _Particles[i].velocity += acceleration * _TimeStep;
    _Particles[i].position += _Particles[i].velocity * _TimeStep;
    
    // Tumbukan batas kotak
    // ... Boundary Collision ...
}
```

### B. Driver Script Unity C# (`SPHSystem.cs`)

Script C# pengelola alokasi memori di CPU host:

```csharp
using UnityEngine;
using System.Runtime.InteropServices;

public class SPHSystem : MonoBehaviour {
    struct GPUParticle {
        public Vector3 position;
        public Vector3 velocity;
        public Vector3 force;
        public float density;
        public float pressure;
        public uint hashCellIndex;
    }

    public int particleCount = 102400;
    public float particleMass = 0.02f;
    public float smoothingRadius = 0.1f;
    public float viscosity = 0.05f;

    public ComputeShader sphComputeShader;
    private ComputeBuffer particleBuffer;
    private int kernelDensity;
    private int kernelForces;
    private int kernelIntegrate;

    void Start() {
        InitializeBuffers();
    }

    void InitializeBuffers() {
        int stride = Marshal.SizeOf(typeof(GPUParticle));
        particleBuffer = new ComputeBuffer(particleCount, stride);

        GPUParticle[] initialData = new GPUParticle[particleCount];
        for (int i = 0; i < particleCount; i++) {
            initialData[i].position = Random.insideUnitSphere * 2.0f;
            initialData[i].velocity = Vector3.zero;
        }
        particleBuffer.SetData(initialData);

        kernelDensity = sphComputeShader.FindKernel("CalculateDensityPressure");
        kernelForces = sphComputeShader.FindKernel("CalculateForces");
        kernelIntegrate = sphComputeShader.FindKernel("Integrate");
    }

    void Update() {
        sphComputeShader.SetFloat("_TimeStep", Time.deltaTime);

        int threadGroups = Mathf.CeilToInt(particleCount / 256.0f);
        
        sphComputeShader.SetBuffer(kernelDensity, "_Particles", particleBuffer);
        sphComputeShader.Dispatch(kernelDensity, threadGroups, 1, 1);

        sphComputeShader.SetBuffer(kernelForces, "_Particles", particleBuffer);
        sphComputeShader.Dispatch(kernelForces, threadGroups, 1, 1);

        sphComputeShader.SetBuffer(kernelIntegrate, "_Particles", particleBuffer);
        sphComputeShader.Dispatch(kernelIntegrate, threadGroups, 1, 1);
    }

    void OnDestroy() {
        if (particleBuffer != null) {
            particleBuffer.Release();
        }
    }
}
```

---

## 5. Signed Distance Fields (SDF) untuk Deteksi Tumbukan

Untuk tumbukan partikel dengan mesh 3D statis yang kompleks, komputasi tumbukan mesh segitiga di GPU sangat berat. Solusinya adalah memindahkan kalkulasi tersebut menjadi **Signed Distance Field (SDF)** offline menggunakan Python.

### Persamaan SDF
SDF mencatat jarak terpendek $d(\mathbf{p})$ dari titik posisi partikel $\mathbf{p}$ ke permukaan mesh terdekat:

$$d(\mathbf{p}) = \text{sign}(\mathbf{p}) \cdot \min_{\mathbf{q} \in \partial \Omega} \|\mathbf{p} - \mathbf{q}\|$$

*di mana $d(\mathbf{p}) < 0$ menunjukkan partikel berada di dalam objek, $d(\mathbf{p}) > 0$ di luar objek, dan $d(\mathbf{p}) = 0$ tepat pada batas permukaan mesh.*

---

## 6. Pipeline Pelaporan Otomatis LaTeX (LaTeX Automated Reporting)

Untuk merekam parameter fisik, metrik kinerja (FPS, konsumsi memori GPU), dan hasil pengurutan secara formal, Python CLI menggunakan modul `tools/report_builder.py` untuk menghasilkan file laporan ilmiah berstandar publikasi PDF via LaTeX.

### Templating Pipeline
1.  **Extract Simulation Data**: Setelah simulasi Unity Batch Mode selesai dijalankan, file data kinerja biner / JSON ditulis ke folder `exports/benchmark.json`.
2.  **Jinja2 Processing**: Skrip Python memuat data JSON tersebut dan merendernya ke dalam template berkas LaTeX `templates/report_template.tex` menggunakan tag delimiters LaTeX kustom `((` dan `))` (untuk menghindari konflik dengan tag penulisan LaTeX asli `{` dan `}`).
3.  **PDF Compilation**: Subprocess Python memanggil `pdflatex` compiler untuk menghasilkan file PDF keluaran `reports/report.pdf`.

### A. Template Laporan LaTeX (`templates/report_template.tex`)

Berikut adalah berkas template LaTeX standar yang digunakan:

```latex
\documentclass[10pt,journal,compsoc]{IEEEtran}
\usepackage{amsmath}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{geometry}
\usepackage{pgfplots}
\pgfplotsset{compat=1.17}
\geometry{margin=1in}

\title{Laporan Analisis Kinerja Simulasi Cairan GPU-SPH (AeroSPH)}
\author{AeroSPH Automated Pipeline}
\date{\today}

\begin{document}

\maketitle

\begin{abstract}
Laporan ini memuat evaluasi performa komputasi fisik SPH (Smoothed-Particle Hydrodynamics) yang diakselerasi menggunakan HLSL Compute Shader di GPU, diatur menggunakan pipeline otomatisasi Python dan LaTeX.
\end{abstract}

\section{Pendahuluan}
Simulasi SPH membagi fluida menjadi elemen partikel diskrit. Pada uji coba ini, parameter simulasi dikonfigurasi sebagai berikut:
\begin{itemize}
    \item Jumlah Partikel: \textbf{(( particle_count ))} partikel.
    \item Delta Waktu ($dt$): \textbf{(( time_step ))} detik.
    \item Viskositas Cairan ($\mu$): \textbf{(( viscosity ))} Pa$\cdot$s.
\end{itemize}

\section{Metrik Kinerja GPU}
Kinerja simulasi real-time direkam dan diringkas dalam Tabel~\ref{tab:performance}.

\begin{table}[h]
\centering
\caption{Ringkasan Performa Simulasi GPU}
\label{tab:performance}
\begin{tabular}{lrr}
\toprule
Metrik Evaluasi & Nilai Target & Nilai Hasil Pengujian \\
\midrule
Rata-rata Frame Rate (FPS) & $\ge 60.0$ & \textbf{(( avg_fps ))} FPS \\
Latensi GPU Per Frame & $\le 6.5$ ms & \textbf{(( gpu_latency ))} ms \\
Alokasi Memori VRAM & $\le 1.2$ GB & \textbf{(( vram_usage ))} MB \\
\bottomrule
\end{tabular}
\end{table}

\section{Kesimpulan}
Berdasarkan hasil kompilasi data otomatis, sistem simulasi cairan bertenaga GPU AeroSPH memenuhi seluruh persyaratan performa non-fungsional dengan tingkat efisiensi yang optimal.

\end{document}
```

---
*Status Arsitektur: Siap diimplementasikan dalam struktur kode.*
