from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('video_path', default_value='',
                              description='Path to video file. Empty = webcam.'),
        Node(package='face_detection_lab', executable='image_publisher.py',
             parameters=[{'video_path': LaunchConfiguration('video_path')}],
             output='screen'),
        Node(package='face_detection_lab', executable='detection_node.py',
             output='screen'),
    ])
