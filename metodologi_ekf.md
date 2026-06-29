# Metodologi Implementasi EKF (Extended Kalman Filter)

Dokumen ini berisi penjelasan metodologi dan diagram alir (*flowchart*) fusi data sensor menggunakan *Extended Kalman Filter* (EKF) pada *workspace* `amr_control`.

## Diagram Alir Fusi Data EKF

Berikut adalah *flowchart* yang menggambarkan aliran data dari sensor fisik hingga estimasi posisi akhir robot yang diterbitkan ke dalam sistem ROS 2:

```mermaid
%%{init: {'theme': 'neutral', 'themeVariables': { 'primaryColor': '#ffffff', 'edgeColor': '#333333', 'background': '#ffffff' }}}%%
graph TD
    %% Styling
    classDef hardware fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef nodeClass fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef topicClass fill:#ffffff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    classDef configClass fill:#ffffff,stroke:#333,stroke-width:1px;

    %% Subgraph Styles
    style HW fill:#ffffff,stroke:#333,stroke-width:1px;
    style OdomProc fill:#ffffff,stroke:#333,stroke-width:1px;
    style IMUProc fill:#ffffff,stroke:#333,stroke-width:1px;
    style EKF fill:#ffffff,stroke:#333,stroke-width:1px;

    %% Subgraph Hardware
    subgraph HW [Perangkat Keras & Komunikasi]
        A[Roda & Encoder ZLAC] -->|Data Putaran| C[Teensy MCU]
        B[Sensor IMU BNO08x] -->|Data Inersia Mentah| C
        C -->|Koneksi Serial 115200| D["micro_ros_agent (Agent)"]
    end
    class A,B,C hardware;
    class D nodeClass;

    %% Aliran Topik Mentah
    D -->|Topik: /wheel_travel| E["odom_node.py (Odometry Calculator)"]
    D -->|Topik: /imu/data| F["imu_fixer.py (IMU Preprocessing)"]
    class E,F nodeClass;

    %% Pemrosesan Node
    subgraph OdomProc [Pemrosesan Odometri]
        E -->|Hitung Kinematika Diferensial| E1["Hitung Kecepatan Linier (Vx)\n& Kecepatan Sudut (Wz)"]
    end
    
    subgraph IMUProc [Pemrosesan IMU]
        F -->|Penyesuaian Data| F1["1. Stamp Waktu PC Ubuntu\n2. Set Frame ID 'imu_link'\n3. Set Matriks Kovarians (0.001)"]
    end

    %% Hasil Pemrosesan
    E1 -->|Topik: /odom| G["/odom (Hanya Vx yang difusi)"]
    F1 -->|Topik: /imu/data_fixed| H["/imu/data_fixed (Hanya Vyaw yang difusi)"]
    class G,H topicClass;

    %% EKF Fusion
    subgraph EKF [Fusi Sensor EKF]
        I["ekf_filter_node (robot_localization)"]
        J["ekf.yaml (Konfigurasi)"] -.->|Parameter 2D Mode & Fusi| I
    end
    class I nodeClass;
    class J configClass;

    G -->|Vx| I
    H -->|Vyaw| I
    
    %% Static TF
    K["static_transform_publisher"] -->|TF: base_link ke imu_link| I
    class K nodeClass;

    %% Output
    I -->|Menerbitkan TF Dinamis| L["TF: odom -> base_link"]
    I -->|Menerbitkan Hasil Fusi| M["Topik: /odometry/filtered"]
    class L,M hardware;
```

---

## Tahapan Metodologi

1. **Akuisisi Data**: Sensor Encoder Roda dan IMU BNO08x mengirimkan data ke Teensy MCU, yang kemudian diteruskan ke PC Ubuntu melalui jembatan **Micro-ROS Agent** via serial.
2. **Kalkulasi Odometri Roda (`odom_node.py`)**:
   * Membaca akumulasi jarak tempuh roda kiri dan kanan dari topik `/wheel_travel`.
   * Menghitung kecepatan linier ($V_x$) menggunakan kinematika differential drive dengan lebar sumbu roda (*wheelbase*) $0,55$ m.
   * Menerbitkan data kecepatan ke topik `/odom`.
3. **Penyelarasan IMU (`imu_fixer.py`)**:
   * Membaca topik `/imu/data`.
   * Menyelaraskan *timestamp* dengan PC Ubuntu, mengubah `frame_id` menjadi `imu_link`, dan menambahkan matriks kovarians diagonal sebesar `0.001` untuk mereduksi derau.
   * Menerbitkan data ke topik `/imu/data_fixed`.
4. **Transformasi Koordinat Statis**:
   * Node `static_transform_publisher` menerbitkan hubungan koordinat antara pusat geometri robot (`base_link`) dengan posisi fisik sensor IMU (`imu_link`).
5. **Estimasi EKF (`robot_localization`)**:
   * Fusi data dilakukan pada frekuensi **30.0 Hz** menggunakan mode planar 2D.
   * Mengambil kecepatan linier ($V_x$) dari `/odom` untuk melacak perpindahan translasi.
   * Mengambil kecepatan sudut yaw ($V_{yaw}$) dari `/imu/data_fixed` untuk mengunci orientasi hadap robot secara akurat.
   * Hasil penyaringan diterbitkan ke topik `/odometry/filtered` dan transformasi TF dinamis `odom` ke `base_link` dipublikasikan secara otomatis.
