#!/usr/bin/env python3
"""
semantic_mapper.py  (entry point: backpack_detector)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Pure semantic mapping node. No Nav2 goal publishing.
Detects objects with YOLOv8n, projects them into the
map frame using depth + TF, stores positions to JSON,
and publishes RViz markers for visualization.

LLM / Layer 4 reads semantic_map.json independently
and handles Nav2 goal publishing separately.

Topics IN:
  /camera/color/image_raw                       (sensor_msgs/Image)
  /camera/aligned_depth_to_color/image_raw      (sensor_msgs/Image)
  /camera/color/camera_info                     (sensor_msgs/CameraInfo)

Topics OUT:
  /semantic_markers   (visualization_msgs/MarkerArray) → RViz
  /detection_image    (sensor_msgs/Image)              → RViz debug

Saves:
  /home/unitree/ayapov_ws/semantic_map.json
"""

import json
import math
import rclpy
import numpy as np
import torch

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PointStamped, Point
from visualization_msgs.msg import MarkerArray, Marker

from cv_bridge import CvBridge
import tf2_ros
import tf2_geometry_msgs
import message_filters

from ultralytics import YOLO


# ── Target classes (COCO IDs → human label) ───────────────────────────────────
TARGET_CLASSES = {
    56: 'chair',
    24: 'backpack',
    60: 'dining table',
    68: 'microwave',
    47: 'apple',
}

# Marker colors per class for easy visual distinction in RViz
CLASS_COLORS = {
    'chair':        (0.2, 0.8, 1.0),   # cyan
    'backpack':     (0.0, 1.0, 0.4),   # green
    'dining table': (1.0, 0.6, 0.0),   # orange
    'microwave':    (1.0, 0.2, 0.2),   # red
    'apple':        (0.8, 0.0, 1.0),   # purple
}


