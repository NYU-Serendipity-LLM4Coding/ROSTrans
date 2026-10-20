"""Lightweight stand-in for `gazebo_ros spawn_model` (no Gazebo in this environment).

Behaves the way the real spawn step behaves from the outside: it depends on
robot_state_publisher already having a non-empty `robot_description`, and once
that's true it reports the model as spawned on /spawn_status. This lets tests
exercise real cross-node parameter lookup (rcl_interfaces/GetParameters) instead
of just checking that both nodes independently started.
"""

import rclpy
from rclpy.node import Node
from rcl_interfaces.srv import GetParameters
from std_msgs.msg import String


class SpawnModelStub(Node):
    def __init__(self):
        super().__init__('spawn_husky_model')
        self.declare_parameter('model_name', 'mobile_base')
        self.declare_parameter('robot_state_publisher_node', '/robot_state_publisher')
        self.model_name = self.get_parameter('model_name').value
        self.target_node = self.get_parameter('robot_state_publisher_node').value

        self.status_pub = self.create_publisher(String, 'spawn_status', 10)
        self.cli = self.create_client(GetParameters, f'{self.target_node}/get_parameters')
        self.spawned = False
        self.pending = False
        self.timer = self.create_timer(0.5, self.try_spawn)

    def try_spawn(self):
        if self.spawned or self.pending:
            return
        if not self.cli.service_is_ready():
            return
        req = GetParameters.Request()
        req.names = ['robot_description']
        self.pending = True
        future = self.cli.call_async(req)
        future.add_done_callback(self.on_response)

    def on_response(self, future):
        self.pending = False
        try:
            result = future.result()
        except Exception:
            return
        if not result.values:
            return
        desc = result.values[0].string_value
        if desc and 'imu_controller' in desc:
            self.spawned = True
            msg = String()
            msg.data = f'SPAWNED:{self.model_name}'
            self.status_pub.publish(msg)
            self.get_logger().info(msg.data)
        else:
            msg = String()
            msg.data = 'WAITING'
            self.status_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = SpawnModelStub()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
