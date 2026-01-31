import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
import cv2 as cv
import numpy as np

class CameraNode(Node):
    def __init__(self):
        super().__init__('camera_node')
        # CHANGE 1: Publish CompressedImage to save bandwidth
        self.publisher_ = self.create_publisher(CompressedImage, 'camera/image_raw/compressed', 10)
        
        # CHANGE 2: Reduced framerate to 20fps to save CPU for the heavy filters
        self.timer = self.create_timer(1.0/20.0, self.capture_and_publish)

        # GStreamer is great for Pi, but if it fails, fallback to standard Index 0
        self.gst_pipeline = (
            "v4l2src device=/dev/video0 ! "
            "video/x-raw,width=640,height=480,framerate=30/1 ! "
            "videoconvert ! appsink drop=1"
        )
        
        try:
            self.cap = cv.VideoCapture(self.gst_pipeline, cv.CAP_GSTREAMER)
            if not self.cap.isOpened():
                self.get_logger().warn("GStreamer failed, falling back to standard V4L2...")
                self.cap = cv.VideoCapture(0)
        except Exception as e:
            self.get_logger().error(f"Camera Init Failed: {e}")

        # Pre-calculate Gamma Lookup Table (Optimization)
        gamma = 1.2
        self.gamma_lookup = np.array([((i / 255.0) ** (1.0 / gamma)) * 255 for i in range(256)]).astype("uint8")

    def capture_and_publish(self):
        ret, frame = self.cap.read()
        if not ret:
            # self.get_logger().warn("Frame drop") # Commented out to reduce spam
            return

        # --- UNDERWATER FILTERS START ---
        try:
            # 1. CLAHE (Contrast Correction) - The heaviest step
            lab = cv.cvtColor(frame, cv.COLOR_BGR2LAB)
            l, a, b = cv.split(lab)
            clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            l = clahe.apply(l)
            lab = cv.merge((l,a,b))
            frame = cv.cvtColor(lab, cv.COLOR_LAB2BGR)

            # 2. Red Boost (Corrects Cyan tint)
            b_ch, g_ch, r_ch = cv.split(frame)
            # Tweaked math: Add 50% Red, Subtract 20% Green
            r_ch = cv.addWeighted(r_ch, 1.5, g_ch, -0.2, 0)
            frame = cv.merge((b_ch, g_ch, r_ch))

            # 3. Gamma Correction (Brightness)
            frame = cv.LUT(frame, self.gamma_lookup)
            
        except Exception as e:
            self.get_logger().error(f"Filter Error: {e}")
        # --- UNDERWATER FILTERS END ---

        # CHANGE 3: Compress to JPEG before sending
        msg = CompressedImage()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.format = "jpeg"
        
        # Quality 50 is the "sweet spot" for ROVs (good speed, decent look)
        msg.data = cv.imencode('.jpg', frame, [cv.IMWRITE_JPEG_QUALITY, 50])[1].tobytes()
        
        self.publisher_.publish(msg)

    def __del__(self):
        if hasattr(self, 'cap'):
            self.cap.release()

def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()