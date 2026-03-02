#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from cv_bridge import CvBridge

import cv2
import torch
from ultralytics import YOLO


class YoloCameraNode(Node):
    def __init__(self):
        super().__init__("yolo_camera_node")

        self.declare_parameter("input_topic", "/camera/color/image_raw")
        self.declare_parameter("output_topic", "/camera/color/image_yolo")
        self.declare_parameter("model_path", "yolov8n.pt")
        self.declare_parameter("device", "cuda")  # "cuda" or "cpu"

        input_topic = self.get_parameter("input_topic").get_parameter_value().string_value
        output_topic = self.get_parameter("output_topic").get_parameter_value().string_value
        model_path = self.get_parameter("model_path").get_parameter_value().string_value
        device = self.get_parameter("device").get_parameter_value().string_value

        # Select device
        if device == "cuda" and torch.cuda.is_available():
            self.device = "cuda"
        else:
            self.device = "cpu"
            self.get_logger().warn("CUDA not available, using CPU")

        self.get_logger().info(f"Loading YOLO model '{model_path}' on device '{self.device}'...")
        self.model = YOLO(model_path)
        self.model.to(self.device)
        self.model.fuse()  # small speed boost

        self.bridge = CvBridge()

        self.subscription = self.create_subscription(
            Image,
            input_topic,
            self.image_callback,
            10,
        )
        self.publisher = self.create_publisher(Image, output_topic, 10)

        self.get_logger().info(
            f"Subscribed to {input_topic}, publishing annotated images to {output_topic}"
        )

    def image_callback(self, msg: Image):
        # Convert ROS Image -> OpenCV
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        except Exception as e:
            self.get_logger().error(f"cv_bridge error: {e}")
            return

        # Run YOLO inference
        try:
            results = self.model.predict(
                frame,
                imgsz=640,      # you can lower to 416/320 if needed
                device=self.device,
                verbose=False
            )
            result = results[0]
            annotated = result.plot()  # returns annotated BGR image
        except Exception as e:
            self.get_logger().error(f"YOLO inference error: {e}")
            return

        # Convert back to ROS Image
        out_msg = self.bridge.cv2_to_imgmsg(annotated, encoding="bgr8")
        out_msg.header = msg.header  # preserve timestamp & frame_id

        self.publisher.publish(out_msg)


def main(args=None):
    rclpy.init(args=args)
    node = YoloCameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
