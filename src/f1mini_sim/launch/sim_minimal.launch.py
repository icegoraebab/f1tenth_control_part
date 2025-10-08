from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='tf2_ros', executable='static_transform_publisher',
            arguments=['0','0','0','0','0','0','map','odom'], output='screen'
        ),
        Node(
            package='f1mini_sim', executable='waypoint_collector', name='waypoint_collector',
            parameters=[{'frame_id': 'map'}]
        ),
        Node(
            package='f1mini_sim', executable='kinematic_acker_sim', name='kinematic_acker_sim',
            parameters=[{'wheelbase': 0.33, 'rate_hz': 100.0}]
        ),
        Node(
            package='f1mini_sim', executable='pure_pursuit_node', name='pure_pursuit_node',
            parameters=[{'lookahead': 1.2, 'v_max': 3.0, 'a_max': 3.0, 'curv_slowdown': 2.5, 'rate_hz': 50.0}]
        )
    ])
