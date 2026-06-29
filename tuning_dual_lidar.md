# Panduan Tuning & Kalibrasi Dual LiDAR (LiDAR Depan-Kanan & Belakang-Kiri)

Dokumen ini menjelaskan prosedur kalibrasi praktis menggunakan **papan datar** atau **dinding rata** berdasarkan parameter model **AMR.urdf** dan file konfigurasi `params.yaml`.

---

## 1. Konfigurasi Awal (Berdasarkan AMR.urdf & params.yaml)

Robot AMR menggunakan **dua buah LiDAR BNO YDLidar** yang diletakkan secara diagonal pada sasis robot:
*   **LiDAR 1 (Belakang-Kiri)**:
    *   Fisik URDF: `xyz="-0.341 0.294 0.0446"`, `rpy="0 0 -0.785398"`
    *   Parameter di `params.yaml`: `laser1XOff: -0.341`, `laser1YOff: 0.330`, `laser1Alpha: -39.0`
*   **LiDAR 2 (Depan-Kanan)**:
    *   Fisik URDF: `xyz="0.341 -0.294 0.0446"`, `rpy="0 0 2.35619"`
    *   Parameter di `params.yaml`: `laser2XOff: 0.341`, `laser2YOff: -0.294`, `laser2Alpha: 140.0`

### Mengapa Tuning Diperlukan?
Meskipun posisi LiDAR dirancang secara presisi di perangkat lunak CAD/URDF, pada perakitan fisik nyata selalu ada toleransi pemasangan (*assembly error*). Selisih posisi beberapa milimeter atau sudut beberapa derajat saja akan menyebabkan efek **ghosting** pada peta RViz (dinding tunggal terdeteksi ganda/tumpang tindih). Oleh karena itu, penyetelan halus (*fine-tuning*) parameter `params.yaml` pada paket `ros2_laser_scan_merger` mutlak diperlukan.

---

## 2. Metode Tuning Menggunakan Papan Datar (Flat Board Calibration)

Metode kalibrasi ini memanfaatkan benda fisik lurus, seperti **papan kayu panjang datar** atau **dinding ruangan**, untuk dijadikan acuan penyelarasan visual di RViz.

### Langkah-langkah Prosedur Kalibrasi:

1.  **Persiapan Lingkungan & Robot**:
    *   Letakkan robot secara paralel dekat dengan sebuah papan datar panjang atau dinding rata (jarak ideal sekitar 1–2 meter).
    *   Nyalakan robot dan jalankan file peluncuran utama (`amr_launch.py`) yang otomatis mengaktifkan `ros2_laser_scan_merger` dan membuka **RViz2**.

2.  **Visualisasi Warna Sensor di RViz**:
    *   Kedua LiDAR dikonfigurasi dengan warna berbeda di `params.yaml` untuk mempermudah identifikasi:
        *   **LiDAR 1 (Belakang-Kiri) - Merah**: `laser1R: 255`, `laser1G: 0`, `laser1B: 0`.
        *   **LiDAR 2 (Depan-Kanan) - Biru** (dalam konfigurasi visualizer): `laser2B: 255`, `laser2R: 0`, `laser2G: 0`.
    *   Pada layar RViz, perhatikan titik-titik laser merah dan biru yang memantul dari papan datar. Jika koordinatnya belum selaras, garis merah dan biru akan terlihat terpisah (paralel ganda) atau saling bersilangan.

3.  **Proses Penyetelan Parameter (Tuning)**:
    Ubah nilai parameter pada file `params.yaml` secara bertahap sambil memantau perubahan visualnya di RViz:
    
    *   **Langkah A: Kalibrasi Rotasi (Yaw Angle - Alpha)**:
        *   Sesuaikan parameter rotasi `laser1Alpha` (Belakang-Kiri) dan `laser2Alpha` (Depan-Kanan) dengan langkah perubahan kecil (misalnya tiap 0.5 derajat).
        *   *Tujuan*: Membuat garis titik merah (LiDAR 1) dan garis titik biru (LiDAR 2) pada papan acuan menjadi **sejajar/paralel** (memiliki kemiringan sudut yang sama).
        
    *   **Langkah B: Kalibrasi Translasi (Offset X dan Y)**:
        *   Sesuaikan nilai `laser1XOff`/`laser1YOff` dan `laser2XOff`/`laser2YOff` dengan langkah perubahan milimeter (misalnya tiap 0.002 meter / 2 mm).
        *   *Tujuan*: Menggeser garis paralel merah dan biru tersebut hingga **saling bertumpuk (overlap) secara sempurna** menjadi satu garis lurus tipis tunggal.

4.  **Pengujian dan Validasi**:
    *   Putar robot secara perlahan menghadap papan dengan sudut-sudut berbeda.
    *   Pastikan dalam setiap sudut robot, garis pantulan dari papan datar tersebut tetap menyatu secara solid dan tidak pecah menjadi dua warna terpisah.
    *   Simpan parameter hasil tuning tersebut di `params.yaml` setelah selesai.

---

## 3. Diagram Alir (Flowchart) Prosedur Kalibrasi

Berikut adalah diagram alir dari prosedur kalibrasi Dual LiDAR:

```mermaid
%%{init: {'theme': 'neutral', 'themeVariables': { 'primaryColor': '#ffffff', 'edgeColor': '#333333', 'background': '#ffffff' }}}%%
graph TD
    %% Styling
    classDef startEnd fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef stepClass fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef condClass fill:#ffffff,stroke:#333,stroke-width:2px;

    %% Nodes
    Start([Mulai Kalibrasi])
    Step1[Posisikan robot dekat papan datar / dinding lurus]
    Step2["Jalankan amr_launch.py\n(Mengaktifkan merger & membuka RViz2)"]
    Step3["Warnai laser di RViz2\n(LiDAR 1: Merah, LiDAR 2: Biru)"]
    Step4[Amati pantulan titik laser pada papan acuan]
    
    Cond1{"Apakah kedua garis\npantulan sejajar/paralel?"}
    Act1["Tuning Parameter Rotasi (Alpha)\ndi params.yaml secara bertahap"]
    
    Cond2{"Apakah kedua garis\nsaling berhimpit (overlap)?"}
    Act2["Tuning Parameter Translasi (XOff & YOff)\ndi params.yaml secara bertahap"]
    
    Step5[Putar robot perlahan untuk uji sudut lain]
    Cond3{"Apakah garis tetap menyatu\ndi semua sudut?"}
    Act3[Simpan konfigurasi permanen di params.yaml]
    End([Selesai])

    %% Connections
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Cond1
    
    Cond1 -->|Tidak| Act1
    Act1 --> Step4
    
    Cond1 -->|Ya| Cond2
    
    Cond2 -->|Tidak| Act2
    Act2 --> Step4
    
    Cond2 -->|Ya| Step5
    Step5 --> Cond3
    
    Cond3 -->|Tidak| Cond1
    Cond3 -->|Ya| Act3
    Act3 --> End

    %% Classes
    class Start,End startEnd;
    class Step1,Step2,Step3,Step4,Step5,Act1,Act2,Act3 stepClass;
    class Cond1,Cond2,Cond3 condClass;
```
