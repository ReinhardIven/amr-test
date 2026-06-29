import sys
import math

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

ZLAC_PATH = '/home/zulfan/Documents/Kuliah/SMT8/Penrek/Codebase/ZLAC8015D_python'
sys.path.insert(0, ZLAC_PATH)
from zlac8015d.ZLAC8015D import Controller as ZLACController


class ZlacOdomNode(Node):

    def __init__(self):
        super().__init__('zlac_odom_node')

        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('wheel_radius', 0.1)
        self.declare_parameter('wheel_separation', 0.5)
        self.declare_parameter('cpr', 16385)
        self.declare_parameter('odom_frame', 'odom')
        self.declare_parameter('base_frame', 'base_link')

        port            = self.get_parameter('port').value
        self.R          = self.get_parameter('wheel_radius').value
        self.b          = self.get_parameter('wheel_separation').value
        self.cpr        = self.get_parameter('cpr').value
        self.odom_frame = self.get_parameter('odom_frame').value
        self.base_frame = self.get_parameter('base_frame').value

        self.zlac = ZLACController(port=port)

        l0, r0 = self.zlac.get_wheels_tick()
        self.last_tick_L = int(l0)
        self.last_tick_R = int(r0)
        self.x     = 0.0
        self.y     = 0.0
        self.theta = 0.0
        self.last_time = self.get_clock().now()

        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.tf_broadcaster = TransformBroadcaster(self)

        self.create_timer(0.02, self.timer_callback)
        self.get_logger().info('zlac_odom_node started')

    def timer_callback(self):
        pass


def main(args=None):
    rclpy.init(args=args)
    node = ZlacOdomNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
