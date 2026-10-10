# ros2_simple_arm

ROS 2 Jazzy / Ubuntu 24.04 / Gazebo Harmonic 수업용 완성 코드.
ROS 패키지 이름은 `simple_bot_description`, build type은 `ament_python`.

포함: 1·2·3축 URDF, Xacro, 카메라 좌표계, RViz2, Gazebo 충돌·관성·카메라·ROS bridge.
`ros2_control`과 MoveIt은 이번 저장소 범위에 포함하지 않음.

## 빌드

```bash
cd ~/ros2_ws/src
git clone https://github.com/halonaK/ros2_simple_arm.git
cd ~/ros2_ws
rosdep install --from-paths src/ros2_simple_arm --ignore-src -r -y
colcon build --symlink-install --packages-select simple_bot_description
source install/setup.bash
```

이미 `src/simple_bot_description`이 있다면 동일 패키지가 중복되지 않게 이 저장소를 별도 workspace에서 빌드하거나 기존 패키지를 workspace 밖으로 보관.

## URDF와 RViz2

```bash
check_urdf ~/ros2_ws/src/ros2_simple_arm/simple_bot_description/urdf/simple_bot.urdf
ros2 launch simple_bot_description display_rviz.launch.py
ros2 launch simple_bot_description display_rviz.launch.py model:=simple_bot_1axis.urdf
ros2 launch simple_bot_description display_rviz.launch.py model:=simple_bot_2axis.urdf
```

RViz2: Fixed Frame=`world`, Add RobotModel, Description Source=`Topic`, Description Topic=`/robot_description`, Add TF.

## Xacro와 카메라

```bash
ros2 launch simple_bot_description display_xacro.launch.py
ros2 launch simple_bot_description display_xacro.launch.py model:=simple_bot_camera.xacro
```

기본 링크 길이는 0.3 / 0.4 / 0.3 m. 길이 변경은 `simple_bot.xacro`의 property에서 지정. 카메라 부착 위치도 link3 길이에 연동.

## Gazebo

RViz용 launch는 종료한 뒤 실행. Gazebo launch에는 GUI joint_state_publisher를 실행하지 않음.

```bash
ros2 launch simple_bot_description display_gazebo.launch.py
```

다른 터미널:

```bash
ros2 topic echo /clock --once
ros2 topic echo /joint_states --once
ros2 topic hz /camera/image_raw
```

RViz2: RobotModel·TF·Image 추가. Image Topic=`/camera/image_raw`, 필요 시 Reliability=`Best Effort`.
베이스는 world에 고정. 관절은 무제어 상태이므로 중력에 따라 움직일 수 있음. joint state publisher는 상태 발행이지 관절 구동 명령이 아님.

## 검사

```bash
python3 -m unittest discover -s tests -v
xacro simple_bot_description/urdf/simple_bot_gazebo.xacro -o /tmp/simple_bot.urdf
check_urdf /tmp/simple_bot.urdf
gz sdf -p /tmp/simple_bot.urdf > /tmp/simple_bot.sdf
```

테스트는 모델 구조·질량·관성·센서 설정과 launch 문법 검사. 실제 Jazzy/Gazebo 렌더링·물리 실행 검증과는 별개.
원본 수업자료·개인 파일·인증정보는 포함하지 않음.

참고: [Gazebo Harmonic](https://gazebosim.org/docs/harmonic/), [Xacro](https://github.com/ros/xacro).
