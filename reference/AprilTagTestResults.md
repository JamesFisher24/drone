# **Raspberry Pi Zero 2 W: Headless AprilTag Detector & Streamer**

## **1\. Project Overview**

This project transforms a Raspberry Pi Zero 2 W into a "headless" computer vision node for robotics or drones. It captures video, detects AprilTags in real-time using efficient C-based libraries, calculates 3D pose telemetry (distance/ID), and streams the visual output via Wi-Fi to a web browser.

Target Hardware: Raspberry Pi Zero 2 W  
OS: Raspberry Pi OS "Bookworm" (Debian 12\)  
Camera: Raspberry Pi Camera (Module v2, v3, or similar)

## **2\. System Configuration (One-Time Setup)**

### **A. Increase Swap Memory**

The Pi Zero 2 W has only 512MB of RAM. Compiling the vision libraries (specifically pupil-apriltags and numpy) will crash the system unless we temporarily increase the Swap memory (virtual RAM on the SD card) to 2GB.

1. **Create and enable a 2GB swap file:**  
   sudo fallocate \-l 2G /swapfile  
   sudo chmod 600 /swapfile  
   sudo mkswap /swapfile  
   sudo swapon /swapfile

2. **Verify:** Run free \-h and ensure "Swap" shows \~2.0Gi.

### **B. Install System Dependencies**

We need GStreamer (to talk to the camera on the new OS) and linear algebra libraries.

sudo apt update  
sudo apt install \-y python3-pip libopenblas-dev libopencv-dev gstreamer1.0-libcamera

### **C. Install Python Libraries**

We use pupil-apriltags because it is significantly faster on the Pi Zero than the standard cv2.aruco library.

\# We limit parallel build to 1 core to prevent overheating/crashing during install  
export CMAKE\_BUILD\_PARALLEL\_LEVEL=1  
pip3 install flask pupil-apriltags opencv-python-headless \--break-system-packages

*(Note: \--break-system-packages is required on Bookworm if you are not using a Virtual Environment. For a dedicated robotics Pi, this is acceptable).*

### **D. Clean Up (Important)**

After installation is complete, remove the large swap file to save SD card health.

sudo swapoff /swapfile  
sudo rm /swapfile

## **3\. The Source Code**

Save the following code as /home/pi/tag\_bot.py.

**Key Features:**

* **GStreamer Pipeline:** Bypasses libcamera incompatibilities by using the native libcamerasrc pipeline.  
* **Threaded Capture:** Runs video capture in a background thread to ensure the web server never blocks the camera.  
* **Optimized Detector:** Uses quad\_decimate=2.0 to downscale images, reducing CPU load and sensor noise (fixing "multiple minima" errors).

import cv2  
import flask  
import threading  
import time  
import numpy as np  
from pupil\_apriltags import Detector

\# \--- CONFIGURATION \---  
\# Resolution: 640x480 is the sweet spot for Pi Zero 2 W performance  
RESOLUTION \= (640, 480\) 

\# Tag Size in Meters (Measure the black square of your specific printed tag)  
TAG\_SIZE\_METERS \= 0.05  \# Example: 5cm

\# Camera Calibration Estimates (fx, fy, cx, cy)  
\# These are rough estimates for a Pi Camera V2.   
\# For precision landing, perform a checkerboard calibration.  
CAMERA\_PARAMS \= \[500, 500, 320, 240\] 

app \= flask.Flask(\_\_name\_\_)

\# \--- CAMERA HANDLER \---  
class VideoCamera(object):  
    def \_\_init\_\_(self):  
        print("Initializing Camera via GStreamer...")  
          
        \# GStreamer Pipeline: The "Magic String" for Bookworm OS compatibility  
        \# Requests raw video from libcamera, converts to BGR for OpenCV  
        pipeline \= (  
            "libcamerasrc \! "  
            "video/x-raw, width=640, height=480, framerate=30/1 \! "  
            "videoconvert \! "  
            "video/x-raw, format=BGR \! "  
            "appsink"  
        )  
          
        self.video \= cv2.VideoCapture(pipeline, cv2.CAP\_GSTREAMER)

        if not self.video.isOpened():  
            print("CRITICAL ERROR: Could not open GStreamer pipeline\!")  
            print("Make sure you ran: sudo apt install gstreamer1.0-libcamera")  
        else:  
            print("SUCCESS: Camera pipeline is active.")

        self.grabbed, self.frame \= self.video.read()  
        self.lock \= threading.Lock()  
        self.running \= True  
          
        \# Start background frame grabbing  
        threading.Thread(target=self.update, args=()).start()

    def \_\_del\_\_(self):  
        self.running \= False  
        self.video.release()

    def update(self):  
        while self.running:  
            grabbed, frame \= self.video.read()  
            with self.lock:  
                if grabbed:  
                    self.grabbed \= grabbed  
                    self.frame \= frame  
            time.sleep(0.01) \# Yield to CPU

    def get\_frame(self):  
        with self.lock:  
            if not self.grabbed:  
                return None  
            return self.frame.copy()

