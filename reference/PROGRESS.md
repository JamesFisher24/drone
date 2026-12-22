# Project Progress

Milestone record for the Benedictine College Discovery Project — Autonomous Delivery Drone (<$500).

## 1. Project Setup & Planning
- [x] Project proposal approved & college Discovery Project funded ($485 BOM)
- [x] All components sourced and received

## 2. Hardware & Airframe
- [x] Quadcopter assembled (Matek H743-SLIM, 4-in-1 ESC, 4× BLDC motors, GPS, Remote ID)
- [x] Raspberry Pi Zero 2 W + Pi Camera Module 3 mounted and wired over UART MAVLink
- [x] ESP32 2.4 GHz Wi-Fi MAVLink telemetry link integrated (replacing initial HC-12 prototype)
- [x] Camera tilt servo (GPIO 25) and payload gripper servo (GPIO 23) integrated
- [x] Thrust-vs-power bench testing completed (2.3 kg measured max carrying capacity)

## 3. Firmware & Software
- [x] ArduPilot configured and flight-tuned on Matek H743-SLIM
- [x] AprilTag (`tag36h11`) detection, 3D pose estimation, and Flask MJPEG streaming implemented
- [x] `pymavlink` `SERVO_OUTPUT_RAW` mode switching and `LANDING_TARGET` precision-landing pipeline implemented in `code/drone.py`
- [x] Autonomous flight testing completed with live dual-can payload
- [x] Presented at Benedictine College Discovery Day
