import os
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Mengarah ke file URDF asli yang sudah direvisi
    base_path = os.path.expanduser('~/amr_control')
    
    # --- BARIS INI YANG DIGANTI ---
    urdf_file = os.path.join(base_path, 'Assembly_Autonomous Mobile Robot v2.urdf')

    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    return LaunchDescription([
        # 1. Menerjemahkan URDF
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_desc}]
        ),
        
        # 2. Memunculkan Jendela GUI Slider untuk tes sendi/roda
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui'
        ),
        
        # 3. Menyalakan RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen'
        )
    ])
