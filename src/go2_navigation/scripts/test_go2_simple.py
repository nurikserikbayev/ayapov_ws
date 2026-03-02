#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

class SimpleMotionTest(Node):
    def __init__(self):
        super().__init__('simple_motion_test')
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info("Simple Motion Test - Publishing to /cmd_vel")
        
    def send_velocity(self, linear_x, angular_z, duration):
        """Send velocity for specified duration"""
        msg = Twist()
        msg.linear.x = float(linear_x)
        msg.angular.z = float(angular_z)
        
        self.get_logger().info(f"Sending: linear_x={linear_x}, angular_z={angular_z} for {duration}s")
        
        start_time = time.time()
        while (time.time() - start_time) < duration:
            self.cmd_vel_pub.publish(msg)
            time.sleep(0.1)
        
        # Stop
        msg.linear.x = 0.0
        msg.angular.z = 0.0
        self.cmd_vel_pub.publish(msg)
        self.get_logger().info("Stopped")
        time.sleep(1.0)

def main(args=None):
    rclpy.init(args=args)
    node = SimpleMotionTest()
    
    try:
        # Test sequence
        node.get_logger().info("=== Starting Movement Test Sequence ===")
        
        node.get_logger().info("Test 1: Move forward 0.3 m/s for 2 seconds")
        node.send_velocity(0.3, 0.0, 2.0)
        
        node.get_logger().info("Test 2: Move backward 0.3 m/s for 2 seconds")
        node.send_velocity(-0.3, 0.0, 2.0)
        
        node.get_logger().info("Test 3: Rotate left 0.5 rad/s for 2 seconds")
        node.send_velocity(0.0, 0.5, 2.0)
        
        node.get_logger().info("Test 4: Rotate right 0.5 rad/s for 2 seconds")
        node.send_velocity(0.0, -0.5, 2.0)
        
        node.get_logger().info("=== Test Complete ===")
        
    except KeyboardInterrupt:
        node.get_logger().info("Interrupted! Stopping robot...")
        msg = Twist()
        node.cmd_vel_pub.publish(msg)
    
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

