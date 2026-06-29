#!/usr/bin/env python3
"""
VelocityInverter — Jembatan antara Nav2/Teleop dan Hardware ZLAC

Pipeline (SAMA untuk teleop dan Nav2):
  teleop/Nav2 → /cmd_vel_raw → [node ini] → /cmd_vel → ct.py → ZLAC motor

Inversi diperlukan karena pemasangan motor terbalik secara fisik.
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class VelocityInverter(Node):
    def __init__(self):
        super().__init__('velocity_inverter')
        
        # Subscribe dari Nav2 (velocity_smoother output di-remap ke /cmd_vel_raw)
        # Pipeline teleop: teleop --ros-args -r cmd_vel:=/cmd_vel_raw
        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel_raw',
            self.cmd_callback,
            10)
            
        # Publish ke hardware (ct.py subscribe /cmd_vel)
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info("VelocityInverter Aktif! /cmd_vel_raw -> invert -> /cmd_vel (hardware)")

    def cmd_callback(self, msg):
        inverted_msg = Twist()
        
        # Membalikkan arah Maju/Mundur (karena motor terpasang terbalik)
        inverted_msg.linear.x = msg.linear.x * -1.0 
        
        # Membalikkan arah Kiri/Kanan (karena putaran berlawanan)
        inverted_msg.angular.z = msg.angular.z * -1.0 
        
        self.publisher.publish(inverted_msg)

def main(args=None):
    rclpy.init(args=args)
    node = VelocityInverter()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()