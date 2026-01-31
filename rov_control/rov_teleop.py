import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist

class RovTeleop(Node):
    def __init__(self):
        super().__init__('rov_teleop')
        self.subscription = self.create_subscription(Joy, 'joy', self.joy_callback, 10)
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)

    def joy_callback(self, msg):
        twist = Twist()
        
        # LOGITECH F310 MAPPING (Check if your mode is 'X' or 'D')
        # Axis 1: Left Stick Up/Down (Surge)
        # Axis 3: Right Stick Left/Right (Yaw/Turn)
        # Axis 4: Right Stick Up/Down (Pitch/Dive)
        
        twist.linear.x = msg.axes[1]  # Surge
        twist.angular.z = msg.axes[3] # Yaw
        twist.angular.y = msg.axes[4] # Pitch
        
        self.publisher.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = RovTeleop()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()