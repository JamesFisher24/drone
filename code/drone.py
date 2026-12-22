import os
import cv2
import flask
import threading
import time
import datetime
import numpy as np
from gpiozero import AngularServo
from pupil_apriltags import Detector
from pymavlink import mavutil
import RPi.GPIO as GPIO

# Force gpiozero to use the hardware-timed pigpio library for smooth movement
os.environ["GPIOZERO_PIN_FACTORY"] = "pigpio"
# --- CONFIGURATION ---
# Camera Resolution: Lower = Higher FPS. 640x480 is standard for Pi Zero.
RESOLUTION = (640, 480) 

# Tag Size in Meters (Measure your printed tag's black square edge)
TAG_SIZE_METERS = 0.05  # Example: 5cm tag

# Camera Calibration Estimates (Approximate for Pi Camera V2)
# For precise navigation, you must calibrate your specific camera.
# Format: [fx, fy, cx, cy]
CAMERA_PARAMS = [500, 500, 320, 240] 

# MAVLink Configuration
BAUD = 57600
PORT = '/dev/serial0'

connection = mavutil.mavlink_connection(PORT, baud=BAUD)
connection.mav.request_data_stream_send(
        connection.target_system, connection.target_component,
        mavutil.mavlink.MAV_DATA_STREAM_RC_CHANNELS, 10, 1)
    
connection.recv_match(type='SERVO_OUTPUT_RAW', blocking=True)

# Enable web app
web_app_enable = True
app = flask.Flask(__name__)
camera_servo = AngularServo(
    25,                     # GPIO Pin 25
    min_angle=1000,            # Mapping 1ms to 0 degrees
    max_angle=2000,          # Mapping 4ms to 180 degrees
    min_pulse_width=0.001166,  # 1ms in seconds
    max_pulse_width=0.0029,   # 4ms in seconds
    initial_angle=2000
)
APRILTAG_READING_ANGLE = 2000

gripper_servo = AngularServo(
    23,                     # GPIO Pin 23
    min_angle=0,            # Mapping 1ms to 0 degrees
    max_angle=180,          # Mapping 4ms to 180 degrees
    min_pulse_width=0.001,  # 1ms in seconds
    max_pulse_width=0.004   # 4ms in seconds
)
GRIPPER_CLOSED_ANGLE = 90
GRIPPER_OPEN_ANGLE = 0


class PwmReader():
    def __init__(self):
        self.msg = None
        
    def get_mode(self):
        new_msg = connection.recv_match(type='SERVO_OUTPUT_RAW', blocking=False)
        if new_msg:
            self.msg = new_msg
            
        if self.msg is None:
            return "image"
            
        pulse_width = self.msg.servo8_raw
        if pulse_width == 1300:
            return "video"
        elif pulse_width == 1500:
            return "image"
        elif pulse_width == 1700:
            return "apriltag"
        return "Not Set"

# --- THREADED CAMERA CLASS ---
# This keeps the camera reading frames in the background so the 
# web stream doesn't freeze during AprilTag processing.
class VideoCamera(object):
    def __init__(self):
        print("Initializing Camera...")
        
        # Check operating system to determine camera source
        import platform
        if platform.system() == "Linux":
            # Using v4l2src pipeline for Camera Module 3 on /dev/video0
            pipeline = (
                "libcamerasrc ! "
                "video/x-raw,format=NV12,width=640,height=480 ! "
                "videoconvert ! "
                "video/x-raw,format=BGR ! "
                "appsink drop=True"
            )
            print("Detected Linux: Using V4L2 pipeline for Raspberry Pi Camera Module 3.")
            self.video = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
        else:
            # Standard webcam index for Mac/Windows
            print(f"Detected {platform.system()}: Using standard webcam (index 0).")
            self.video = cv2.VideoCapture(0)

        if not self.video.isOpened():
            print("CRITICAL ERROR: Could not open camera!")
            if platform.system() == "Linux":
                print("Make sure you ran: sudo apt install gstreamer1.0-libcamera")
        else:
            print("SUCCESS: Camera is active.")

        self.lock = threading.Lock()
        self.running = True
        
        # Start background thread
        threading.Thread(target=self.update, args=()).start()

    def __del__(self):
        self.running = False
        self.video.release()

    def update(self):
        while self.running:
            grabbed, frame = self.video.read()
            with self.lock:
                if grabbed:
                    self.grabbed = grabbed
                    self.frame = frame
                    self.is_new = True
            time.sleep(0.01)

    def get_frame(self):
        with self.lock:
            if not hasattr(self, 'grabbed') or not self.grabbed:
                return None
            if not getattr(self, 'is_new', False):
                return None
            self.is_new = False
            return self.frame.copy()
