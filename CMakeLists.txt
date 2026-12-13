cmake_minimum_required(VERSION 3.8)
project(face_detection_lab)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/BBox.msg"
  "msg/BBoxArray.msg"
  DEPENDENCIES geometry_msgs std_msgs
)

install(PROGRAMS
  scripts/image_publisher.py
  scripts/detection_node.py
  DESTINATION lib/${PROJECT_NAME}
)
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

ament_package()
