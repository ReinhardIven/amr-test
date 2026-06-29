cmake_minimum_required(VERSION 3.8)
project(amr_robot)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf meshes launch config
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/pid_dob_controller.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
