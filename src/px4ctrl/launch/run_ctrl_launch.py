# -*- coding: utf-8 -*-

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg_share = get_package_share_directory("px4ctrl")
    config_path = os.path.join(pkg_share, 'config', 'ctrl_param_fpv.yaml')

    odom_topic = LaunchConfiguration('odom_topic')
    cmd_topic = LaunchConfiguration('cmd_topic')

    px4ctrl_node = Node(
        package='px4ctrl',
        executable='px4ctrl_node',
        name='px4ctrl',
        output='screen',
        parameters=[config_path],
        remappings=[
            ('odom', odom_topic),
            ('cmd', cmd_topic)
        ]
    )
    return LaunchDescription([
        DeclareLaunchArgument(
            'odom_topic',
            default_value='/mavros/odometry/in',
            description='Odometry source consumed by px4ctrl (FAST-LIO publishes /Odometry).'
        ),
        DeclareLaunchArgument(
            'cmd_topic',
            default_value='/position_cmd',
            description='Position command topic consumed by px4ctrl.'
        ),
        px4ctrl_node
    ])
