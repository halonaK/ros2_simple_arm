# ros2_simple_arm

ROS 2 Jazzy / Ubuntu 24.04 / Gazebo Harmonic 수업용 완성 코드.
ROS 패키지 이름은 `simple_bot_description`, build type은 `ament_python`.

포함: 1·2·3축 URDF, Xacro, 카메라 좌표계, RViz2, Gazebo 충돌·관성·카메라·ROS bridge.
추가 테스트 패키지: `simple_bot_moveit_config` (카메라 없는 3축 MoveIt + mock ros2_control).
실제 Ubuntu/Jazzy의 영상·계획·실행은 아직 검증 전. 완성된 파일을 제공하지만 동작 보증된 배포판은 아님.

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

## 고정 카메라 테스트

기존 Gazebo와 bridge를 종료한 뒤 터미널별 실행. 환경·패키지 생성은 반복하지 않음.

```bash
# 터미널 1
gz sim -r ~/ros2_ws/src/ros2_simple_arm/simple_bot_description/worlds/camera_test.sdf
```

Gazebo 플러그인 메뉴의 Image Display에서 `/camera/image_raw` 선택. 빨간 상자 확인.

```bash
# 터미널 2
ros2 run ros_gz_bridge parameter_bridge '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image'
# 터미널 3 (빌드 후 source한 터미널)
ros2 run simple_bot_description camera_test
# 터미널 4
ros2 run rviz2 rviz2
```

RViz Add Image, Topic `/camera/image_raw`, 필요 시 Best Effort.
Python 로그에 `size=640x480`과 증가하는 frames 확인. OpenCV는 필요 없음.

## MoveIt 테스트

이 설정은 Setup Assistant 생성 결과의 역할을 하는 수동 작성 테스트 설정. GUI 생성·실행 검증 완료라고 표시하지 않음.
`simple_bot_description`은 모델·카메라 노드, `simple_bot_moveit_config`는 SRDF·계획·controller·RViz 설정.
두 패키지 모두 `ament_python`. 기존 수업 패키지와 중복되지 않는 workspace에서 사용.

```bash
cd ~/ros2_ws
rosdep install --from-paths src/ros2_simple_arm --ignore-src -r -y
colcon build --symlink-install --packages-select simple_bot_description simple_bot_moveit_config
source install/setup.bash
ros2 launch simple_bot_moveit_config demo.launch.py
```

앞 실습의 publisher·Gazebo·controller는 종료. 이 launch는 자체 controller manager와 joint state broadcaster를 사용.
MotionPlanning: Group `arm`, Start `current`, Goal `ready` 또는 `home`, Plan 후 Execute.
3축이므로 관절 목표만 사용하며 임의의 위치·방향 IK 마커 실습은 하지 않음.
mock_components/GenericSystem이 목표값을 상태로 반영하며 Gazebo나 실물 로봇을 구동하지 않음.

```bash
# 다른 터미널
ros2 control list_controllers
ros2 action list -t
ros2 topic echo /joint_states --once
```

`arm_controller`와 `joint_state_broadcaster` active, `/arm_controller/follow_joint_trajectory` 확인.
controller 활성화 실패 시 RViz·move_group을 시작하지 않고 오류 확인 메시지 출력.

Assistant 실습에 가져올 카메라 없는 모델:

```bash
xacro ~/ros2_ws/src/ros2_simple_arm/simple_bot_description/urdf/simple_bot_moveit.xacro -o /tmp/simple_bot_moveit.urdf
check_urdf /tmp/simple_bot_moveit.urdf
ros2 launch moveit_setup_assistant setup_assistant.launch.py
```

`/tmp/simple_bot_moveit.urdf`를 Load Files. 생성 패키지는 기존 테스트 설정을 덮어쓰지 않도록 별도 이름·경로 사용.
collision·inertial은 유지하고 카메라와 Gazebo 플러그인만 제외.
이후 과제: Gazebo의 gz_ros2_control + JointTrajectoryController 연결. 현재 패키지는 mock 데모까지만 제공.

## 정적 검사

```bash
python3 -m unittest discover -s tests -v
xacro simple_bot_description/urdf/simple_bot_gazebo.xacro -o /tmp/simple_bot.urdf
check_urdf /tmp/simple_bot.urdf
gz sdf -p /tmp/simple_bot.urdf > /tmp/simple_bot.sdf
```

테스트는 모델 구조·질량·관성·센서 설정과 launch 문법 검사. 실제 Jazzy/Gazebo 렌더링·물리 실행 검증과는 별개.
테스트용 Python 환경에는 xacro와 PyYAML이 필요. MoveIt 추가 검사는 모델·SRDF·controller 관절 목록·YAML 연결을 확인.
원본 수업자료·개인 파일·인증정보는 포함하지 않음.

참고: [Gazebo Harmonic](https://gazebosim.org/docs/harmonic/), [Xacro](https://github.com/ros/xacro), [MoveIt 설정](https://moveit.picknik.ai/main/doc/how_to_guides/moveit_configuration/moveit_configuration_tutorial.html), [Jazzy mock hardware](https://control.ros.org/jazzy/doc/ros2_control/hardware_interface/doc/mock_components_userdoc.html).
