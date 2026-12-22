import cv2
import flask
import threading
import time
import numpy as np
from pupil_apriltags import Detector

# --- CONFIGURATION ---
# Camera Resolution: Lower = Higher FPS. 640x480 is standard for Pi Zero.
RESOLUTION = (640, 480) 

# Tag Size in Meters (Measure your printed tag's black square edge)
TAG_SIZE_METERS = 0.05  # Example: 5cm tag

# Camera Calibration Estimates (Approximate for Pi Camera V2)
# For precise navigation, you must calibrate your specific camera.
# Format: [fx, fy, cx, cy]
CAMERA_PARAMS = [500, 500, 320, 240] 

app = flask.Flask(__name__)

# --- THREADED CAMERA CLASS ---
# This keeps the camera reading frames in the background so the 
# web stream doesn't freeze during AprilTag processing.
class VideoCamera(object):
    def __init__(self):
        print("Initializing Camera via GStreamer...")
        
        # This is the "Magic String" that connects OpenCV to Libcamera
        # It asks for 640x480 at 30fps and converts the color to BGR (what OpenCV needs)
        pipeline = (
            "libcamerasrc ! "
            "video/x-raw, width=640, height=480, framerate=30/1 ! "
            "videoconvert ! "
            "video/x-raw, format=BGR ! "
            "appsink"
        )
        
        # We pass cv2.CAP_GSTREAMER to tell OpenCV to use the string above
        self.video = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

        if not self.video.isOpened():
            print("CRITICAL ERROR: Could not open GStreamer pipeline!")
            print("Make sure you ran: sudo apt install gstreamer1.0-libcamera")
        else:
            print("SUCCESS: Camera pipeline is active.")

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
            time.sleep(0.01)

    def get_frame(self):
        with self.lock:
            if not hasattr(self, 'grabbed') or not self.grabbed:
                return None
            return self.frame.copy()
# Initialize Camera and Detector globally
camera_stream = VideoCamera()
detector = Detector(families='tag36h11', nthreads=1)

def process_frame():
    while True:
        frame = camera_stream.get_frame()
        if frame is None:
            continue

        # 1. Convert to Grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 2. Detect Tags
        detections = detector.detect(gray, 
                                     estimate_tag_pose=True, 
                                     camera_params=CAMERA_PARAMS, 
                                     tag_size=TAG_SIZE_METERS)
        if detections:
            tag = detections[0] # Assuming only one tag is visible
            # 3. Draw and Calculate Telemetry

            # Draw Bounding Box
            pts = tag.corners.reshape((-1, 1, 2)).astype(int)
            cv2.polylines(frame, [pts], True, (0, 255, 0), 2)

            # Extract Pose (Distance)
            # t_vec is the Translation Vector [x, y, z] in meters
            # z is the forward distance to the tag
            pose_t = tag.pose_t.flatten() 
            dist_meters = pose_t[2]
            
            # Label the tag with ID and Distance
            label = f"ID:{tag.tag_id} D:{dist_meters:.2f}m"
        
            # Draw Text Background
            cv2.rectangle(frame, (pts[0][0][0], pts[0][0][1] - 20), 
                                    (pts[0][0][0] + 150, pts[0][0][1]), (0,0,0), -1)
            cv2.putText(frame, label, (pts[0][0][0], pts[0][0][1] - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 4. Encode for Web
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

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
    return flask.Response(process_frame(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # Host 0.0.0.0 makes it accessible on the local network
    app.run(host='0.0.0.0', port=5000, threaded=True)





