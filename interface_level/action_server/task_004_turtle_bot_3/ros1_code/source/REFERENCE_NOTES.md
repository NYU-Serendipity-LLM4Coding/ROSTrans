# Reference notes (fetched from tutorial page, not a literal source file)

Source: https://emanual.robotis.com/docs/en/platform/turtlebot3/basic_examples/

## Key Topics and Messages

### Core Control Topics
- `/cmd_vel`: Geometry message for robot velocity commands (linear/angular motion)
- `/odom`: Odometry data for position tracking and navigation
- `/scan`: LaserScan data from LiDAR sensor for obstacle detection

### Interactive Control
- `/turtlebot3_interactive_marker/update`: Interactive marker position updates
- `/turtlebot3_interactive_marker/feedback`: User interaction feedback from RViz

### Vision and Tracking
- `/camera/image`: Camera image stream (various encodings: BGR8, raw formats)
- `/target_marker_id`: Integer topic for ArUco marker targeting (Int32 message)

### TF and Transforms
- `/tf` and `/tf_static`: Coordinate frame transformations managed by tf2_ros

## ROS2 Command Syntax Changes

| ROS1 | ROS2 |
|------|------|
| `roslaunch package file.launch` | `ros2 launch package file.launch.py` |
| `rosrun package node` | `ros2 run package node` |
| `rosservice call /service args` | `ros2 service call /service msg_type "{data: value}"` |
| `rostopic pub /topic msg data` | `ros2 topic pub /topic msg_type "{field: value}"` |

## Key Differences for Migration

1. Namespace management: frame IDs must remain unique across namespaced robots
2. Camera integration: supports both `camera-ros` and `v4l2-camera` nodes (vs single rpicamera in ROS1)
3. Service calls require explicit message type specification with structured data format
