# DOKUMENTASI LAUNCH TERMINAL — AMR ROBOT
## Update: 27 Juni 2026

---

## ARSITEKTUR SISTEM

```
┌─────────────────────────────────────────────────────────────────┐
│                      HARDWARE LAYER                             │
│  Teensy (Micro-ROS) ──── /dev/ttyACM0 ──── Ubuntu PC          │
│  ZLAC Motor L  ─────────────────────────── /dev/ttyUSB0 (ZLAC) │
│  YDLidar Depan ─────────────────────────── /dev/ttyUSB1        │
│  YDLidar Belakang ──────────────────────── /dev/ttyUSB0 (lidar)│
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    TERMINAL 1 (amr_launch.py)                   │
│                                                                 │
│  micro_ros_agent ──► /wheel_travel ──► odom_node.py ──► /odom  │
│                  └─► /imu/data ──► imu_fixer.py ──► /imu/data_fixed │
│                                                                 │
│  EKF (robot_localization)                                       │
│    Input  : /odom + /imu/data_fixed                             │
│    Output : /odometry/filtered + TF odom→base_link             │
│                                                                 │
│  YDLidar Depan  (ttyUSB1) ──► /front_scan ──┐                  │
│  YDLidar Belakang (ttyUSB0) ──► /rear_scan ─┤                  │
│                                  Merger ─────► /scan           │
│                                                                 │
│  velocityinvert.py                                              │
│    Subscribe: /cmd_vel_raw  →  Publish: /cmd_vel               │
│    (motor terbalik fisik, perlu inversi ×-1)                   │
│                                                                 │
│  robot_state_publisher + RViz2                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    TERMINAL 2 (nav2_launch.py)                  │
│                                                                 │
│  map_server ──────────── peta_ruangan_baru.yaml                 │
│  amcl ────────────────── /scan ──► TF map→odom                 │
│  planner_server ─────── Global Path (A*)                        │
│  controller_server ──── Local Controller (DWB)                  │
│  behavior_server ──────  Recovery (spin, backup)                │
│  bt_navigator ─────────  Terima "2D Nav Goal" dari RViz        │
│                                                                 │
│  OUTPUT: /cmd_vel_raw ──► velocityinvert.py ──► /cmd_vel       │
│                              ──► Micro-ROS Teensy ──► Motor    │
└─────────────────────────────────────────────────────────────────┘
```

---

## TERMINAL 1 — HARDWARE + SENSOR + EKF

```bash
# Step 1: Build laser scan merger
cd ~/amr_control/amr_ws
colcon build --packages-select ros2_laser_scan_merger

# Step 2: Permission device
sudo chmod a+rw /dev/ttyACM0
sudo chmod 777 /dev/ttyUSB0
sudo chmod 777 /dev/ttyUSB1

# Step 3: Source (install/ ada di amr_ws/, bukan amr_control/)
source ~/amr_control/amr_ws/install/setup.bash

# Step 4: Launch
cd ~/amr_control
ros2 launch amr_launch.py
```

**Yang dijalankan secara otomatis oleh `amr_launch.py`:**
| Node | Fungsi |
|------|--------|
| `micro_ros_agent` | Jembatan Teensy ↔ ROS 2 via `/dev/ttyACM0` |
| `odom_node.py` | Hitung odometri roda dari `/wheel_travel` |
| `velocityinvert.py` | Bridge `/cmd_vel_raw` → invert → `/cmd_vel` → Teensy |
| `imu_fixer.py` | Relay + fix timestamp IMU → `/imu/data_fixed` |
| `ekf_node` | Fuse odom + IMU → `/odometry/filtered` |
| `static_transform_publisher` | TF statis `base_link → imu_link` |
| `ydlidar_front` | Lidar depan `/dev/ttyUSB1` → `/front_scan` |
| `ydlidar_rear` | Lidar belakang `/dev/ttyUSB0` → `/rear_scan` |
| `ros2_laser_scan_merger` | Gabung dua scan → `/scan` |
| `robot_state_publisher` | Publikasi TF dari URDF |
| `joint_state_publisher` | Publikasi joint states |
| `rviz2` | Visualisasi |

---

## TERMINAL 2 — NAV2 AUTONOMOUS NAVIGATION

```bash
# Source workspace dulu (wajib agar paket Nav2 ditemukan)
source ~/amr_control/amr_ws/install/setup.bash

# Launch dengan path lengkap (tidak perlu masuk folder)
ros2 launch /home/rein/amr_control/nav2_launch.py
```

**Yang dijalankan:**
| Node | Fungsi |
|------|--------|
| `map_server` | Load `peta_ruangan_baru.yaml` → topic `/map` |
| `amcl` | Lokalisasi partikel filter → TF `map→odom` |
| `planner_server` | Global path planner NavFn A* |
| `controller_server` | Local controller DWB → `/cmd_vel_raw` |
| `behavior_server` | Recovery: spin, backup |
| `smoother_server` | Haluskan global path |
| `velocity_smoother` | Haluskan akselerasi |
| `bt_navigator` | Terima goal dari RViz/klien Nav2 |
| `lifecycle_manager` | Manage lifecycle semua node |

