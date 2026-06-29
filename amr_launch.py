import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    # 1. Mendefinisikan Path (Jalur Folder)
    base_path = os.path.expanduser('~/amr_control')
    ekf_config_path = os.path.join(base_path, 'ekf.yaml')
    
    # Asumsi file bringup lidar disimpan sejajar di folder ~/amr_control
    bringup_launch_path = os.path.join(base_path, 'amr_bringup_launch.py')
    
    # Path menuju file URDF sesuai struktur foldermu
    urdf_file = os.path.join(base_path,'src', 'amr', 'urdf', 'AMR.urdf')
    
    # Membaca isi file URDF
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()
    
    return LaunchDescription([
        # ==========================================
        # BAGIAN 1: KENDALI & ODOMETRI DASAR
        # ==========================================
        
        # Menyalakan Jembatan Teensy (Micro-ROS Agent)
        ExecuteProcess(
            cmd=['ros2', 'run', 'micro_ros_agent', 'micro_ros_agent', 'serial', '--dev', '/dev/ttyACM0', '-b', '115200'],
            output='screen'
        ),
        
        # Menyalakan Kalkulator Odom Roda
        ExecuteProcess(
            cmd=['python3', os.path.join(base_path, 'odom_node.py')],
            output='screen'
        ),

        # Menyalakan Pembalik Arah (Velocity Inverter)
        ExecuteProcess(
            cmd=['python3', os.path.join(base_path, 'velocityinvert.py')],
            output='screen'
        ),

        # Menyalakan Penambal IMU
        ExecuteProcess(
            cmd=['python3', os.path.join(base_path, 'imu_fixer.py')],
            output='screen'
        ),
        
        # ==========================================
        # BAGIAN 2: TF & LOKALISASI (EKF)
        # ==========================================
        
        # Koreksi Fisik IMU statis ke base_link
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='imu_static_tf',
            arguments=[
                '--x', '0', '--y', '0', '--z', '0', 
                '--roll', '0', '--pitch', '0', '--yaw', '0', 
                '--frame-id', 'base_link', '--child-frame-id', 'imu_link'
            ]
        ),
        
        # Menghidupkan Sang Hakim EKF
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node', 
            parameters=[ekf_config_path],
            output='screen'
        ),

        # ==========================================
        # BAGIAN 3: LIDAR, URDF, DAN VISUALISASI
        # ==========================================
        
        # Memanggil file amr_bringup_launch.py (Lidar Depan, Belakang, & Merger)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(bringup_launch_path)
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher'
        ),
        # Mempublikasikan TF dari URDF (Wajib agar Lidar bisa digambar di RViz)
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_desc}]
        ),
        
        # Otomatis Membuka RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen'
        )
    ])
