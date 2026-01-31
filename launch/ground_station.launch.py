# run in ground station computer

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='joy',
            executable='joy_node',
            name='joy_node'
        ),
        Node(
            package='rov_control',
            executable='rov_teleop',
            name='rov_teleop'
        )
    ])
    
if __name__ == '__main__':
    generate_launch_description()   