# Autonomous Delivery Drone Project

## Project Overview

This project focuses on designing, building, and programming a fully autonomous drone for under $500. The primary objective is to enable the drone to perform short-range delivery tasks by navigating to GPS waypoints, identifying specific targets using computer vision (AprilTags), and accurately actuating a payload gripper for delivery.

This repository contains all relevant documentation, code, and progress tracking for the project.

## System Architecture

The drone utilizes a "Companion Computer" architecture, which effectively separates high-level decision-making processes from real-time flight control, ensuring both intelligence and stability.

-   **High-Level Controller (The "Brain"):** A **Raspberry Pi Zero 2 W** serves as the drone's brain. It executes the main mission logic, processes camera feeds for AprilTag detection, makes critical navigation decisions, and relays high-level commands to the flight controller.
-   **Low-Level Controller (The "Spine"):** A **Matek H743-SLIM** Flight Controller, powered by **ArduPilot** firmware, handles all real-time flight operations. This includes stabilizing the drone, managing motor controls, and interpreting essential sensor data such as GPS and IMU readings.
-   **Communication:** The Raspberry Pi and the Flight Controller communicate seamlessly via a **UART** connection using the **MAVLink** protocol. An HC-12 radio module is also connected to the Raspberry Pi, providing a secondary channel for emergency manual control and telemetry.

For detailed information on hardware connections and wiring, please refer to [HardwareAndWiring.md](reference/HardwareAndWiring.md).

## Core Software Components

The project's intelligence is primarily driven by Python scripts designed for specific functionalities.

### Telemetry Reader (`code/telemetry_reader.py`)

This script is crucial for establishing and maintaining communication with the Flight Controller. It uses the `mavsdk` library to connect to the flight controller via MAVLink, allowing access to vital telemetry data such as GPS position, battery status, and current flight mode. This forms the foundational layer for autonomous navigation.

### Vision Streamer & AprilTag Detector (`reference/AprilTagTestResults.md` contains `tag_bot.py`)

This component provides a standalone solution for real-time AprilTag detection and video streaming. It is intended for integration into the main flight script to enable target identification. Key functionalities include:
-   Capturing video from the Raspberry Pi camera using a GStreamer pipeline.
-   Detecting AprilTags in the video feed in real-time using `pupil-apriltags`.
-   Calculating the 3D pose and distance of detected tags.
-   Streaming the annotated video feed to a web browser for live monitoring using `flask`.

## Setup and Operation

To get started with the project, ensure you have Python 3.x installed along with the key libraries: `mavsdk`, `pupil-apriltags`, `opencv-python`, `flask`, and `numpy`. Detailed installation instructions and setup procedures can be found within the `GEMINI.md` and `reference/AprilTagTestResults.md` files.

---

This README provides a high-level overview. For more in-depth information, please explore the other documentation files within this repository.