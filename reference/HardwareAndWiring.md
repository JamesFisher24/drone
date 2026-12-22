# Hardware and Wiring Guide

Hardware setup, power distribution, and signal wiring for the Autonomous Delivery Drone.

## 1. System Architecture Overview

The drone uses a two-tier **Companion Computer** architecture:
- **Flight Controller (Matek H743-SLIM / ArduPilot):** Handles real-time flight stabilization, GPS waypoint navigation, motor outputs, and FAA Remote ID.
- **Companion Computer (Raspberry Pi Zero 2 W):** Runs onboard Python vision (AprilTags), payload/camera servo actuation, and live video streaming.
- **Telemetry Link (ESP32 2.4 GHz Wi-Fi):** Bridges MAVLink telemetry between the flight controller and ground control station.

## 2. Companion Computer Setup (Raspberry Pi Zero 2 W)

### 2.1. Pi to Flight Controller Wiring (UART MAVLink)

Connect TX → RX and RX → TX with a shared ground:

| Component | Pin | Description | Connects To |
| --- | --- | --- | --- |
| Raspberry Pi Zero 2 W | GPIO 14 (Pin 8) | TXD | Flight Controller RX |
| Raspberry Pi Zero 2 W | GPIO 15 (Pin 10) | RXD | Flight Controller TX |
| Raspberry Pi Zero 2 W | Ground (Pin 6) | GND | Flight Controller GND |

- **Power:** Power the Raspberry Pi Zero 2 W from a regulated 5V BEC output on the flight controller, not directly from the LiPo battery.

### 2.2. Raspberry Pi OS Serial Configuration

1. Run `sudo raspi-config` → `3 Interface Options` → `I6 Serial Port`.
2. Login shell accessible over serial: **No**.
3. Serial port hardware enabled: **Yes**.
4. Reboot. The UART interface is available at `/dev/serial0`.

### 2.3. Software Connection (`code/drone.py`)

`code/drone.py` connects to ArduPilot using `pymavlink`:

- **Port:** `/dev/serial0`
- **Baud Rate:** `57600` (must match the configured ArduPilot `SERIALx_BAUD` and `SERIALx_PROTOCOL = 2` for MAVLink 2)
- **Control Channels (`SERVO_OUTPUT_RAW`):**
  - `servo8_raw`: Mode switch (`1300` = video, `1500` = image, `1700` = apriltag)
  - `servo10_raw`: Camera tilt angle (non-AprilTag modes)
  - `servo11_raw`: Payload gripper (`1000` = open, `1200` = closed)

### 2.4. ESP32 2.4 GHz Wi-Fi MAVLink Telemetry

An ESP32 module connects directly to a dedicated UART on the flight controller to provide 2.4 GHz Wi-Fi MAVLink telemetry to the ground control station independently of the Raspberry Pi.

| Component | Pin | Description | Connects To |
| --- | --- | --- | --- |
| Flight Controller | UART TX (e.g., TX2) | TXD | ESP32 RX |
| Flight Controller | UART RX (e.g., RX2) | RXD | ESP32 TX |
| Flight Controller | Ground | GND | ESP32 GND |
| Flight Controller | 5V BEC | VCC | ESP32 5V/VIN |

Configure the corresponding ArduPilot serial port for **MAVLink 2** (`SERIALx_PROTOCOL = 2`) at the baud rate configured on the ESP32 bridge.

## 3. Drone Power & Signal Connections

### 3.1. Power System

| From | Pad / Pin | To | Pad / Pin | Voltage | Notes |
| --- | --- | --- | --- | --- | --- |
| LiPo Battery | XT60 Plug | Flight Controller / 4-in-1 ESC | VBAT / GND | Battery Voltage | Verify polarity before power-up. |
| Flight Controller | 5V BEC | Raspberry Pi Zero 2 W | 5V (Pin 2/4) | 5V | Regulated 5V supply. |
| Flight Controller | 5V BEC | GPS Module & ESP32 | VCC / 5V | 5V | Shared ground required. |
| Flight Controller | 5V BEC | Camera & Gripper Servos | Power | 5V | Regulated servo rail. |
| 4-in-1 ESC | Motor Pads | Brushless Motors (×4) | Motor Leads | 3-Phase AC | Swap any two leads or reverse in BLHeli/ArduPilot to set spin direction. |

### 3.2. Signal Connections

| From | Pin | To | Pin | Protocol | Notes |
| --- | --- | --- | --- | --- | --- |
| Flight Controller | M1–M4 | 4-in-1 ESC | Signal 1–4 | DShot / PWM | Motor outputs. |
| Flight Controller | UART TX/RX | GPS Module | RX/TX | UART | Cross TX to RX. |
| Flight Controller | UART TX/RX | ESP32 Telemetry | RX/TX | UART (MAVLink 2) | 2.4 GHz Wi-Fi ground telemetry. |
| Raspberry Pi Zero 2 W | CSI Port | Pi Camera Module 3 | CSI Ribbon | CSI | Video capture via `libcamerasrc`. |
| Raspberry Pi Zero 2 W | GPIO 25 | Camera Tilt Servo | Signal | Hardware PWM (`pigpio`) | Aimed downward in AprilTag mode. |
| Raspberry Pi Zero 2 W | GPIO 23 | Payload Gripper Servo | Signal | Hardware PWM (`pigpio`) | Opens/closes on channel 11. |

All subsystems must share a common ground (GND).
