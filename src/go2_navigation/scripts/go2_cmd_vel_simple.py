#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json

class SimpleGo2Bridge(Node):
    def __init__(self):
        super().__init__('simple_go2_bridge')
        
        # Subscribe to cmd_vel
        self.cmd_vel_sub = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )
        
        # Publish to Go2's sport mode API
        self.sport_pub = self.create_publisher(
            String,
            '/api/sport/request',
            10
        )
        
        self.get_logger().info("Simple Go2 Bridge: /cmd_vel → /api/sport/request")
        
    def cmd_vel_callback(self, msg):
        """Convert Twist to Unitree sport mode Move command"""
        # Create sport mode Move command (API ID: 1008)
        command = {
            "header": {
                "identity": {
                    "id": 0,
                    "api_id": 1008
                }
            },
            "parameter": json.dumps({
                "x": float(msg.linear.x),
                "y": float(msg.linear.y),
                "z": float(msg.angular.z)
            })
        }
        
        # Publish as JSON string
        sport_msg = String()
        sport_msg.data = json.dumps(command)
        self.sport_pub.publish(sport_msg)
        
        self.get_logger().info(
            f"Sent: vx={msg.linear.x:.2f}, "
            f"vy={msg.linear.y:.2f}, vz={msg.angular.z:.2f}"
        )

def main(args=None):
    rclpy.init(args=args)
    node = SimpleGo2Bridge()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

