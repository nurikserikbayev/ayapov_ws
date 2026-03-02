from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Convert RoboSense LiDAR pointcloud to laserscan
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan_rslidar',
            parameters=[{
                'target_frame': 'rslidar',
                'transform_tolerance': 0.5,
                'min_height': -0.5,
                'max_height': 1.0,
                'angle_min': -3.14159,
                'angle_max': 3.14159,
                'angle_increment': 0.0087,
                'scan_time': 0.1,
                'range_min': 0.3,
                'range_max': 100.0,
                'use_inf': True,
                'qos_overrides./rslidar_points.subscription.reliability': 'best_effort',
                'qos_overrides./rslidar_points.subscription.durability': 'volatile',
            }],
            remappings=[
                ('cloud_in', '/rslidar_points'),
                ('scan', '/scan_rslidar')
            ]
        ),
        
        # Convert RealSense depth to laserscan
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan_realsense',
            parameters=[{
                'target_frame': 'camera_link',
                'transform_tolerance': 0.5,
                'min_height': -0.3,
                'max_height': 0.5,
                'angle_min': -0.52,
                'angle_max': 0.52,
                'angle_increment': 0.0087,
                'scan_time': 0.1,
                'range_min': 0.3,
                'range_max': 5.0,
                'use_inf': True,
                'qos_overrides./camera/depth/color/points.subscription.reliability': 'best_effort',
                'qos_overrides./camera/depth/color/points.subscription.durability': 'volatile',
            }],
            remappings=[
                ('cloud_in', '/camera/depth/color/points'),
                ('scan', '/scan_camera')
            ]
        ),
    ])

