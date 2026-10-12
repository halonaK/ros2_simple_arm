import ast
from pathlib import Path
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import xacro
import xacro.substitution_args
import yaml

ROOT = Path(__file__).resolve().parents[1]
DESCRIPTION = ROOT / "simple_bot_description"
CONFIG = ROOT / "simple_bot_moveit_config" / "config"
JOINTS = ["joint1", "joint2", "joint3"]


class MoveItTests(unittest.TestCase):
    def test_camera_free_mock_model(self):
        # Resolve the installed ROS package path to the source tree for non-ROS tests.
        with patch.object(xacro.substitution_args, "_eval_find", return_value=str(DESCRIPTION)):
            robot = ET.fromstring(xacro.process_file(str(CONFIG / "simple_bot.urdf.xacro")).toxml())
        self.assertEqual(robot.get("name"), "simple_bot")
        self.assertFalse(any("camera" in link.get("name") for link in robot.findall("link")))
        self.assertIsNone(robot.find("gazebo"))
        self.assertEqual(robot.findtext("ros2_control/hardware/plugin"), "mock_components/GenericSystem")
        self.assertEqual([j.get("name") for j in robot.findall("ros2_control/joint")], JOINTS)
        for name in ["base_link", "link1", "link2", "link3"]:
            self.assertIsNotNone(robot.find(f"link[@name='{name}']/collision"))
        for joint in robot.findall("ros2_control/joint"):
            self.assertEqual(joint.find("command_interface").get("name"), "position")

    def test_controller_contract(self):
        controllers = yaml.safe_load((CONFIG / "ros2_controllers.yaml").read_text())
        moveit = yaml.safe_load((CONFIG / "moveit_controllers.yaml").read_text())
        limits = yaml.safe_load((CONFIG / "joint_limits.yaml").read_text())
        self.assertEqual(controllers["arm_controller"]["ros__parameters"]["joints"], JOINTS)
        arm = moveit["moveit_simple_controller_manager"]["arm_controller"]
        self.assertEqual(arm["joints"], JOINTS)
        self.assertEqual(arm["type"], "FollowJointTrajectory")
        self.assertEqual(arm["action_ns"], "follow_joint_trajectory")
        self.assertEqual(set(limits["joint_limits"]), set(JOINTS))
        for values in limits["joint_limits"].values():
            self.assertGreater(values["max_acceleration"], 0)

    def test_semantics_and_files(self):
        srdf = ET.parse(CONFIG / "simple_bot.srdf").getroot()
        chain = srdf.find("group[@name='arm']/chain")
        self.assertEqual((chain.get("base_link"), chain.get("tip_link")), ("base_link", "link3"))
        for pose in srdf.findall("group_state"):
            self.assertEqual([j.get("name") for j in pose.findall("joint")], JOINTS)
        self.assertEqual(len(srdf.findall("disable_collisions")), 3)
        self.assertEqual(yaml.safe_load((CONFIG / "kinematics.yaml").read_text()), {})
        for path in ROOT.rglob("*.py"):
            if ".test_deps" not in path.parts:
                ast.parse(path.read_text(encoding="utf-8"))
        for package in [DESCRIPTION, ROOT / "simple_bot_moveit_config"]:
            manifest = ET.parse(package / "package.xml").getroot()
            self.assertEqual(manifest.findtext("export/build_type"), "ament_python")
            self.assertTrue((package / "resource" / manifest.findtext("name")).is_file())
        rviz = yaml.safe_load((CONFIG / "moveit.rviz").read_text())
        self.assertEqual(rviz["Visualization Manager"]["Global Options"]["Fixed Frame"], "world")

    def test_fixed_camera(self):
        world = ET.parse(DESCRIPTION / "worlds" / "camera_test.sdf").getroot().find("world")
        sensor = world.find("model[@name='test_camera']/link/sensor")
        self.assertEqual(sensor.findtext("topic"), "/camera/image_raw")
        self.assertEqual(sensor.findtext("camera/image/width"), "640")
        self.assertEqual(world.findtext("model[@name='red_box']/pose"), "2 0 1 0 0 0")


if __name__ == "__main__":
    unittest.main()
