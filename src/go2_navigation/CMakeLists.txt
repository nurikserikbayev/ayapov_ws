cmake_minimum_required(VERSION 3.5)
project(go2_navigation)

find_package(ament_cmake REQUIRED)

# Install launch files and configs
install(DIRECTORY
  launch
  config
  DESTINATION share/${PROJECT_NAME}/
)

# Install odom_to_tf.py as 'odom_to_tf' (no .py — lets Node() find it)
install(PROGRAMS
  scripts/odom_to_tf.py
  DESTINATION lib/${PROJECT_NAME}
  RENAME odom_to_tf
)

ament_package()

