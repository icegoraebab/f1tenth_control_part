#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Path, Odometry
from geometry_msgs.msg import Twist
import math

class PurePursuit(Node):
    def __init__(self):
        super().__init__('pure_pursuit_node')
        self.declare_parameter('lookahead', 1.2)
        self.declare_parameter('v_max', 3.0)
        self.declare_parameter('a_max', 3.0)
        self.declare_parameter('curv_slowdown', 2.5)
        self.declare_parameter('rate_hz', 50.0)
        self.Ld = float(self.get_parameter('lookahead').value)
        self.v_max = float(self.get_parameter('v_max').value)
        self.a_max = float(self.get_parameter('a_max').value)
        self.k_curv = float(self.get_parameter('curv_slowdown').value)
        self.dt = 1.0/float(self.get_parameter('rate_hz').value)

        self.path = []
        self.x = 0.0; self.y = 0.0; self.yaw = 0.0; self.v_cmd = 0.0
        self.path_sub = self.create_subscription(Path, 'global_path', self.on_path, 10)
        self.odom_sub = self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.pub_cmd = self.create_publisher(Twist, 'cmd_vel', 10)
        self.timer = self.create_timer(self.dt, self.on_tick)
        self.get_logger().info('pure_pursuit_node running.')

    def on_path(self, msg: Path):
        self.path = [(p.pose.position.x, p.pose.position.y) for p in msg.poses]

    def on_odom(self, msg: Odometry):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        z = msg.pose.pose.orientation.z
        w = msg.pose.pose.orientation.w
        self.yaw = math.atan2(2.0*z*w, 1.0 - 2.0*z*z)

    def nearest_index(self):
        if not self.path:
            return -1
        dmin = 1e9; idx = -1
        for i,(px,py) in enumerate(self.path):
            d = (px-self.x)**2 + (py-self.y)**2
            if d < dmin:
                dmin = d; idx = i
        return idx

    def target_point(self, start_idx):
        if start_idx < 0 or not self.path:
            return None
        acc = 0.0
        last = (self.path[start_idx][0], self.path[start_idx][1])
        for j in range(start_idx+1, len(self.path)):
            cur = self.path[j]
            ds = math.hypot(cur[0]-last[0], cur[1]-last[1])
            acc += ds
            if acc >= self.Ld:
                return cur
            last = cur
        return self.path[-1]

    def on_tick(self):
        if len(self.path) < 2:
            return
        i0 = self.nearest_index()
        tgt = self.target_point(i0)
        if tgt is None:
            return
        dx = tgt[0] - self.x
        dy = tgt[1] - self.y
        tx =  math.cos(self.yaw)*dx + math.sin(self.yaw)*dy
        ty = -math.sin(self.yaw)*dx + math.cos(self.yaw)*dy
        Ld = max(0.1, math.hypot(tx, ty))
        alpha = math.atan2(ty, tx)
        kappa = (2.0*math.sin(alpha)) / Ld
        v_target = min(self.v_max, self.k_curv / (abs(kappa)+1e-3))
        if v_target > self.v_cmd:
            self.v_cmd = min(v_target, self.v_cmd + self.a_max*self.dt)
        else:
            self.v_cmd = max(v_target, self.v_cmd - self.a_max*self.dt)
        w_cmd = self.v_cmd * kappa

        cmd = Twist()
        cmd.linear.x = self.v_cmd
        cmd.angular.z = w_cmd
        self.pub_cmd.publish(cmd)

def main():
    rclpy.init()
    node = PurePursuit()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
