# GEMINI.md - Autonomous Delivery Drone Project

## 1. Project Overview

This project aims to design, build, and program a fully autonomous drone for under $500. The primary goal is to perform short-range delivery tasks by navigating to GPS waypoints, identifying a target using computer vision (AprilTags), and actuating a payload gripper.

The project is managed within this directory, containing all relevant documentation, code, and progress tracking.

- **Proposal:** [Proposal.md](reference/Proposal.md)
- **Current Progress:** [PROGRESS.md](reference/PROGRESS.md)

## 2. System Architecture

The drone employs a "Companion Computer" architecture, which separates high-level decision-making from real-time flight control.

- **High-Level Controller (The "Brain"):** A **Raspberry Pi Zero 2 W** runs the main mission logic. It processes camera feeds to detect AprilTags, makes navigation decisions, and sends high-level commands to the flight controller.
- **Low-Level Controller (The "Spine"):** A **Matek H743-SLIM** Flight Controller running **ArduPilot** firmware. It executes real-time tasks like stabilizing the drone, managing motors, and interpreting sensor data (GPS, IMU).
- **Communication:** The Raspberry Pi and the Flight Controller communicate over a **UART** connection using the **MAVLink** protocol. An HC-12 radio module is also connected to the Raspberry Pi, providing a secondary channel for emergency manual control and telemetry.

For a detailed guide on component connections, see [HardwareAndWiring.md](reference/HardwareAndWiring.md).

## 3. Core Software Compomponents

The project's intelligence is primarily driven by two Python scripts.

### 3.1. `code/telemetry_reader.py`

This script is responsible for establishing communication with the Flight Controller and reading telemetry data.

- **Library:** `mavsdk`
- **Purpose:** Connects to the flight controller via MAVLink to access critical data like GPS position, battery status, and flight mode. This serves as the foundation for autonomous navigation.

### 3.2. `reference/AprilTagTestResults.md` (contains `tag_bot.py`)

This file documents a complete, standalone solution for AprilTag detection and video streaming, intended for integration into the main flight script.

- **Libraries:** `pupil-apriltags`, `opencv-python-headless`, `flask`
- **Purpose:**
    1.  Captures video from the Raspberry Pi camera using a GStreamer pipeline.
    2.  Detects AprilTags in the video feed in real-time.
    3.  Calculates the 3D pose and distance of the detected tags.
    4.  Streams the annotated video feed to a web browser for monitoring.

## 4. Setup and Operation

### 4.1. Prerequisites

- Python 3.x
- Key Python libraries: `mavsdk`, `pupil-apriltags`, `opencv-python`, `flask`, `numpy`

Install dependencies as outlined in `reference/AprilTagTestResults.md`:
```bash
# Increase swap to prevent crashes during compilation on Pi Zero
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Install system and python libraries
sudo apt update
sudo apt install -y python3-pip libopenblas-dev libopencv-dev gstreamer1.0-libcamera
export CMAKE_BUILD_PARALLEL_LEVEL=1
pip3 install flask pupil-apriltags opencv-python-headless --break-system-packages

# Clean up swap file
sudo swapoff /swapfile
sudo rm /swapfile
```

### 4.2. Running the Telemetry Reader

This script verifies the MAVLink connection between the Raspberry Pi and the Flight Controller.

1.  **Configure Connection:** Ensure the `system_address` in `code/telemetry_reader.py` matches your setup. For the physical drone, this should be `serial:///dev/serial0:57600`.
2.  **Run the script:**
    ```bash
    cd code
    python3 telemetry_reader.py
    ```

### 4.3. Running the Vision Streamer

This script tests the computer vision capabilities.

1.  **Save the code:** The code is documented in `reference/AprilTagTestResults.md`. Save it as `/home/pi/tag_bot.py` on the Raspberry Pi.
2.  **Run the script:**
    ```bash
    python3 /home/pi/tag_bot.py
    ```
3.  **View the feed:** Open a web browser on a device on the same network and navigate to `http://<RASPBERRY_PI_IP>:5000`.

## 5. Legal and Safety Compliance

All flight operations must adhere to local and federal laws.

- **Jurisdiction:** United States (FAA) and State of Kansas.
- **Key Requirements:** The operator must possess a **TRUST Certificate**, the drone must be **registered with the FAA**, and it must broadcast **Remote ID**. All flights must be conducted under **Visual Line of Sight (VLOS)** rules.

For a complete checklist and details, refer to the [LegalRequirements.md](reference/LegalRequirements.md) file.
