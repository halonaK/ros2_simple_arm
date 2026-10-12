from glob import glob
from setuptools import setup

package_name = "simple_bot_moveit_config"

setup(
    name=package_name,
    version="0.1.0",
    packages=[],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", glob("config/*")),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Instructor",
    maintainer_email="instructor@example.com",
    description="Three-axis MoveIt mock demo for Jazzy.",
    license="Proprietary",
)
