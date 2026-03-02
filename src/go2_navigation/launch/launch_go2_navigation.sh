#!/bin/bash

# Source ROS2 and workspace
source /opt/ros/humble/setup.bash
source ~/ayapov_ws/install/setup.bash

# Function to launch in new terminal
launch_terminal() {
    gnome-terminal --tab --title="$1" -- bash -c "$2; exec bash"
}

echo "🚀 Launching Go2 Autonomous Navigation System..."

# Terminal 1: Network Setup
echo "1️⃣ Setting up network..."
sudo ifconfig eth1 192.168.1.102 netmask 255.255.255.0
sleep 1

# Terminal 2: RoboSense LiDAR
echo "2️⃣ Starting RoboSense LiDAR..."
launch_terminal "RoboSense" "source ~/ayapov_ws/install/setup.bash && ros2 launch rslidar_sdk start.py"
sleep 1

# Terminal 3: Static TF
echo "3️⃣ Publishing static transforms..."
launch_terminal "Static TF" "source ~/ayapov_ws/install/setup.bash && ros2 run tf2_ros static_transform_publisher 0 0 0.3 0 0 0 base_link rslidar"
sleep 1

# Terminal 4: Odom TF
echo "4️⃣ Starting odometry transform..."
launch_terminal "Odom TF" "source ~/ayapov_ws/install/setup.bash && python3 ~/ayapov_ws/src/go2_navigation/scripts/odom_to_tf.py"
sleep 1

# Terminal 5: SLAM Toolbox
echo "5️⃣ Launching SLAM Toolbox..."
launch_terminal "SLAM" "source ~/ayapov_ws/install/setup.bash && ros2 run slam_toolbox async_slam_toolbox_node --ros-args --params-file ~/ayapov_ws/src/go2_navigation/config/slam_toolbox_params.yaml -r scan:=/scan_rslidar -r odom:=/utlidar/robot_odom"
sleep 1

# Terminal 6: PointCloud to LaserScan (AFTER SLAM)
echo "6️⃣ Converting PointCloud to LaserScan..."
launch_terminal "PC2Scan" "source ~/ayapov_ws/install/setup.bash && ros2 run pointcloud_to_laserscan pointcloud_to_laserscan_node --ros-args -r cloud_in:=/rslidar_points -r scan:=/scan_rslidar -p target_frame:=base_link -p min_height:=-0.3 -p max_height:=0.8 -p range_min:=0.3 -p range_max:=100.0"
sleep 1

# Terminal 7: Nav2 Navigation Stack
echo "7️⃣ Starting Nav2 navigation stack..."
launch_terminal "Nav2" "source ~/ayapov_ws/install/setup.bash && ros2 launch nav2_bringup navigation_launch.py use_sim_time:=False params_file:=$HOME/ayapov_ws/src/go2_navigation/config/nav2_params.yaml"
sleep 2

# Terminal 8: RViz
echo "8️⃣ Launching RViz..."
launch_terminal "RViz" "source ~/ayapov_ws/install/setup.bash && ros2 run rviz2 rviz2"

echo "✅ All systems launched! Check each terminal for status."
echo "📍 Set initial pose in RViz, then set goal to navigate!"

