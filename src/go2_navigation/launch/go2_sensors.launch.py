#!/usr/bin/env python3
"""
go2_sensors.launch.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Starts the full Go2 sensor + SLAM stack in the correct order.
Nav2 and semantic mapper (backpack_detector) are launched separately.

BEFORE running this launch file, manually run once in a terminal:
  sudo ifconfig eth1 192.168.1.102 netmask 255.255.255.0

Startup sequence:
  T=0s   RoboSense LiDAR (rslidar_sdk)
  T=0s   Static TF: base_link → rslidar
  T=0s   Static TF: base_link → camera_link
  T=0s   Odom TF publisher (odom_to_tf.py)
  T=0s   PointCloud → LaserScan converter
  T=2s   RealSense D435
  T=5s   SLAM Toolbox

Usage:
  source /opt/ros/foxy/setup.bash
  source ~/ros2_ws/install/setup.bash
  source ~/ayapov_ws/install/setup.bash
  ros2 launch go2_navigation go2_sensors.launch.py
"""

import os

from launch import LaunchDescription
from launch.actions import (
    TimerAction,
    LogInfo,
    IncludeLaunchDescription,
    ExecuteProcess,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    # ── Config / launch paths ─────────────────────────────────────────────────
    slam_params_path = os.path.join(
        get_package_share_directory('go2_navigation'),
        'config',
        'slam_toolbox_params.yaml'
    )

    rslidar_launch_path = os.path.join(
        get_package_share_directory('rslidar_sdk'),
        'launch',
        'start.py'
    )

    realsense_launch_path = os.path.join(
        get_package_share_directory('realsense2_camera'),
        'launch',
        'rs_launch.py'
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=0s: RoboSense LiDAR
    # Equivalent to: ros2 launch rslidar_sdk start.py
    # ─────────────────────────────────────────────────────────────────────────
    rslidar_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(rslidar_launch_path)
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=0s: Static TF — base_link → rslidar
    # Equivalent to:
    #   ros2 run tf2_ros static_transform_publisher 0 0 0.3 0 0 0 base_link rslidar
    # ─────────────────────────────────────────────────────────────────────────
    lidar_tf_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='lidar_static_tf',
        arguments=[
            '0', '0', '0.3',    # x y z (lidar is 30cm above base_link)
            '0', '0', '0',      # roll pitch yaw
            'base_link', 'rslidar'
        ],
        output='screen'
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=0s: Static TF — base_link → camera_link
    # Equivalent to:
    #   ros2 run tf2_ros static_transform_publisher 0.25 0.0 0.15 0.0 0.0 0.0 base_link camera_link
    # ─────────────────────────────────────────────────────────────────────────
    camera_tf_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='camera_static_tf',
        arguments=[
            '0.25', '0.0', '0.15',   # x y z (camera 25cm forward, 15cm up)
            '0.0',  '0.0', '0.0',    # roll pitch yaw
            'base_link', 'camera_link'
        ],
        output='screen'
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=0s: Odom TF publisher
    # Equivalent to:
    #   python3 ~/ayapov_ws/src/go2_navigation/scripts/odom_to_tf.py
    # ─────────────────────────────────────────────────────────────────────────
    odom_tf_node = Node(
        package='go2_navigation',
        executable='odom_to_tf',     # installed via CMakeLists RENAME
        name='odom_to_tf',
        output='screen',
        respawn=True,
        respawn_delay=2.0
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=0s: PointCloud → LaserScan
    # Equivalent to:
    #   ros2 run pointcloud_to_laserscan pointcloud_to_laserscan_node
    #     --ros-args
    #     -r cloud_in:=/rslidar_points
    #     -r scan:=/scan_rslidar
    #     -p target_frame:=base_link
    #     -p min_height:=0.0
    #     -p max_height:=0.8
    #     -p range_min:=0.3
    #     -p range_max:=100.0
    # ─────────────────────────────────────────────────────────────────────────
    pc2scan_node = Node(
        package='pointcloud_to_laserscan',
        executable='pointcloud_to_laserscan_node',
        name='pointcloud_to_laserscan',
        remappings=[
            ('cloud_in', '/rslidar_points'),
            ('scan',     '/scan_rslidar'),
        ],
        parameters=[{
            'target_frame': 'base_link',
            'min_height':   0.0,
            'max_height':   0.8,
            'range_min':    0.3,
            'range_max':    100.0,
        }],
        output='screen',
        respawn=True,
        respawn_delay=2.0
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=2s: RealSense D435
    # Small delay so static TFs are in the TF buffer before D435 starts
    # Equivalent to:
    #   ros2 launch realsense2_camera rs_launch.py
    #     depth_module.profile:=848x480x30
    #     rgb_camera.profile:=848x480x30
    #     pointcloud.enable:=true
    #     enable_depth:=true
    #     enable_color:=true
    #     enable_sync:=true
    #     align_depth.enable:=true
    # ─────────────────────────────────────────────────────────────────────────
    realsense_node = TimerAction(
        period=2.0,
        actions=[
            LogInfo(msg='[go2_sensors] Starting RealSense D435...'),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(realsense_launch_path),
                launch_arguments={
                    'depth_module.profile': '640x480x15',
                    'rgb_camera.profile':   '640x480x15',
                    'pointcloud.enable':    'true',
                    'enable_depth':         'true',
                    'enable_color':         'true',
                    'enable_sync':          'true',
                    'align_depth.enable':   'true',
                }.items()
            )
        ]
    )

    # ─────────────────────────────────────────────────────────────────────────
    # T=5s: SLAM Toolbox
    # Must wait for:
    #   - /scan_rslidar to be published by pointcloud_to_laserscan
    #   - odom → base_link TF from odom_to_tf node
    # Equivalent to:
    #   ros2 run slam_toolbox async_slam_toolbox_node
    #     --ros-args
    #     --params-file ~/ayapov_ws/src/go2_navigation/config/slam_toolbox_params.yaml
    #     -r scan:=/scan_rslidar
    #     -r odom:=/utlidar/robot_odom
    # ─────────────────────────────────────────────────────────────────────────
    slam_node = TimerAction(
        period=5.0,
        actions=[
            LogInfo(msg='[go2_sensors] Starting SLAM Toolbox...'),
            Node(
                package='slam_toolbox',
                executable='async_slam_toolbox_node',
                name='slam_toolbox',
                parameters=[slam_params_path],
                remappings=[
                    ('scan', '/scan_rslidar'),
                    ('odom', '/utlidar/robot_odom'),
                ],
                output='screen',
                respawn=True,
                respawn_delay=5.0
            )
        ]
    )

    # ─────────────────────────────────────────────────────────────────────────
    return LaunchDescription([

        LogInfo(msg='━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━'),
        LogInfo(msg='[go2_sensors] Go2 Sensor Stack starting...'),
        LogInfo(msg='[go2_sensors] Make sure you ran:'),
        LogInfo(msg='[go2_sensors]   sudo ifconfig eth1 192.168.1.102 netmask 255.255.255.0'),
        LogInfo(msg='━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━'),

        # ── T=0s: Start immediately ───────────────────────────────────────────
        rslidar_node,       # RoboSense LiDAR
        lidar_tf_node,      # TF: base_link → rslidar
        camera_tf_node,     # TF: base_link → camera_link
        odom_tf_node,       # TF: odom → base_link (from /utlidar/robot_odom)
        pc2scan_node,       # PointCloud → LaserScan (/rslidar_points → /scan_rslidar)

        # ── T=2s: RealSense ───────────────────────────────────────────────────
        realsense_node,

        # ── T=5s: SLAM ────────────────────────────────────────────────────────
        slam_node,
    ])