class SemanticMapperNode(Node):
    def __init__(self):
        super().__init__('backpack_detector')   # keep node name for compatibility

        # ── Parameters ────────────────────────────────────────────────────────
        self.declare_parameter('model_path',              'yolov8n.pt')
        self.declare_parameter('confidence_threshold',    0.40)
        self.declare_parameter('min_confidence_store',    0.45)
        self.declare_parameter('process_every_n_frames',  2)
        self.declare_parameter('max_depth_m',             4.0)
        self.declare_parameter('dedup_radius_m',          0.5)
        self.declare_parameter('min_observations_to_trust', 3)
        self.declare_parameter('camera_frame',  'camera_color_optical_frame')
        self.declare_parameter('map_frame',     'map')
        self.declare_parameter('semantic_map_path',
            '/home/unitree/ayapov_ws/semantic_map.json')

        model_path          = self.get_parameter('model_path').value
        self.conf           = self.get_parameter('confidence_threshold').value
        self.min_conf_store = self.get_parameter('min_confidence_store').value
        self.every_n        = self.get_parameter('process_every_n_frames').value
        self.max_depth      = self.get_parameter('max_depth_m').value
        self.dedup_r        = self.get_parameter('dedup_radius_m').value
        self.min_obs        = self.get_parameter('min_observations_to_trust').value
        self.cam_frame      = self.get_parameter('camera_frame').value
        self.map_frame      = self.get_parameter('map_frame').value
        self.map_path       = self.get_parameter('semantic_map_path').value

        # ── YOLOv8n on GPU ────────────────────────────────────────────────────
        self.device = 0 if torch.cuda.is_available() else 'cpu'
        self.model  = YOLO(model_path)
        self.get_logger().info(
            f'YOLOv8n on {"GPU (Orin)" if self.device == 0 else "CPU"}')
        self.get_logger().info(f'Tracking: {list(TARGET_CLASSES.values())}')

        # ── State ─────────────────────────────────────────────────────────────
        self.bridge      = CvBridge()
        self.cam_info    = None
        self.fx = self.fy = self.cx = self.cy = None
        self.frame_count = 0

        # semantic_map structure:
        # {
        #   "chair": [
        #     {"x": 1.2, "y": -0.5, "z": 0.05, "count": 14, "trusted": true},
        #     {"x": 3.1, "y":  0.8, "z": 0.05, "count": 3,  "trusted": false}
        #   ],
        #   "backpack": [...]
        # }
        self.semantic_map = {}

        # ── TF ────────────────────────────────────────────────────────────────
        self.tf_buffer   = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        # ── Camera intrinsics (once) ──────────────────────────────────────────
        self.create_subscription(
            CameraInfo,
            '/camera/color/camera_info',
            self.camera_info_callback, 1)

        # ── Synchronized color + depth ────────────────────────────────────────
        sub_color = message_filters.Subscriber(
            self, Image, '/camera/color/image_raw')
        sub_depth = message_filters.Subscriber(
            self, Image, '/camera/aligned_depth_to_color/image_raw')
        self.sync = message_filters.ApproximateTimeSynchronizer(
            [sub_color, sub_depth], queue_size=10, slop=0.15)
        self.sync.registerCallback(self.synced_callback)

        # ── Publishers ────────────────────────────────────────────────────────
        self.pub_markers = self.create_publisher(
            MarkerArray, '/semantic_markers', 10)
        self.pub_debug = self.create_publisher(
            Image, '/detection_image', 10)

        # ── Periodic marker republish (keeps RViz labels alive while navigating)
        self.create_timer(2.0, self.republish_all_markers)

        self.get_logger().info('Semantic mapper ready — no Nav2 goals published.')
        self.get_logger().info(f'Map file: {self.map_path}')

    # ─────────────────────────────────────────────────────────────────────────
    def camera_info_callback(self, msg: CameraInfo):
        if self.cam_info is None:
            self.fx = msg.k[0]
            self.fy = msg.k[4]
            self.cx = msg.k[2]
            self.cy = msg.k[5]
            self.cam_info = msg
            self.get_logger().info(
                f'Intrinsics: fx={self.fx:.1f} fy={self.fy:.1f} '
                f'cx={self.cx:.1f} cy={self.cy:.1f}')

    # ─────────────────────────────────────────────────────────────────────────
    def synced_callback(self, color_msg: Image, depth_msg: Image):
        if self.cam_info is None:
            return

        self.frame_count += 1
        if self.frame_count % self.every_n != 0:
            return

        try:
            cv_img    = self.bridge.imgmsg_to_cv2(color_msg, 'bgr8')
            depth_img = self.bridge.imgmsg_to_cv2(
                depth_msg, desired_encoding='passthrough')
        except Exception as e:
            self.get_logger().error(f'Image conversion: {e}')
            return

        h, w = depth_img.shape

        # ── YOLOv8n inference ─────────────────────────────────────────────────
        results = self.model(
            cv_img,
            device=self.device,
            conf=self.conf,
            classes=list(TARGET_CLASSES.keys()),
            verbose=False
        )

        fresh_markers = MarkerArray()

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                label  = TARGET_CLASSES.get(cls_id)
                conf   = float(box.conf[0])
                if label is None:
                    continue

                # Bounding box center pixel
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                px = int((x1 + x2) / 2)
                py = int((y1 + y2) / 2)

                # ── Median depth over 9×9 patch ───────────────────────────────
                r     = 5
                patch = depth_img[
                    max(0, py - r): min(h, py + r),
                    max(0, px - r): min(w, px + r)]
                valid = patch[patch > 0]
                if valid.size < 5:
                    continue
                z_m = float(np.median(valid)) / 1000.0
                if z_m < 0.15 or z_m > self.max_depth:
                    continue

                # ── Back-project: pixel → camera frame 3D ─────────────────────
                x_cam = (px - self.cx) * z_m / self.fx
                y_cam = (py - self.cy) * z_m / self.fy
                z_cam = z_m

                # ── TF: camera frame → map frame ──────────────────────────────
                pt = PointStamped()
                pt.header.stamp    = color_msg.header.stamp
                pt.header.frame_id = self.cam_frame
                pt.point.x = x_cam
                pt.point.y = y_cam
                pt.point.z = z_cam

                try:
                    pt_map = self.tf_buffer.transform(
                        pt, self.map_frame,
                        timeout=rclpy.duration.Duration(seconds=0.2))
                except Exception as e:
                    self.get_logger().warn(
                        f'TF failed [{label}]: {e}',
                        throttle_duration_sec=5.0)
                    continue

                mx = pt_map.point.x
                my = pt_map.point.y
                mz = pt_map.point.z

                # ── Store into semantic map ───────────────────────────────────
                if conf >= self.min_conf_store:
                    self._store_object(label, mx, my, mz)

                # ── Build per-detection marker (short lifetime = live detections)
                r_col, g_col, b_col = CLASS_COLORS.get(label, (1.0, 1.0, 1.0))
                m = self._make_marker(
                    label=f'{label} {conf:.0%}',
                    x=mx, y=my, z=mz,
                    marker_id=abs(hash(f'{label}_{px}_{py}')) % 50000,
                    r=r_col, g=g_col, b=b_col,
                    lifetime_sec=3,
                    scale=0.22
                )
                fresh_markers.markers.append(m)

                self.get_logger().info(
                    f'[{label}] conf={conf:.0%} dist={z_m:.2f}m '
                    f'map=({mx:.2f},{my:.2f})',
                    throttle_duration_sec=1.5)

        if fresh_markers.markers:
            self.pub_markers.publish(fresh_markers)

        # ── Debug annotated image ─────────────────────────────────────────────
        if self.pub_debug.get_subscription_count() > 0:
            try:
                annotated = results[0].plot()
                self.pub_debug.publish(
                    self.bridge.cv2_to_imgmsg(annotated, encoding='bgr8'))
            except Exception as e:
                self.get_logger().error(f'Debug image: {e}')

    # ─────────────────────────────────────────────────────────────────────────
    def _store_object(self, label: str, x: float, y: float, z: float):
        """
        Store object in semantic map with running average deduplication.
        Multiple clusters per label are supported — each cluster is an
        independent entry in the list for that label.
        'trusted' = True once count >= min_observations_to_trust.
        """
        if label not in self.semantic_map:
            self.semantic_map[label] = []

        for entry in self.semantic_map[label]:
            if math.hypot(entry['x'] - x, entry['y'] - y) < self.dedup_r:
                # Update existing cluster with running average
                n = entry['count']
                entry['x']       = round((entry['x'] * n + x) / (n + 1), 3)
                entry['y']       = round((entry['y'] * n + y) / (n + 1), 3)
                entry['z']       = round((entry['z'] * n + z) / (n + 1), 3)
                entry['count']   = n + 1
                entry['trusted'] = entry['count'] >= self.min_obs
                self._save_map()
                return

        # New cluster for this label
        new_entry = {
            'x':       round(x, 3),
            'y':       round(y, 3),
            'z':       round(z, 3),
            'count':   1,
            'trusted': False   # needs min_obs observations before LLM uses it
        }
        self.semantic_map[label].append(new_entry)
        self.get_logger().info(
            f'New cluster: [{label}] @ ({x:.2f}, {y:.2f}) '
            f'— total {label} clusters: {len(self.semantic_map[label])}')
        self._save_map()

    # ─────────────────────────────────────────────────────────────────────────
    def republish_all_markers(self):
        """
        Republish all TRUSTED stored objects as persistent markers every 2s.
        This keeps labels visible in RViz even when objects are not in camera view.
        """
        if not self.semantic_map:
            return

        persistent = MarkerArray()
        marker_id  = 60000   # offset from live detection IDs

        for label, clusters in self.semantic_map.items():
            r_col, g_col, b_col = CLASS_COLORS.get(label, (1.0, 1.0, 1.0))
            for i, entry in enumerate(clusters):
                if not entry.get('trusted', False):
                    continue   # skip low-confidence clusters

                m = self._make_marker(
                    label=f'{label} #{i+1}\n(seen {entry["count"]}x)',
                    x=entry['x'], y=entry['y'], z=entry['z'],
                    marker_id=marker_id,
                    r=r_col, g=g_col, b=b_col,
                    lifetime_sec=3,    # refreshed every 2s by timer
                    scale=0.28
                )
                persistent.markers.append(m)
                marker_id += 1

        if persistent.markers:
            self.pub_markers.publish(persistent)

    # ─────────────────────────────────────────────────────────────────────────
    def _make_marker(self, label, x, y, z, marker_id,
                     r, g, b, lifetime_sec, scale):
        m = Marker()
        m.header.frame_id    = self.map_frame
        m.header.stamp       = self.get_clock().now().to_msg()
        m.ns                 = 'semantic'
        m.id                 = marker_id
        m.type               = Marker.TEXT_VIEW_FACING
        m.action             = Marker.ADD
        m.pose.position      = Point(x=x, y=y, z=z + 0.4)
        m.pose.orientation.w = 1.0
        m.scale.z            = scale
        m.color.a = 1.0
        m.color.r = r
        m.color.g = g
        m.color.b = b
        m.text               = label
        m.lifetime.sec       = lifetime_sec
        return m

    # ─────────────────────────────────────────────────────────────────────────
    def _save_map(self):
        try:
            with open(self.map_path, 'w') as f:
                json.dump(self.semantic_map, f, indent=2)
        except Exception as e:
            self.get_logger().error(f'Failed to save map: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = SemanticMapperNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down semantic mapper.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

