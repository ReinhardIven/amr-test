# Autonomous-Mobile-Robot
### This github is for beginner in ROS 2 but also you can skip while skiming the process of this step

## Important command to use 

### RUN TEENSY, MOTOR LOCKING , RVIZ for Scan Merger 
		cd ~/amr_control/amr_ws
colcon build --packages-select ros2_laser_scan_merger
sudo chmod a+rw /dev/ttyACM0
sudo chmod 777 /dev/ttyUSB0
sudo chmod 777 /dev/ttyUSB1
cd ~/amr_control
source install/setup.bash
ros2 launch amr_launch.py

### TELEOP KEYBOARD 
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/cmd_vel_raw -p speed:=0.15 -p turn:=0.15

### SLAM RUN 
cd ~/amr_ws
source install/setup.bash
ros2 launch amr_description amr_slam.launch.py



### NAV 2 RUN * pastikan SLAM nya jangan berjalan 
# 1. Pindah ke workspace amr_ws
cd ~/amr_control/amr_ws
colcon build --packages-select amr_description amr_navigation ydlidar_ros2_driver)
# 2. Source setup.bash
source install/setup.bash

# 3. Jalankan Nav2
ros2 launch amr_navigation amr_nav2.launch.py map:=/home/rein/amr_control/peta_ruangan_baru.yaml



### NAV 2 RVIZ 
rviz2 -d ~/amr_control/nav2.rviz



### Copy Folder 
cp -r ~/Documents/urdf_file ~/AMR_ws/src/amr_robot
means the source  ~/Documents/urdf_file the files is copy into ~/AMR_ws/src/amr_robot
