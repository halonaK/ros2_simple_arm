from pathlib import Path

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory("simple_bot_description"))
    gz_share = Path(get_package_share_directory("ros_gz_sim"))
    description = xacro.process_file(str(share / "urdf" / "simple_bot_gazebo.xacro")).toxml()
    world = share / "worlds" / "simple_world.sdf"
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(gz_share / "launch" / "gz_sim.launch.py")),
        launch_arguments={"gz_args": f'-r "{world}"', "on_exit_shutdown": "true"}.items(),
    )
    publisher = Node(
        package="robot_state_publisher", executable="robot_state_publisher",
        parameters=[{"robot_description": description, "use_sim_time": True}], output="screen",
    )
    spawn = Node(
        package="ros_gz_sim", executable="create",
        arguments=["-world", "default", "-topic", "/robot_description", "-name", "simple_bot"],
        output="screen",
    )
    bridge = Node(
        package="ros_gz_bridge", executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
            "/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image",
            "/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo",
        ], output="screen",
    )
    rviz = Node(package="rviz2", executable="rviz2", arguments=["-f", "world"],
                parameters=[{"use_sim_time": True}], output="screen")
    return LaunchDescription([gazebo, publisher, spawn, bridge, rviz])
