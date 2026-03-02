from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    config_dir = get_package_share_directory('go2_navigation')
    params_file = os.path.join(config_dir, 'config', 'slam_toolbox_params.yaml')

    return LaunchDescription([
        # 1. Configure network interface for RoboSense LiDAR
        ExecuteProcess(
            cmd=['sudo', 'ifconfig', 'eth1', '192.168.1.102', 
                 'netmask', '255.255.255.0'],
            output='screen'
        ),

        # 2. RoboSense LiDAR driver
        Node(
            package='rslidar_sdk',
            executable='rslidar_sdk_node',
            name='rslidar_sdk',
            output='screen'
        ),

        # 3. Static TF: base_link -> rslidar
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            arguments=['0', '0', '0.3', '0', '0', '0', 'base_link', 'rslidar']
        ),

        # 4. Odometry to TF broadcaster
        Node(
            package='go2_navigation',
            executable='odom_to_tf.py',
            name='odom_to_tf',
            output='screen'
        ),

        # 5. PointCloud to LaserScan converter
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan',
            remappings=[
                ('cloud_in', '/rslidar_points'),
                ('scan', '/scan_rslidar')
            ],
            parameters=[{
                'target_frame': 'base_link',
                'min_height': -0.3,
                'max_height': 0.8,
                'range_min': 0.3,
                'range_max': 100.0
            }]
        ),

        # 6. SLAM Toolbox
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            parameters=[params_file],
            remappings=[
                ('scan', '/scan_rslidar'),
                ('odom', '/utlidar/robot_odom')
            ],
            output='screen'
        ),
    ])