---

## TERMINAL 3 — MANUAL CONTROLLER (Opsional / Override)

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
  --ros-args -r cmd_vel:=/cmd_vel_raw \
  -p speed:=0.15 \
  -p turn:=0.15
```

> ⚠️ Saat menggunakan teleop, Nav2 masih aktif. Pastikan Nav2 tidak sedang menjalankan goal, atau kirim cancel goal terlebih dahulu.

---

## CARA NAVIGASI OTONOM DI RVIZ

### Step 1 — Set Pose Awal Robot
1. Di RViz, klik tombol **"2D Pose Estimate"** (toolbar atas)
2. Klik di peta pada posisi robot saat ini
3. Seret mouse untuk menentukan arah hadap robot
4. Tunggu partikel AMCL berkumpul (tampak sebagai awan panah hijau)

### Step 2 — Kirim Goal Navigasi
1. Di RViz, klik tombol **"Nav2 Goal"** atau **"2D Nav Goal"**
2. Klik di peta pada posisi tujuan
3. Seret mouse untuk menentukan arah hadap akhir robot
4. Robot akan otomatis merencanakan path dan bergerak

### Step 3 — Monitor
- Lihat **Global Path** (garis hijau) = rencana jalur global
- Lihat **Local Path** (garis merah/cyan) = kontrol lokal aktif
- Lihat **Costmap** = area obstacle yang terdeteksi
- Lihat **AMCL Particles** = distribusi estimasi posisi

---

## FILE KONFIGURASI

| File | Lokasi | Fungsi |
|------|--------|--------|
| `amr_launch.py` | `~/amr_control/` | Launch hardware + sensor + EKF |
| `nav2_launch.py` | `~/amr_control/` | Launch Nav2 stack |
| `nav2_params.yaml` | `~/amr_control/` | Semua parameter Nav2 |
| `ekf.yaml` | `~/amr_control/` | Parameter EKF |
| `params.yaml` | `~/amr_control/` | Parameter merger lidar |
| `peta_ruangan_baru.yaml` | `~/amr_control/` | Metadata peta |
| `peta_ruangan_baru.pgm` | `~/amr_control/` | File gambar peta |

---

## DIMENSI ROBOT (dari URDF)

| Parameter | Nilai | Keterangan |
|-----------|-------|------------|
| Wheel base | 0.55 m | Jarak antara roda kiri-kanan |
| Panjang footprint | 0.90 m | 2 × (0.341 lidar + 0.109 body) |
| Lebar footprint | 0.70 m | 2 × (0.293 caster + 0.057 body) |
| Footprint Nav2 | `±0.45m × ±0.35m` | Polygon 4 titik dengan safety margin |
| Kecepatan max | 0.15 m/s | Sesuai konfigurasi teleop |
| Lidar depan | `x=0.341, y=-0.294` | Frame: `lidar_front_right_link` |
| Lidar belakang | `x=-0.341, y=0.294` | Frame: `lidar_rear_left_link` |

> ⚠️ **Footprint 60×60cm terlalu kecil** — lidar akan mendeteksi body robot sendiri sebagai obstacle. Gunakan footprint `90×70cm` (Nav2 param: `±0.45 × ±0.35`) yang sudah dikonfigurasi di `nav2_params.yaml`.

---

## PIPELINE CMD_VEL LENGKAP

```
[Teleop / Nav2 controller]
         │
         │  /cmd_vel_raw
         ▼
[velocityinvert.py]  ← dijalankan otomatis oleh amr_launch.py
   linear.x  × -1
   angular.z × -1
         │
         │  /cmd_vel
         ▼
[Micro-ROS Agent]  ←─── /dev/ttyACM0
         │
         ▼
[Teensy]  →  Motor Kiri + Motor Kanan
```

---

## TROUBLESHOOTING

| Masalah | Kemungkinan Penyebab | Solusi |
|---------|---------------------|--------|
| Robot tidak bergerak saat Nav2 aktif | `/cmd_vel_raw` tidak ada subscriber | Pastikan `amr_launch.py` jalan dulu |
| Robot bergerak terbalik | `velocityinvert.py` tidak jalan | Cek `amr_launch.py` sudah di-launch |
| AMCL tidak konvergen | Pose estimate salah | Ulangi "2D Pose Estimate" di RViz |
| Path tidak ter-generate | Map belum di-load | Tunggu "map_server: active" di terminal Nav2 |
| Robot tidak mau berputar | Footprint terlalu besar | Perkecil `footprint` di `nav2_params.yaml` |
| Lidar kena body robot | Footprint terlalu kecil | Gunakan `±0.45 × ±0.35` sudah diset |
| Costmap selalu penuh obstacle | `/scan` tidak publish | Cek `amr_launch.py` dan USB lidar |
