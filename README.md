# Autonomous Delivery Drone (<$500)

![Autonomous Delivery Drone in flight carrying a dual-can payload](assets/drone-flight.jpg)

A college-funded **Benedictine College Discovery Project** (James Fisher & Mark Schroder) demonstrating that a custom quadcopter built for **under $500 ($485 total BOM)** can perform autonomous GPS waypoint navigation, computer-vision precision targeting (AprilTags), and payload delivery — challenging commercial delivery systems costing $20,000+.

- **Measured Max Carrying Capacity:** `2.3 kg` (thrust-vs-power bench tested; flight-tested carrying a dual Red Bull can payload)
- **Portfolio Case Study:** [projects.fisherlabs.org/#autonomous-delivery-drone](https://projects.fisherlabs.org/#autonomous-delivery-drone)

---

## System Architecture

The drone uses a two-tier **Companion Computer** architecture that separates flight-critical control from high-level computer vision and payload logic:

- **Flight Controller ("Spine") — Matek H743-SLIM running ArduPilot:** Handles real-time flight stabilization, motor control, GPS waypoint navigation, IMU sensor fusion, and FAA Remote ID compliance.
- **Companion Computer ("Brain") — Raspberry Pi Zero 2 W + Pi Camera Module 3:** Runs onboard Python vision and mission software, detects `tag36h11` AprilTags for precision landing, drives the camera tilt and payload gripper servos, and serves a live annotated Flask video feed.
- **Communications & Telemetry:**
  - **Pi ↔ Flight Controller:** UART **MAVLink** (`/dev/serial0` @ `57600` baud) reading RC/servo channels and sending `LANDING_TARGET` pose updates.
  - **Ground Control Link:** **ESP32 on 2.4 GHz Wi-Fi** streaming MAVLink telemetry between ArduPilot and the ground station (replacing an earlier HC-12 radio prototype).

See [reference/HardwareAndWiring.md](reference/HardwareAndWiring.md) for pinouts and serial setup, and [reference/LegalRequirements.md](reference/LegalRequirements.md) for FAA TRUST / registration / Remote ID compliance notes.

---

## Core Software (`code/`)

| Script | Purpose |
| --- | --- |
| [`code/drone.py`](code/drone.py) | Main companion-computer runtime: reads ArduPilot `SERVO_OUTPUT_RAW` channels via `pymavlink` to switch between `image`, `video`, and `apriltag` modes; controls the camera tilt servo (GPIO 25) and payload gripper servo (GPIO 23) via `gpiozero`/`pigpio`; runs `pupil-apriltags` + OpenCV over GStreamer (`libcamerasrc`) to publish MAVLink `LANDING_TARGET` (`MAV_FRAME_BODY_NED`) corrections; and streams annotated video via Flask on port `5000`. |
| [`code/aprilTag.py`](code/aprilTag.py) | Standalone GStreamer + `pupil-apriltags` + Flask vision streamer for camera and pose-estimation testing. |
| [`code/landing.py`](code/landing.py) | Minimal `pymavlink` `LANDING_TARGET` angle and distance transmission reference. |
| [`code/camera_scan.py`](code/camera_scan.py) | Automated multi-angle camera sweep and capture utility (GPIO 25). |
| [`code/servoStateReader.py`](code/servoStateReader.py) | Logs all 16 ArduPilot `SERVO_OUTPUT_RAW` PWM channels to `servo_logs.csv` for channel mapping and debugging. |
| [`code/servoTest.py`](code/servoTest.py) | Hardware servo range calibration script for verifying gripper motion (GPIO 23). |

---

## Hardware & Budget Summary ($485 BOM)

- **Flight & Propulsion:** Matek H743-SLIM Flight Controller, 4-in-1 ESC, 4× brushless motors, propellers, GPS module, LiPo batteries & charger, Remote ID broadcast module
- **Companion & Vision:** Raspberry Pi Zero 2 W, Raspberry Pi Camera Module 3, ESP32 2.4 GHz Wi-Fi MAVLink telemetry module
- **Structure & Payload:** 3D-printed frame/mounts, payload gripper & camera-tilt servos

![Benedictine College Discovery Day Presentation](assets/drone-presentation.jpg)

---

## Setup & Dependencies (Raspberry Pi OS)

Install system packages for hardware-timed PWM and the GStreamer libcamera pipeline:

```bash
sudo apt update
sudo apt install -y python3-pip libopenblas-dev libopencv-dev gstreamer1.0-libcamera pigpio
sudo systemctl enable --now pigpiod
```

Install Python dependencies:

```bash
pip3 install pymavlink pupil-apriltags opencv-python-headless flask numpy gpiozero pigpio
```

Run the main companion-computer runtime:

```bash
cd code
python3 drone.py
```

The live annotated telemetry stream is available on the local network at `http://<RASPBERRY_PI_IP>:5000`.
