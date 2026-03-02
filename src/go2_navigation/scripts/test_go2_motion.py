#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import termios
import tty

class Go2MotionTest(Node):
    def __init__(self):
        super().__init__('go2_motion_test')
        
        # Publisher to cmd_vel (Nav2's output topic)
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        self.get_logger().info("Go2 Motion Test Node Started")
        self.get_logger().info("Publishing to /cmd_vel topic")
        self.get_logger().info("\nControls:")
        self.get_logger().info("  W/w - Move forward")
        self.get_logger().info("  S/s - Move backward")
        self.get_logger().info("  A/a - Turn left")
        self.get_logger().info("  D/d - Turn right")
        self.get_logger().info("  X/x - Stop")
        self.get_logger().info("  Q/q - Quit\n")
        
        # Movement parameters
        self.linear_speed = 0.3   # m/s
        self.angular_speed = 0.5  # rad/s
        
    def send_velocity(self, linear_x, angular_z):
        """Send velocity command to robot"""
        msg = Twist()
        msg.linear.x = linear_x
        msg.linear.y = 0.0
        msg.linear.z = 0.0
        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = angular_z
        
        self.cmd_vel_pub.publish(msg)
        self.get_logger().info(f"Sent: linear_x={linear_x:.2f}, angular_z={angular_z:.2f}")
    
    def stop(self):
        """Stop the robot"""
        self.send_velocity(0.0, 0.0)
        self.get_logger().info("STOPPED")

def get_key():
    """Get keyboard input"""
    tty.setraw(sys.stdin.fileno())
    key = sys.stdin.read(1)
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, termios.tcgetattr(sys.stdin))
    return key

def main(args=None):
    rclpy.init(args=args)
    node = Go2MotionTest()
    
    # Save terminal settings
    settings = termios.tcgetattr(sys.stdin)
    
    try:
        while rclpy.ok():
            key = sys.stdin.read(1)
            
            if key == 'w' or key == 'W':
                node.send_velocity(node.linear_speed, 0.0)
            elif key == 's' or key == 'S':
                node.send_velocity(-node.linear_speed, 0.0)
            elif key == 'a' or key == 'A':
                node.send_velocity(0.0, node.angular_speed)
            elif key == 'd' or key == 'D':
                node.send_velocity(0.0, -node.angular_speed)
            elif key == 'x' or key == 'X':
                node.stop()
            elif key == 'q' or key == 'Q':
                node.stop()
                break
            
            rclpy.spin_once(node, timeout_sec=0.01)
    
    except Exception as e:
        print(e)
    
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        node.stop()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

