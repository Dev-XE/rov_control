# run in pi

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. The Mixer (Calculates math for Thruster + Flaps)
        Node(
            package='rov_control',
            executable='rov_mixer',
            name='rov_mixer',
            output='screen'
        ),
        
        # 2. The Bridge (Sends commands to ESP32 via USB)
        Node(
            package='rov_control',
            executable='serial_bridge',
            name='serial_bridge',
            output='screen'
        ),
        
        # 3. The Camera (Captures video, filters it, and sends to Laptop)
        Node(
            package='rov_control',
            executable='camera_node',
            name='camera_node',
            output='screen'
        )
    ])