# **GEMINI.md: Autonomous Delivery Drone**

## **Project Overview**

This project is for building a fully autonomous drone for less than $500. The drone will be capable of navigating between GPS waypoints and performing pick-and-place tasks using computer vision.

### Hardware and Wiring

For detailed instructions on wiring all drone components and configuring the Raspberry Pi, please refer to the comprehensive guide:
*   [HardwareAndWiring.md](HardwareAndWiring.md)

The system uses a "Companion Computer" architecture:
*   **High-Level (Decision Making):** A Raspberry Pi (4, 5, or Zero 2 W) runs the main mission logic, including computer vision tasks.
*   **Low-Level (Flight Stability):** A dedicated Flight Controller (like Matek H743-SLIM) running ArduPilot firmware handles the real-time flight control.

Communication between the Raspberry Pi and the Flight Controller is handled by the MAVLink protocol over a UART connection.

The computer vision aspect of the project will use AprilTags for precise landing and navigation. The `AprilTagTestResults.md` file contains a detailed guide and Python code for setting up a Raspberry Pi for this purpose.

## **Building and Running**

As the project is in its early stages, there are no build or run commands yet. The `code` directory is currently empty.

Based on the documentation, the software stack will be:
*   **OS:** Raspberry Pi OS (Lite)
*   **Firmware:** ArduPilot (Copter)
*   **Python Libraries:**
    *   `DroneKit-Python` or `MAVSDK-Python` for MAVLink communication.
    *   `OpenCV` for image processing.
    *   `pupil-apriltags` for efficient AprilTag detection.
    *   `RPi.GPIO` for controlling the payload mechanism.

**Building and Running**

To run the telemetry script:

1.  **Install MAVSDK-Python:**
    ```bash
    pip install mavsdk
    ```
    (Refer to the official MAVSDK-Python documentation for the latest installation instructions and any platform-specific dependencies.)

2.  **Run the Telemetry Script:**
    Navigate to the project root directory and execute the script:
    ```bash
    python code/telemetry_reader.py
    ```
    If you are connecting to a physical flight controller via serial, you will need to modify the `system_address` in `telemetry_reader.py` accordingly (e.g., `serial:///dev/ttyACM0:57600`). For SITL (Software In The Loop) simulation, `udp://:14540` is generally correct.

## **Development Conventions**

*   The project is being developed with a strong emphasis on documentation, as evidenced by the detailed markdown files.
*   The Python code in `AprilTagTestResults.md` follows good practices, including using classes for hardware abstraction and providing detailed setup instructions.
*   The project aims for a modular design, separating high-level logic on the companion computer from the real-time tasks of the flight controller.
