#!/usr/bin/env python3
"""
nav2_launch.py — Launch Nav2 Stack untuk AMR Robot
===================================================
Menjalankan:
  1. map_server       : Load peta statis peta_ruangan_baru.yaml
  2. amcl             : Lokalisasi partikel filter berbasis /scan
  3. planner_server   : Global path planner (NavFn A*)
  4. controller_server: Local controller (DWB) — output di-remap ke /cmd_vel_raw
  5. behavior_server  : Recovery behaviors (spin, backup, dll)
  6. smoother_server  : Haluskan path global
  7. velocity_smoother: Haluskan akselerasi
  8. bt_navigator     : Eksekutor goal via Behavior Tree
  9. lifecycle_manager: Manage lifecycle semua node Nav2

Pipeline cmd_vel (TIDAK mengubah kode lama):
  Nav2 controller → /cmd_vel_nav
    → remap oleh velocity_smoother → /cmd_vel_raw
      → velocityinvert.py (sudah jalan di amr_launch.py)
        → /cmd_vel → Micro-ROS Teensy → Motor

CARA PAKAI:
  Terminal 1: ros2 launch ~/amr_control/amr_launch.py
  Terminal 2: ros2 launch ~/amr_control/nav2_launch.py
  Di RViz   : Set "2D Pose Estimate" → Set "2D Nav Goal"
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, LifecycleNode


def generate_launch_description():

    # ============================================================
    # PATH CONFIG
    # ============================================================
    base_path     = os.path.expanduser('~/amr_control')
    nav2_params   = os.path.join(base_path, 'nav2_params.yaml')
    map_yaml_file = os.path.join(base_path, 'peta_ruangan_baru.yaml')

    # ============================================================
    # LAUNCH ARGUMENTS
    # ============================================================
    declare_map_yaml = DeclareLaunchArgument(
        'map',
        default_value=map_yaml_file,
        description='Full path to map yaml file'
    )

    declare_params_file = DeclareLaunchArgument(
        'params_file',
        default_value=nav2_params,
        description='Full path to nav2 params yaml file'
    )

    map_yaml    = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')

    # ============================================================
    # 1. MAP SERVER - Load peta statis
    # ============================================================
    map_server_node = LifecycleNode(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        namespace='',
        output='screen',
        parameters=[
            params_file,
            {'yaml_filename': map_yaml}
        ]
    )

    # ============================================================
    # 2. AMCL - Lokalisasi
    # ============================================================
    amcl_node = LifecycleNode(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        namespace='',
        output='screen',
        parameters=[params_file]
    )

    # ============================================================
    # 3. PLANNER SERVER - Global path (A*)
    # ============================================================
    planner_server_node = LifecycleNode(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        namespace='',
        output='screen',
        parameters=[params_file]
    )

    # ============================================================
    # 4. CONTROLLER SERVER - Local controller (DWB)
    #    Output default nav2 = /cmd_vel
    #    Di-remap ke /cmd_vel_raw agar masuk pipeline velocityinvert.py
    # ============================================================
    controller_server_node = LifecycleNode(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        namespace='',
        output='screen',
        parameters=[params_file],
        remappings=[
            ('cmd_vel', '/cmd_vel_nav'),   # ← Output murni dari DWB
        ]
    )

    # ============================================================
    # 5. SMOOTHER SERVER - Haluskan global path
    # ============================================================
    smoother_server_node = LifecycleNode(
        package='nav2_smoother',
        executable='smoother_server',
        name='smoother_server',
        namespace='',
        output='screen',
        parameters=[params_file]
    )

    # ============================================================
    # 6. BEHAVIOR SERVER - Recovery behaviors
    # ============================================================
    behavior_server_node = LifecycleNode(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        namespace='',
        output='screen',
        parameters=[params_file],
        remappings=[
            ('cmd_vel', '/cmd_vel_raw'),   # Recovery juga lewat inverter
        ]
    )

    # ============================================================
    # 7. VELOCITY SMOOTHER - Haluskan akselerasi
    # ============================================================
    velocity_smoother_node = LifecycleNode(
        package='nav2_velocity_smoother',
        executable='velocity_smoother',
        name='velocity_smoother',
        namespace='',
        output='screen',
        parameters=[params_file],
        remappings=[
            ('cmd_vel', '/cmd_vel_nav'),           # ← Input: dengarkan output murni DWB
            ('cmd_vel_smoothed', '/cmd_vel_raw'), # ← Output: kirim ke velocityinvert.py
        ]
    )

    # ============================================================
    # 8. BT NAVIGATOR - Eksekutor goal
    # ============================================================
    bt_navigator_node = LifecycleNode(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        namespace='',
        output='screen',
        parameters=[params_file]
    )

    # ============================================================
    # 9. LIFECYCLE MANAGER - Manage semua node Nav2
    #    Urutan node_names SANGAT PENTING (dependency order)
    # ============================================================
    lifecycle_manager_node = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        namespace='',
        output='screen',
        parameters=[{
            'use_sim_time': False,
            'autostart': True,       # Otomatis aktif saat launch
            'node_names': [
                'map_server',
                'amcl',
                'planner_server',
                'controller_server',
                'smoother_server',
                'behavior_server',
                'velocity_smoother',
                'bt_navigator',
            ],
            'bond_timeout': 4.0,
            'attempt_respawn_reconnection': True,
            'bond_respawn_max_duration': 10.0,
        }]
    )

    # ============================================================
    # LAUNCH DESCRIPTION
    # ============================================================
    return LaunchDescription([
        declare_map_yaml,
        declare_params_file,

        # Nav2 Nodes (urutan: dependencies dulu)
        map_server_node,
        amcl_node,
        planner_server_node,
        controller_server_node,
        smoother_server_node,
        behavior_server_node,
        velocity_smoother_node,
        bt_navigator_node,

        # Lifecycle manager (terakhir, manage semua node di atas)
        lifecycle_manager_node,
    ])
