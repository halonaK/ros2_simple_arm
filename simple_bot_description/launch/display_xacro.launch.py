from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    share = Path(get_package_share_directory("simple_bot_description"))
    return LaunchDescription([
        DeclareLaunchArgument("model", default_value="simple_bot.xacro"),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(share / "launch" / "display_rviz.launch.py")),
            launch_arguments={"model": LaunchConfiguration("model")}.items(),
        ),
    ])
