#!/usr/bin/env python3
"""Detects faces (Haar cascade) on /image_raw.
Publishes:
  /image_with_detection  sensor_msgs/Image      annotated frame
  /raw_detection         BBoxArray              list of bounding boxes (+ bonus pose)
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

from face_detection_lab.msg import BBox, BBoxArray


class DetectionNode(Node):
    def __init__(self):
        super().__init__('detection_node')
        # Bonus pose estimation params (pinhole model)
        self.declare_parameter('focal_length_px', 600.0)   # calibrate for your camera
        self.declare_parameter('face_width_m', 0.16)       # average real face width
        self.declare_parameter('scale_factor', 1.1)
        self.declare_parameter('min_neighbors', 5)
        self.declare_parameter('min_size', 40)

        self.bridge = CvBridge()
        cascade_path = '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml'
        self.cascade = cv2.CascadeClassifier(cascade_path)
        if self.cascade.empty():
            raise RuntimeError(f'Could not load cascade: {cascade_path}')

        self.sub = self.create_subscription(Image, '/image_raw', self.cb, 10)
        self.pub_img = self.create_publisher(Image, '/image_with_detection', 10)
        self.pub_box = self.create_publisher(BBoxArray, '/raw_detection', 10)
        self.get_logger().info('Detection node up. Say cheese.')

    def cb(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        gray = cv2.equalizeHist(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        ms = int(self.get_parameter('min_size').value)
        faces = self.cascade.detectMultiScale(
            gray,
            scaleFactor=float(self.get_parameter('scale_factor').value),
            minNeighbors=int(self.get_parameter('min_neighbors').value),
            minSize=(ms, ms))

        f = float(self.get_parameter('focal_length_px').value)
        W = float(self.get_parameter('face_width_m').value)
        cx0, cy0 = frame.shape[1] / 2.0, frame.shape[0] / 2.0

        out = BBoxArray()
        out.header = msg.header
        for (x, y, w, h) in faces:
            b = BBox()
            b.x, b.y, b.w, b.h = float(x), float(y), float(w), float(h)

            # Bonus: rough 3D position from similar triangles (camera frame, Z forward)
            z = f * W / float(w)
            b.pose.position.x = ((x + w / 2.0) - cx0) * z / f
            b.pose.position.y = ((y + h / 2.0) - cy0) * z / f
            b.pose.position.z = z
            b.pose.orientation.w = 1.0   # no orientation estimate -> identity
            out.boxes.append(b)

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, f'face {z:.2f}m', (x, max(y - 8, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)

        self.pub_box.publish(out)
        img_out = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        img_out.header = msg.header
        self.pub_img.publish(img_out)


def main():
    rclpy.init()
    node = DetectionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
