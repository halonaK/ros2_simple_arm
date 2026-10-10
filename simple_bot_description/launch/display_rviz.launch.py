from pathlib import Path

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def launch_setup(context):
    share = Path(get_package_share_directory("simple_bot_description"))
    model = LaunchConfiguration("model").perform(context)
    model_path = share / "urdf" / model
    if model_path.suffix == ".xacro":
        description = xacro.process_file(str(model_path)).toxml()
    else:
        description = model_path.read_text(encoding="utf-8")
    return [
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": description}], output="screen"),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui",
             output="screen"),
        Node(package="rviz2", executable="rviz2", arguments=["-f", "world"], output="screen"),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("model", default_value="simple_bot.urdf"),
        OpaqueFunction(function=launch_setup),
    ])
