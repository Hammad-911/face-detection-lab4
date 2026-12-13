#!/usr/bin/env python3
"""Publishes frames from a video file or webcam on /image_raw."""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        self.declare_parameter('video_path', '')   # empty -> use webcam
        self.declare_parameter('camera_id', 0)
        self.declare_parameter('fps', 30.0)
        self.declare_parameter('loop', True)

        path = self.get_parameter('video_path').value
        self.loop = self.get_parameter('loop').value
        self.cap = cv2.VideoCapture(path if path else int(self.get_parameter('camera_id').value))
        if not self.cap.isOpened():
            self.get_logger().error(f'Cannot open source: {path or "camera"}')
            raise RuntimeError('video source not available')

        self.bridge = CvBridge()
        self.pub = self.create_publisher(Image, '/image_raw', 10)
        fps = float(self.get_parameter('fps').value)
        self.timer = self.create_timer(1.0 / fps, self.tick)
        self.is_file = bool(path)
        self.get_logger().info(f'Publishing {path or "webcam"} on /image_raw @ {fps} fps')

    def tick(self):
        ok, frame = self.cap.read()
        if not ok:
            if self.is_file and self.loop:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # rewind and go again
                return
            self.get_logger().info('End of stream.')
            self.timer.cancel()
            return
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera'
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = ImagePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.cap.release()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