# Initialize Camera, Detector, and PWM Reader globally
camera_stream = VideoCamera()
detector = Detector(families='tag36h11', nthreads=1)
pwm_reader = PwmReader()

processed_frame_lock = threading.Lock()
latest_processed_frame = None

def main_processing_loop():
    global latest_processed_frame
    
    video_writer = None
    last_mode = None
    
    while True:
        if pwm_reader.msg:
            # Check Channel 11 to set gripper state
            if pwm_reader.msg.servo11_raw == 1200:
                gripper_servo.angle = GRIPPER_CLOSED_ANGLE
            elif pwm_reader.msg.servo11_raw == 1000:
                gripper_servo.angle = GRIPPER_OPEN_ANGLE

        frame = camera_stream.get_frame()
        if frame is None:
            time.sleep(0.01)
            continue
            
        current_mode = pwm_reader.get_mode()
        
        # --- Handle Mode Transitions ---
        if current_mode != last_mode:
            print(f"Mode switched from {last_mode} to: {current_mode}")
            
            # Clean up if exiting video mode
            if last_mode == "video" and video_writer is not None:
                video_writer.release()
                video_writer = None
                print("Stopped recording video.")
                
            # If entering image mode, snap a photo
            if current_mode == "image": 
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"image_{timestamp}.jpg"
                cv2.imwrite(filename, frame)
                print(f"Saved image: {filename}")
                
            # If entering video mode, start writing
            if current_mode == "video":
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"video_{timestamp}.avi"
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                video_writer = cv2.VideoWriter(filename, fourcc, 30.0, RESOLUTION)
                print(f"Started recording video: {filename}")
                
            last_mode = current_mode

        # --- Mode-Specific Actions ---
        if current_mode == "apriltag":
            camera_servo.angle = APRILTAG_READING_ANGLE
            
            # 1. Convert to Grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # 2. Detect Tags
            detections = detector.detect(gray, 
                                         estimate_tag_pose=True, 
                                         camera_params=CAMERA_PARAMS, 
                                         tag_size=TAG_SIZE_METERS)

            # 3. ONLY proceed if at least one tag is found
            if detections:
                tag = detections[0]  # Now safe to access index 0
                pts = tag.corners.reshape((-1, 1, 2)).astype(int)
                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                
                pose_t = tag.pose_t.flatten() 
                x, y, z = pose_t[0], pose_t[1], pose_t[2]
                
                # Calculate and send MAVLink data
                angle_x = np.arctan2(x, z)
                angle_y = np.arctan2(y, z)
                connection.mavlink.landing_target_send(
                    0, 0, mavutil.mavlink.MAV_FRAME_BODY_NED,
                    angle_x, angle_y, z, 0, 0
                )

                label = f"ID:{tag.tag_id} X:{x:.2f}m Y:{y:.2f}m Z:{z:.2f}m"
                cv2.rectangle(frame, (pts[0][0][0], pts[0][0][1] - 20), 
                                        (pts[0][0][0] + 150, pts[0][0][1]), (0,0,0), -1)
                cv2.putText(frame, label, (pts[0][0][0], pts[0][0][1] - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            else:
                # Optional: Draw a "No Tag" message on the screen
                cv2.putText(frame, "NO TAG DETECTED", (10, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        else:
            camera_servo.angle = pwm_reader.msg.servo10_raw

        if current_mode == "video" and video_writer is not None:
            video_writer.write(frame)
            
        # Draw current mode text on frame
        cv2.putText(frame, f"MODE: {current_mode.upper()}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        # Update latest frame for web stream
        with processed_frame_lock:
            latest_processed_frame = frame.copy()

# Start the background processing loop
threading.Thread(target=main_processing_loop, daemon=True).start()

def web_stream():
    """Generator for Flask to stream video"""
    while True:
        with processed_frame_lock:
            frame = latest_processed_frame
        
        if frame is None:
            time.sleep(0.05)
            continue
            
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.03) # Cap stream fps

@app.route('/')
def index():
    return """
    <html>
        <head><title>AprilTag Telemetry</title></head>
        <body style="background-color: #222; color: white; text-align: center;">
            <h1>Drone Vision Feed</h1>
            <img src="/video_feed" style="width: 80%; border: 2px solid #555;">
        </body>
    </html>
    """

@app.route('/video_feed')
def video_feed():
    return flask.Response(web_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__' and web_app_enable:
    # Host 0.0.0.0 makes it accessible on the local network
    app.run(host='0.0.0.0', port=5000, threaded=True)