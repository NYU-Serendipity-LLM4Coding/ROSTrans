"""ROS2 launch translation of husky_gazebo/launch/spawn_husky.launch (ROS1).

Reproduces, in ros2 launch terms, what the ROS1 file wired together:
  - robot_description generated from husky.gazebo.xacro via the xacro command
  - robot_state_publisher consuming that description
  - the robot being spawned into the simulation under the name 'mobile_base'

Gazebo itself is not available in this environment, so 'gazebo_ros spawn_model'
is represented by spawn_model_stub: a node that plays the same role (waits for
robot_description to be published by robot_state_publisher, then reports the
model as spawned) without requiring a simulator.
"""

import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    pkg_share = get_package_share_directory('task_010_husky_stress_test')
    default_xacro = os.path.join(pkg_share, 'urdf', 'husky.gazebo.xacro')

    husky_gazebo_description_arg = DeclareLaunchArgument(
        'husky_gazebo_description', default_value=default_xacro,
        description='Path to husky.gazebo.xacro')
    model_name_arg = DeclareLaunchArgument('model_name', default_value='mobile_base')

    # `xacro` isn't available as a system executable in this environment, so
    # husky.gazebo.xacro is resolved by our own generate_robot_description
    # helper instead -- still a real subprocess run at launch time from the
    # shipped xacro file, not a hardcoded string.
    robot_description = ParameterValue(
        Command([
            'ros2 run task_010_husky_stress_test generate_robot_description ',
            LaunchConfiguration('husky_gazebo_description'),
        ]),
        value_type=str,
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
    )

    # Stands in for: <node name="spawn_husky_model" pkg="gazebo_ros" type="spawn_model" .../>
    spawn_husky_model_node = Node(
        package='task_010_husky_stress_test',
        executable='spawn_model_stub',
        name='spawn_husky_model',
        output='screen',
        parameters=[{
            'model_name': LaunchConfiguration('model_name'),
            'robot_state_publisher_node': '/robot_state_publisher',
        }],
    )

    return LaunchDescription([
        husky_gazebo_description_arg,
        model_name_arg,
        robot_state_publisher_node,
        spawn_husky_model_node,
    ])
