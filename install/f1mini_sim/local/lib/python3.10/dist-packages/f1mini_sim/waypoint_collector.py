#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped, PoseStamped
from nav_msgs.msg import Path
from std_srvs.srv import Empty
import os

class WaypointCollector(Node):
    def __init__(self):
        super().__init__('waypoint_collector')
        self.declare_parameter('frame_id', 'map')
        self.frame_id = self.get_parameter('frame_id').get_parameter_value().string_value
        self.path_pub = self.create_publisher(Path, 'global_path', 10)
        self.sub = self.create_subscription(PointStamped, '/clicked_point', self.on_point, 10)
        self.clear_srv = self.create_service(Empty, 'clear_path', self.on_clear)
        self.save_srv = self.create_service(Empty, 'save_path', self.on_save)
        self.points = []
        self.get_logger().info('waypoint_collector ready. Click points in RViz.')

    def on_point(self, msg: PointStamped):
        if msg.header.frame_id and msg.header.frame_id != self.frame_id:
            self.get_logger().warn(f'clicked_point in {msg.header.frame_id}, expected {self.frame_id}. Using raw coords.')
        self.points.append((msg.point.x, msg.point.y))
        self.publish_path()

    def publish_path(self):
        path = Path()
        path.header.frame_id = self.frame_id
        path.header.stamp = self.get_clock().now().to_msg()
        for x, y in self.points:
            ps = PoseStamped()
            ps.header.frame_id = self.frame_id
            ps.header.stamp = self.get_clock().now().to_msg()
            ps.pose.position.x = x
            ps.pose.position.y = y
            ps.pose.orientation.w = 1.0
            path.poses.append(ps)
        self.path_pub.publish(path)

    def on_clear(self, request, response):
        self.points = []
        self.publish_path()
        self.get_logger().info('Path cleared.')
        return response

    def on_save(self, request, response):
        os.makedirs(os.path.expanduser('~/.f1mini'), exist_ok=True)
        out = os.path.expanduser('~/.f1mini/path.csv')
        with open(out, 'w') as f:
            for x, y in self.points:
                f.write(f'{x},{y}\n')
        self.get_logger().info(f'Saved: {out} ({len(self.points)} pts)')
        return response

def main():
    rclpy.init()
    node = WaypointCollector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
