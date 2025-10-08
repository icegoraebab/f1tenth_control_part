#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, TransformStamped
from nav_msgs.msg import Odometry
from tf2_ros import TransformBroadcaster
import math

class KinematicAckerSim(Node):
    def __init__(self):
        super().__init__('kinematic_acker_sim')
        self.declare_parameter('frame_odom', 'odom')
        self.declare_parameter('frame_base', 'base_link')
        self.declare_parameter('wheelbase', 0.33)
        self.declare_parameter('rate_hz', 100.0)
        self.declare_parameter('v_limit', 5.0)
        self.declare_parameter('omega_limit', 3.0)
        self.frame_odom = self.get_parameter('frame_odom').value
        self.frame_base = self.get_parameter('frame_base').value
        self.L = float(self.get_parameter('wheelbase').value)
        self.rate = float(self.get_parameter('rate_hz').value)
        self.v_lim = float(self.get_parameter('v_limit').value)
        self.w_lim = float(self.get_parameter('omega_limit').value)

        self.x = 0.0; self.y = 0.0; self.yaw = 0.0; self.v = 0.0
        self.cmd_v = 0.0; self.cmd_w = 0.0

        self.odom_pub = self.create_publisher(Odometry, 'odom', 10)
        self.tf_brd = TransformBroadcaster(self)
        self.sub = self.create_subscription(Twist, 'cmd_vel', self.on_cmd, 10)
        self.dt = 1.0 / self.rate
        self.timer = self.create_timer(self.dt, self.on_tick)
        self.get_logger().info('kinematic_acker_sim running.')

    def on_cmd(self, msg: Twist):
        self.cmd_v = max(-self.v_lim, min(self.v_lim, msg.linear.x))
        self.cmd_w = max(-self.w_lim, min(self.w_lim, msg.angular.z))

    def on_tick(self):
        v = self.cmd_v
        w = self.cmd_w
        self.x += v * math.cos(self.yaw) * self.dt
        self.y += v * math.sin(self.yaw) * self.dt
        self.yaw += w * self.dt

        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = self.frame_odom
        odom.child_frame_id = self.frame_base
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        cy = math.cos(self.yaw*0.5); sy = math.sin(self.yaw*0.5)
        odom.pose.pose.orientation.z = sy
        odom.pose.pose.orientation.w = cy
        odom.twist.twist.linear.x = v
        odom.twist.twist.angular.z = w
        self.odom_pub.publish(odom)

        t = TransformStamped()
        t.header.stamp = odom.header.stamp
        t.header.frame_id = self.frame_odom
        t.child_frame_id = self.frame_base
        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0
        t.transform.rotation.z = sy
        t.transform.rotation.w = cy
        self.tf_brd.sendTransform(t)

def main():
    rclpy.init()
    node = KinematicAckerSim()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
