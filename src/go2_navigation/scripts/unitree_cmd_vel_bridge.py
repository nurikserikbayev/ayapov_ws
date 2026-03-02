#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from unitree_api.msg import Request
import json

class UnitreeCmdVelBridge(Node):
    def __init__(self):
        super().__init__('unitree_cmd_vel_bridge')
        
        # Subscribe to cmd_vel
        self.cmd_vel_sub = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )
        
        # Publish to Unitree API
        self.sport_pub = self.create_publisher(
            Request,
            '/api/sport/request',
            10
        )
        
        self.get_logger().info("Unitree cmd_vel bridge started!")
        self.get_logger().info("Listening to /cmd_vel → /api/sport/request")
        
    def cmd_vel_callback(self, msg):
        """Convert Twist to Unitree Move command"""
        req = Request()
        
        # Set API ID for Move command (1008)
        req.header.identity.api_id = 1008
        
        # Create JSON parameter
        move_cmd = {
            "x": float(msg.linear.x),
            "y": float(msg.linear.y),
            "z": float(msg.angular.z)
        }
        req.parameter = json.dumps(move_cmd)
        
        # Publish
        self.sport_pub.publish(req)
        
        self.get_logger().info(
            f"Move: vx={msg.linear.x:.2f}, vy={msg.linear.y:.2f}, vz={msg.angular.z:.2f}",
            throttle_duration_sec=1.0
        )

def main(args=None):
    rclpy.init(args=args)
    node = UnitreeCmdVelBridge()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

