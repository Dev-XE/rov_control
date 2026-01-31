import rclpy
import serial
import time
from rclpy.node import Node
from rov_interfaces.msg import ActuatorCmd

class SerialBridge(Node):
    def __init__(self):
        super().__init__('serial_bridge')
        self.subscription = self.create_subscription(ActuatorCmd, 'actuator_cmd', self.write_serial, 10)
        
        # Configure Serial Port (Check if it's /dev/ttyUSB0 or /dev/ttyACM0)
        try:
            self.ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
            time.sleep(2) # Wait for ESP32 reset
            self.get_logger().info('Serial Connected to ESP32')
        except Exception as e:
            self.get_logger().error(f'Could not connect to Serial: {e}')

    def write_serial(self, msg):
        if hasattr(self, 'ser') and self.ser.is_open:
            # Format: <PWM, SERVO_L, SERVO_R>\n
            packet = f"<{msg.thruster_pwm},{msg.servo_left},{msg.servo_right}>\n"
            self.ser.write(packet.encode('utf-8'))

def main(args=None):
    rclpy.init(args=args)
    node = SerialBridge()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':  
    main()  