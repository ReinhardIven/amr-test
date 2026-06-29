# Metodologi SLAM (Simultaneous Localization and Mapping)

Dokumen ini menjelaskan metodologi implementasi SLAM dan diagram alirnya pada *workspace* `amr_control` menggunakan paket **Slam Toolbox**.

## Algoritma SLAM: Slam Toolbox (Online Async)

Pada *workspace* ini, algoritma yang digunakan untuk pemetaan dan lokalisasi simultan adalah **Slam Toolbox** dalam mode **Online Asynchronous**. Algoritma ini merupakan pengembangan modern berbasis **Graph-based SLAM** yang menggunakan:
1. **Karto SLAM** sebagai backend pengolah graf (pose-graph).
2. **Ceres Solver** sebagai pustaka optimasi non-linear untuk mengoreksi akumulasi kesalahan posisi (*drift*) melalui optimasi graf pose dan deteksi putaran (*loop closure*).

---

## Persamaan Matematika SLAM

Secara matematis, algoritma Graph-based SLAM bekerja melalui dua tahap utama: pencocokan pindai (*scan matching*) dan optimasi graf pose (*pose graph optimization*).

### 1. Pencocokan Pindai (Scan Matching)
Untuk mencari pergeseran relatif (translasi dan rotasi) $T = (x, y, \theta)$ antara pemindaian LiDAR saat ini dengan peta grid pendudukan (*occupancy grid map*), Ceres-based scan matcher meminimalkan kuadrat kesalahan berikut:

\[\min_{T} \sum_{k} \left[ 1 - M(T \cdot p_k) \right]^2\]

Keterangan:
*   $p_k$: Koordinat 2D dari titik pantulan LiDAR ke-\(k\) dalam frame lokal sensor.
*   $T \cdot p_k$: Hasil transformasi titik pantulan tersebut ke koordinat global menggunakan perkiraan pose $T$.
*   $M(q)$: Nilai probabilitas okupansi pada sel grid peta di koordinat $q$ (bernilai $1$ jika terisi rintangan, dan $0$ jika kosong).

### 2. Optimasi Graf Pose (Pose Graph Optimization)
Lintasan robot digambarkan sebagai graf yang terdiri atas simpul (*nodes*) berupa pose robot $x = (x_1, \dots, x_N)$ dan sisi (*edges*) berupa kendala spasial $z_{ij}$ antar-pose. Kendala ini diperoleh dari odometri roda atau hasil pencocokan pindai deteksi putaran (*loop closure*).

Tujuan optimasi adalah mencari konfigurasi pose robot terbaik $x^*$ yang meminimalkan total galat kendala:

\[x^* = \arg\min_{x} \sum_{i,j} e_{ij}(x_i, x_j)^T \Omega_{ij} e_{ij}(x_i, x_j)\]

Keterangan:
*   $e_{ij}(x_i, x_j)$: Fungsi kesalahan (*error function*) yang mengukur selisih antara pengukuran sensor aktual $z_{ij}$ dengan perkiraan pengukuran teoretis $\hat{z}_{ij}(x_i, x_j)$:
    \[e_{ij}(x_i, x_j) = z_{ij}^{-1} \cdot (x_i^{-1} \cdot x_j)\]
*   $\Omega_{ij}$: Matriks informasi (*information matrix*), yaitu invers dari matriks kovariansi kesalahan sensor ($\Sigma_{ij}^{-1}$), yang merepresentasikan tingkat kepercayaan terhadap sensor tersebut.
*   Penyelesaian persamaan kuadrat terkecil non-linear di atas diselesaikan menggunakan metode **Levenberg-Marquardt (LM)** yang disediakan oleh **Ceres Solver**.

---

## Diagram Alir SLAM (Flowchart)

Berikut adalah diagram alir proses lokalisasi dan pemetaan menggunakan Slam Toolbox dengan latar belakang putih:

```mermaid
%%{init: {'theme': 'neutral', 'themeVariables': { 'primaryColor': '#ffffff', 'edgeColor': '#333333', 'background': '#ffffff' }}}%%
graph TD
    %% Styling
    classDef inputClass fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef nodeClass fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef outputClass fill:#ffffff,stroke:#333,stroke-width:2px;

    %% Subgraph Styles
    style Inputs fill:#ffffff,stroke:#333,stroke-width:1px;
    style SlamCore fill:#ffffff,stroke:#333,stroke-width:1px;
    style Outputs fill:#ffffff,stroke:#333,stroke-width:1px;

    %% Input Data
    subgraph Inputs [Input Data Sensor]
        A["Topik: /scan\n(Merged Laser Scans dari\nros2_laser_scan_merger)"]
        B["Transformasi TF: odom -> base_link\n(Dihasilkan oleh EKF Node)"]
    end
    class A,B inputClass;

    %% SLAM Core Processing
    subgraph SlamCore [Slam Toolbox - Online Async Processing]
        C["Ceres Scan Matcher"]
        D{"Apakah Pose Baru\nMerupakan Keyframe?"}
        E["Tambahkan Node Baru ke Graf"]
        F["Deteksi Loop Closure\n(Deteksi Putaran Lintasan)"]
        G["Ceres Solver\n(Optimasi Graf Pose via\nLevenberg-Marquardt)"]
        H["Update Peta Grid Lokal"]
    end
    class C,D,E,F,G,H nodeClass;

    A --> C
    B --> C
    C --> D
    D -->|Ya| E
    D -->|Tidak| C
    E --> F
    F -->|Constraint Baru Ditemukan| G
    E --> H
    G -->|Koreksi Graf Pose| H

    %% Outputs
    subgraph Outputs [Output Pemetaan & Navigasi]
        I["Topik: /map\n(Occupancy Grid Map)"]
        J["Transformasi TF: map -> odom"]
    end
    class I,J outputClass;

    H --> I
    G --> J
```