\# Initialize Global Objects  
camera\_stream \= VideoCamera()

\# Initialize Detector with Pi Zero Optimizations  
detector \= Detector(  
    families='tag36h11',  
    nthreads=1,         \# Pi Zero has 4 cores, but 1 is safest for stability mixed with Flask  
    quad\_decimate=2.0,  \# Downscale image by 2x. Huge speedup \+ reduces noise.  
    quad\_sigma=0.0,     \# Blur not needed if decimate is 2.0  
    refine\_edges=1,  
    decode\_sharpening=0.25,  
    debug=0  
)

def process\_frame():  
    while True:  
        frame \= camera\_stream.get\_frame()  
        if frame is None:  
            continue

        \# 1\. Convert to Grayscale  
        gray \= cv2.cvtColor(frame, cv2.COLOR\_BGR2GRAY)

        \# 2\. Detect Tags  
        detections \= detector.detect(gray,   
                                     estimate\_tag\_pose=True,   
                                     camera\_params=CAMERA\_PARAMS,   
                                     tag\_size=TAG\_SIZE\_METERS)

        \# 3\. Draw Telemetry  
        for tag in detections:  
            \# Draw Bounding Box  
            pts \= tag.corners.reshape((-1, 1, 2)).astype(int)  
            cv2.polylines(frame, \[pts\], True, (0, 255, 0), 2\)

            \# Extract Distance (z-axis translation)  
            pose\_t \= tag.pose\_t.flatten()   
            dist\_meters \= pose\_t\[2\]  
              
            \# Label  
            label \= f"ID:{tag.tag\_id} {dist\_meters:.2f}m"  
              
            \# Draw Label Background & Text  
            cv2.rectangle(frame, (pts\[0\]\[0\]\[0\], pts\[0\]\[0\]\[1\] \- 20),   
                                 (pts\[0\]\[0\]\[0\] \+ 120, pts\[0\]\[0\]\[1\]), (0,0,0), \-1)  
            cv2.putText(frame, label, (pts\[0\]\[0\]\[0\], pts\[0\]\[0\]\[1\] \- 5),  
                        cv2.FONT\_HERSHEY\_SIMPLEX, 0.5, (0, 255, 0), 2\)

        \# 4\. Encode to JPEG for Browser  
        ret, buffer \= cv2.imencode('.jpg', frame)  
        frame\_bytes \= buffer.tobytes()

        \# Multipart Streaming  
        yield (b'--frame\\r\\n'  
               b'Content-Type: image/jpeg\\r\\n\\r\\n' \+ frame\_bytes \+ b'\\r\\n')

@app.route('/')  
def index():  
    return """  
    \<html\>  
        \<head\>\<title\>Pi Zero Vision\</title\>\</head\>  
        \<body style="background: \#111; color: \#ddd; text-align: center; font-family: sans-serif;"\>  
            \<h2\>Drone Vision Feed\</h2\>  
            \<img src="/video\_feed" style="width: 100%; max-width: 640px; border: 2px solid \#444;"\>  
        \</body\>  
    \</html\>  
    """

@app.route('/video\_feed')  
def video\_feed():  
    return flask.Response(process\_frame(), mimetype='multipart/x-mixed-replace; boundary=frame')

if \_\_name\_\_ \== '\_\_main\_\_':  
    app.run(host='0.0.0.0', port=5000, threaded=True)

## **4\. Running the System**

### **Manual Start**

1. Run the script:  
   python3 tag\_bot.py

2. Open a browser on any device on the same Wi-Fi network:  
   http://\<RASPBERRY\_PI\_IP\>:5000

### **Auto-Start (Systemd Service)**

To make the detection start automatically when the Pi powers up (essential for headless drones):

1. Create service file: sudo nano /etc/systemd/system/tagbot.service  
2. Paste content:  
   \[Unit\]  
   Description=AprilTag Streamer  
   After=network.target

   \[Service\]  
   User=pi  
   WorkingDirectory=/home/pi  
   ExecStart=/usr/bin/python3 /home/pi/tag\_bot.py  
   Restart=always  
   RestartSec=5

   \[Install\]  
   WantedBy=multi-user.target

3. Enable it:  
   sudo systemctl enable tagbot.service  
   sudo systemctl start tagbot.service

## **5\. Troubleshooting Guide**

| Issue | Cause | Fix |
| :---- | :---- | :---- |
| **"Install Failed" / System Freeze** | Out of RAM. | Ensure you created the 2GB Swap file in Section 2A. |
| **"GStreamer warning: pipeline have not been created"** | Missing plugins or wrong string. | Install gstreamer1.0-libcamera and use the GStreamer class provided in code. |
| **"more than one minima found"** | Sensor noise or glare. | The code uses quad\_decimate=2.0 to fix this. Improve lighting. |
| **Stream lags/stutters** | Poor Wi-Fi signal. | The Pi Zero 2 W antenna is small. Detection logic runs on the Pi regardless of stream quality. |
| **Distance value is wrong** | Incorrect tag size. | Update TAG\_SIZE\_METERS in the python script to match your physical printout. |

