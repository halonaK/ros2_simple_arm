from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import RegisterEventHandler, LogInfo
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    share = Path(get_package_share_directory("simple_bot_moveit_config"))
    config = (
        MoveItConfigsBuilder("simple_bot", package_name="simple_bot_moveit_config")
        .robot_description(file_path="config/simple_bot.urdf.xacro")
        .robot_description_semantic(file_path="config/simple_bot.srdf")
        .robot_description_kinematics(file_path="config/kinematics.yaml")
        .joint_limits(file_path="config/joint_limits.yaml")
        .trajectory_execution(file_path="config/moveit_controllers.yaml")
        .planning_pipelines(pipelines=["ompl"], default_planning_pipeline="ompl")
        .to_moveit_configs()
    )
    publisher = Node(
        package="robot_state_publisher", executable="robot_state_publisher",
        parameters=[config.robot_description], output="screen",
    )
    manager = Node(
        package="controller_manager", executable="ros2_control_node",
        parameters=[str(share / "config" / "ros2_controllers.yaml")],
        remappings=[("~/robot_description", "/robot_description")], output="screen",
    )
    broadcaster = Node(
        package="controller_manager", executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager",
                   "--controller-manager-timeout", "60"], output="screen",
    )
    controller = Node(
        package="controller_manager", executable="spawner",
        arguments=["arm_controller", "--controller-manager", "/controller_manager",
                   "--controller-manager-timeout", "60"], output="screen",
    )
    move_group = Node(
        package="moveit_ros_move_group", executable="move_group",
        parameters=[config.to_dict(), {"publish_robot_description_semantic": True}],
        output="screen",
    )
    rviz = Node(
        package="rviz2", executable="rviz2",
        arguments=["-d", str(share / "config" / "moveit.rviz")],
        parameters=[config.to_dict()], output="screen",
    )

    def start_planning(event, context):
        if event.returncode == 0:
            return [move_group, rviz]
        return [LogInfo(msg="arm_controller activation failed; inspect controller logs.")]

    def start_controller(event, context):
        if event.returncode == 0:
            return [controller]
        return [LogInfo(msg="joint_state_broadcaster activation failed; inspect controller logs.")]

    return LaunchDescription([
        RegisterEventHandler(OnProcessExit(target_action=broadcaster, on_exit=start_controller)),
        RegisterEventHandler(OnProcessExit(target_action=controller, on_exit=start_planning)),
        publisher, manager, broadcaster,
    ])
