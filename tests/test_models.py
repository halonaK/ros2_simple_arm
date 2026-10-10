import ast
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import xacro

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "simple_bot_description"
URDF = PACKAGE / "urdf"


def model(name):
    return ET.fromstring(xacro.process_file(str(URDF / name)).toxml())


class ModelTests(unittest.TestCase):
    def test_axis_snapshots(self):
        for axes, stem in [(1, "simple_bot_1axis"), (2, "simple_bot_2axis"), (3, "simple_bot")]:
            with self.subTest(axes=axes):
                expanded = model(stem + ".xacro")
                snapshot = ET.parse(URDF / (stem + ".urdf")).getroot()
                names = [j.get("name") for j in expanded.findall("joint") if j.get("type") == "revolute"]
                self.assertEqual(names, [f"joint{i}" for i in range(1, axes + 1)])
                self.assertEqual(
                    ET.canonicalize(ET.tostring(expanded, encoding="unicode"), strip_text=True),
                    ET.canonicalize(ET.tostring(snapshot, encoding="unicode"), strip_text=True),
                )

    def test_camera_mount_and_frame(self):
        root = model("simple_bot_camera.xacro")
        joint = root.find("joint[@name='camera_joint']")
        self.assertEqual(joint.find("parent").get("link"), "link3")
        self.assertAlmostEqual(float(joint.find("origin").get("xyz").split()[2]), 0.3)
        optical = root.find("joint[@name='camera_optical_joint']/origin")
        roll, pitch, yaw = map(float, optical.get("rpy").split())
        self.assertAlmostEqual(roll, -1.5707963267948966)
        self.assertAlmostEqual(pitch, 0)
        self.assertAlmostEqual(yaw, -1.5707963267948966)

    def test_gazebo_physics_and_sensor(self):
        root = model("simple_bot_gazebo.xacro")
        for name in ["base_link", "link1", "link2", "link3", "camera_link"]:
            link = root.find(f"link[@name='{name}']")
            self.assertIsNotNone(link.find("collision"))
            self.assertGreater(float(link.find("inertial/mass").get("value")), 0)
            inertia = link.find("inertial/inertia")
            values = [float(inertia.get(a)) for a in ["ixx", "iyy", "izz"]]
            self.assertTrue(all(v > 0 for v in values))
            self.assertTrue(all(values[i] <= sum(values) - values[i] for i in range(3)))
        sensor = root.find("gazebo[@reference='camera_link']/sensor")
        self.assertEqual(sensor.findtext("topic"), "/camera/image_raw")
        self.assertEqual(sensor.findtext("gz_frame_id"), "camera_optical_frame")
        self.assertEqual(sensor.findtext("camera/camera_info_topic"), "/camera/camera_info")
        self.assertEqual(len(root.findall("gazebo/plugin")), 1)
        self.assertIsNone(root.find("ros2_control"))

    def test_tree_is_connected(self):
        for name in ["simple_bot.xacro", "simple_bot_camera.xacro", "simple_bot_gazebo.xacro"]:
            root = model(name)
            links = {link.get("name") for link in root.findall("link")}
            self.assertEqual(len(links), len(root.findall("link")))
            children = set()
            for joint in root.findall("joint"):
                parent = joint.find("parent").get("link")
                child = joint.find("child").get("link")
                self.assertIn(parent, links)
                self.assertIn(child, links)
                self.assertNotIn(child, children)
                children.add(child)
            self.assertEqual(links - children, {"world"})

    def test_launch_and_world(self):
        for path in (PACKAGE / "launch").glob("*.py"):
            ast.parse(path.read_text(encoding="utf-8"))
        world = ET.parse(PACKAGE / "worlds" / "simple_world.sdf").getroot().find("world")
        self.assertEqual(world.get("name"), "default")
        names = {plugin.get("name") for plugin in world.findall("plugin")}
        self.assertIn("gz::sim::systems::Sensors", names)
        self.assertIn("gz::sim::systems::Physics", names)


if __name__ == "__main__":
    unittest.main()
