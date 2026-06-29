# Analisis Sudut Parameter 180 Derajat pada Konfigurasi Dual LiDAR

Dokumen ini menjelaskan mengapa parameter sudut sapuan pada kedua LiDAR dikonfigurasi terbuka hingga 180 derajat (`laserAngleMin: -180.0` dan `laserAngleMax: 180.0`) menggunakan acuan model **AMR.urdf**.

---

## 1. Identifikasi Parameter Aktual (Berdasarkan AMR.urdf & params.yaml)

Berdasarkan berkas URDF proyek yang benar yaitu **AMR.urdf** dan file konfigurasi `params.yaml`, parameter posisi dan orientasi kedua LiDAR diatur sebagai berikut:

*   **LiDAR 1 (Belakang-Kiri)**:
    *   Fisik URDF: `xyz="-0.341 0.294 0.0446"`, `rpy="0 0 -0.785398"` (~ $-45.0^\circ$)
    *   Tuning di `params.yaml`: `laser1XOff: -0.341`, `laser1YOff: 0.330`, `laser1Alpha: -39.0`
    *   Sudut Sapuan: `laser1AngleMin: -180.0` hingga `laser1AngleMax: 180.0`
*   **LiDAR 2 (Depan-Kanan)**:
    *   Fisik URDF: `xyz="0.341 -0.294 0.0446"`, `rpy="0 0 2.35619"` (~ $135.0^\circ$)
    *   Tuning di `params.yaml`: `laser2XOff: 0.341`, `laser2YOff: -0.294`, `laser2Alpha: 140.0`
    *   Sudut Sapuan: `laser2AngleMin: -180.0` hingga `laser2AngleMax: 180.0`

---

## 2. Mengapa Parameter Sudut Dibuka Penuh ke 180 Derajat?

Penyusunan parameter sudut sapuan minimum `-180.0` dan maksimum `180.0` derajat (yang secara total mencakup **360 derajat lingkaran penuh** untuk masing-masing LiDAR) memiliki beberapa alasan teknis yang sangat penting untuk performa robot:

### A. Memaksimalkan Kemampuan Fisik Sensor ($360^\circ$ FOV)
LiDAR YDLidar yang terpasang pada robot secara fisik merupakan sensor pemindai berputar $360^\circ$. Dengan mengatur parameter pembatas sudut dari $-180^\circ$ ke $180^\circ$, kita membuka seluruh kapasitas pemindaian sensor tanpa melakukan pemotongan data secara buatan (*software cropping*) di tingkat driver maupun node merger (`ros2_laser_scan_merger`).

### B. Memperluas Area Tumpang Tindih (*Overlap Area*) untuk Kalibrasi
Karena kedua LiDAR memindai $360^\circ$ penuh, kedua sensor tersebut akan mendeteksi dinding/objek yang sama di hampir seluruh arah sapuan samping kiri dan kanan robot (kecuali area yang secara fisik terhalang oleh tiang robot itu sendiri).
*   **Keuntungan**: Semakin luas area tumpang tindih (*overlap*) antara laser merah (Depan-Kanan) dan laser biru (Belakang-Kiri), semakin banyak data fitur lingkungan yang dapat digunakan oleh program merger untuk mencocokkan garis. Ini mempermudah proses penyelarasan visual (*alignment*) saat melakukan tuning menggunakan papan datar.

### C. Mengandalkan Filter Jarak (*Range Filter*) Alih-alih Potong Sudut
Jika kita membatasi sudut laser secara ketat (misal hanya $-110^\circ$ ke $110^\circ$), kita mungkin secara tidak sengaja membuang data laser yang valid dari luar robot. Dengan membukanya penuh ke $[-180^\circ, 180^\circ]$:
*   Titik laser yang membentur bodi fisik robot disaring secara alami menggunakan parameter jarak minimum (`range_min: 0.03` meter) pada node `pointcloud_to_laserscan`.
*   Data laser jarak jauh yang melewati sasis robot tetap dapat ditangkap dan digunakan untuk membantu lokalisasi SLAM.
