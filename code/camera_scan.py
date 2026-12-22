import os
import cv2
import time
import datetime
from gpiozero import AngularServo

# Force gpiozero to use the hardware-timed pigpio library for smooth movement.
# This requires 'sudo pigpiod' to be running on the Raspberry Pi.
os.environ["GPIOZERO_PIN_FACTORY"] = "pigpio"

# --- CONFIGURATION ---
# Camera Servo on GPIO Pin 25 (Match drone.py configuration)
# Using 1000-2000 as the "angle" range to simplify PWM mapping.
SERVO_PIN = 25
SCAN_ANGLES = [1200, 1500, 1800]  # Example angles (Down, Straight, Up-ish)
DELAY_BETWEEN_SHOTS = 5            # Seconds to wait between each angle

# GStreamer pipeline for Raspberry Pi Camera Module 3 (Match drone.py)
PIPELINE = (
    "libcamerasrc ! "
    "video/x-raw,format=NV12,width=640,height=480 ! "
    "videoconvert ! "
    "video/x-raw,format=BGR ! "
    "appsink drop=True"
)

def main():
    print("--- Drone Camera Scan Initializing ---")
    
    # Initialize Servo
    try:
        camera_servo = AngularServo(
            SERVO_PIN,
            min_angle=1000,
            max_angle=2000,
            min_pulse_width=0.001166,
            max_pulse_width=0.0029,
            initial_angle=1500
        )
        print(f"Servo initialized on pin {SERVO_PIN}")
    except Exception as e:
        print(f"Servo Error: {e}")
        return

    # Initialize Camera
    cap = cv2.VideoCapture(PIPELINE, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("CRITICAL ERROR: Could not open camera pipeline.")
        return
    print("Camera pipeline active.")

    # Create images directory if it doesn't exist
    if not os.path.exists("scans"):
        os.makedirs("scans")

    try:
        print(f"Starting loop. Pictures will be saved to the 'scans/' folder.")
        print("Press Ctrl+C to stop.")
        
        while True:
            for angle in SCAN_ANGLES:
                print(f"\nTargeting Angle: {angle}")
                camera_servo.angle = angle
                
                # Wait for servo to move and vibration to settle
                time.sleep(2)
                
                # Capture frame
                # Note: We read a few frames to clear the buffer and get a fresh one
                for _ in range(5):
                    cap.read()
                
                ret, frame = cap.read()
                
                if ret:
                    timestamp = datetime.datetime.now().strftime("%H%M%S")
                    filename = f"scans/scan_A{angle}_{timestamp}.jpg"
                    cv2.imwrite(filename, frame)
                    print(f"Saved: {filename}")
                else:
                    print("Error: Could not grab frame.")

                print(f"Waiting {DELAY_BETWEEN_SHOTS}s before next shot...")
                time.sleep(DELAY_BETWEEN_SHOTS)

    except KeyboardInterrupt:
        print("\nScan interrupted by user.")
    
    finally:
        print("Cleaning up...")
        cap.release()
        camera_servo.detach()
        print("Done.")

if __name__ == "__main__":
    main()
