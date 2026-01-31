import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from rov_interfaces.msg import ActuatorCmd

class RovMixer(Node):
    def __init__(self):
        super().__init__('rov_mixer')
        self.subscription = self.create_subscription(Twist, 'cmd_vel', self.cmd_callback, 10)
        self.publisher = self.create_publisher(ActuatorCmd, 'actuator_cmd', 10)

    def cmd_callback(self, msg):
        cmd = ActuatorCmd()

        # 1. THRUSTER MIXING (T200)
        # Input: -1.0 to 1.0 -> Output: 1100 to 1900
        cmd.thruster_pwm = int(1500 + (msg.linear.x * 400))
        
        # 2. FLAP MIXING (Elevon Style)
        # Base angle is 90 degrees (Flaps flat)
        # Pitch (Dive) moves both same way
        # Yaw (Turn) moves them opposite ways
        
        pitch_impact = msg.angular.y * 45  # Max deflection +/- 45 deg
        yaw_impact = msg.angular.z * 45

        left_target = 90 + pitch_impact + yaw_impact
        right_target = 90 + pitch_impact - yaw_impact

        # Clamp safely between 0 and 180
        cmd.servo_left = int(max(0, min(180, left_target)))
        cmd.servo_right = int(max(0, min(180, right_target)))

        self.publisher.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = RovMixer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()  