# face_detection_lab — ROS 2 Lab 4

Face detection pipeline using image topics and custom messages.
Python (`rclpy`) + OpenCV Haar cascade. Includes the **bonus** `geometry_msgs/Pose` estimate.

## Architecture

```
image_publisher ──/image_raw──▶ detection_node ──/image_with_detection──▶ rqt_image_view
                                      └────────/raw_detection (BBoxArray)
```

| Topic | Type | Purpose |
|---|---|---|
| `/image_raw` | `sensor_msgs/Image` | Frames from video file / webcam |
| `/image_with_detection` | `sensor_msgs/Image` | Frames with green boxes drawn |
| `/raw_detection` | `face_detection_lab/BBoxArray` | Detected boxes (`BBox[] boxes`) |

### Custom messages (`msg/`)
- `BBox.msg`: `float64 x, y, w, h` + bonus `geometry_msgs/Pose pose`
- `BBoxArray.msg`: `std_msgs/Header header`, `BBox[] boxes`

## Dependencies
```bash
sudo apt install ros-$ROS_DISTRO-cv-bridge python3-opencv ros-$ROS_DISTRO-rqt-image-view
```

## Build
```bash
mkdir -p ~/Desktop/Assignment4/src && cd ~/Desktop/Assignment4/src
git clone https://github.com/Hammad-911/face-detection-lab4.git face_detection_lab
cd ~/Desktop/Assignment4
colcon build --packages-select face_detection_lab
source install/setup.bash
```

## Run

**Option A: launch file (both nodes)**
```bash
ros2 launch face_detection_lab detection.launch.py video_path:=/path/to/face.mp4
# webcam: omit video_path
ros2 launch face_detection_lab detection.launch.py
```

**Option B: two terminals**
```bash
ros2 run face_detection_lab image_publisher.py --ros-args -p video_path:=/path/to/face.mp4
ros2 run face_detection_lab detection_node.py
```

## Visualize / verify
```bash
ros2 run rqt_image_view rqt_image_view      # pick /image_with_detection
ros2 topic echo /raw_detection              # live bounding boxes
ros2 topic hz /raw_detection
```

## Parameters
`image_publisher`: `video_path` (empty = webcam), `camera_id`, `fps`, `loop`
`detection_node`: `focal_length_px`, `face_width_m`, `scale_factor`, `min_neighbors`, `min_size`

## Bonus: pose estimate
Position uses the pinhole model: `Z = f·W / w_px`, with `X`, `Y` from the box center offset.
Set `focal_length_px` to your camera's calibrated value for real numbers. Orientation is identity.

## Screenshots
See `screenshots/`.
