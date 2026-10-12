import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


class CameraTest(Node):
    def __init__(self):
        super().__init__("camera_test")
        self.declare_parameter("image_topic", "/camera/image_raw")
        self.frames = 0
        self.subscription = self.create_subscription(
            Image, self.get_parameter("image_topic").value,
            self.on_image, qos_profile_sensor_data,
        )

    def on_image(self, msg):
        self.frames += 1
        if self.frames == 1 or self.frames % 15 == 0:
            self.get_logger().info(
                f"frames={self.frames} size={msg.width}x{msg.height} "
                f"encoding={msg.encoding}"
            )


def main(args=None):
    rclpy.init(args=args)
    node = CameraTest()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
