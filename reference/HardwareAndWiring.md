# Hardware and Wiring Guide

This document provides a comprehensive guide to the hardware setup and wiring for the autonomous delivery drone project.

## 1. System Architecture Overview

The drone uses a "Companion Computer" architecture:
*   **Flight Controller (FC):** The central hub for real-time flight control, power distribution, and motor control.
*   **Companion Computer (Raspberry Pi Zero 2 W):** Runs the high-level mission logic, including computer vision and navigation.

The two boards communicate via a UART connection using the MAVLink protocol.

## 2. Companion Computer Setup (Raspberry Pi Zero 2 W)

### 2.1. Pi to Flight Controller Wiring

A UART connection is required for MAVLink communication.

**Key Principle:** The Transmit (TX) pin of one device must connect to the Receive (RX) pin of the other.

| Component      | Pin              | Description | Connects to...       |
| -------------- | ---------------- | ----------- | -------------------- |
| Raspberry Pi Zero 2 W   | GPIO 14 (Pin 8)  | TXD         | Flight Controller RX |
| Raspberry Pi Zero 2 W   | GPIO 15 (Pin 10) | RXD         | Flight Controller TX |
| Raspberry Pi Zero 2 W   | Ground (Pin 6)   | GND         | Flight Controller GND|

**Important:**
*   **Common Ground:** All components must share a common ground.
*   **Power:** The Raspberry Pi Zero 2 W should be powered by a dedicated 5V source from the Flight Controller's BEC (Battery Eliminator Circuit), not directly from the battery.

### 2.2. Raspberry Pi OS Configuration

The Raspberry Pi's serial port needs to be configured for MAVLink.

1.  **Run `raspi-config`:**
    ```bash
    sudo raspi-config
    ```
2.  Go to `3 Interface Options` -> `I6 Serial Port`.
3.  When asked "Would you like a login shell to be accessible over serial?", answer **No**.
4.  When asked "Would you like the serial port hardware to be enabled?", answer **Yes**.
5.  Exit `raspi-config` and reboot.

The primary UART will now be available as `/dev/serial0`.

### 2.3. Python Script Configuration

The connection string in `code/telemetry_reader.py` is configured to use the serial port for communication with the Flight Controller.

*   **File:** `code/telemetry_reader.py`
*   **Connection String:** `await drone.connect(system_address="serial:///dev/serial0:57600")`

The baud rate (`57600`) must match the corresponding serial port's baud rate in your ArduPilot settings.

### 2.4. HC-12 Radio Wiring
The HC-12 radio provides a secondary channel for emergency manual control and telemetry.

| Component      | Pin              | Description | Connects to...       |
| -------------- | ---------------- | ----------- | -------------------- |
| Raspberry Pi Zero 2 W   | GPIO 23 (Pin 16) | TXD         | HC-12 RXD |
| Raspberry Pi Zero 2 W   | GPIO 24 (Pin 18) | RXD         | HC-12 TXD |
| Raspberry Pi Zero 2 W   | Ground (Pin 20)  | GND         | HC-12 GND |
| Raspberry Pi Zero 2 W   | 5V (Pin 2 or 4)  | VCC         | HC-12 VCC |

## 3. Drone Component Wiring

### 3.1. Power System

| From Component | From Pad/Pin | To Component       | To Pad/Pin         | Voltage        | Notes                                                                           |
| -------------- | ------------ | ------------------ | ------------------ | -------------- | ------------------------------------------------------------------------------- |
| LiPo Battery   | XT60 Plug    | Flight Controller  | Battery Input Pads | Battery Voltage  | **Check polarity!** Red to `+` (VBAT), Black to `-` (GND).                     |
| Flight Controller | ESC Power Pads | ESCs (x4)          | Power Input Pads   | Battery Voltage  | Each ESC receives full battery voltage from the FC's power distribution.      |
| Flight Controller | 5V BEC Output  | Raspberry Pi Zero 2 W     | 5V Pin (Pin 2 or 4) | 5V             | Use a regulated 5V output from the FC.                                         |
| Flight Controller | 5V BEC Output  | GPS Module       | VCC/5V Pin         | 5V             | Most GPS modules run on 5V.                                                     |
| Flight Controller | 5V BEC Output  | Payload Servos (x2)    | Power Pin          | 5V             | Servos require a stable 5V supply.                                              |
| ESCs (x4)         | Motor Pads   | Motors (x4)      | Motor Wires        | Variable AC    | Order doesn't matter initially. Swap any two wires to reverse motor direction.  |

### 3.2. Signal Connections

| From Component        | From Pad/Pin      | To Component     | To Pad/Pin         | Protocol   | Notes                                                                    |
| --------------------- | ----------------- | ---------------- | ------------------ | ---------- | ------------------------------------------------------------------------ |
| Flight Controller     | Motor Signal Pads | ESCs (x4)        | Signal Pin         | DShot/PWM  | Connect the signal wire from each ESC to the corresponding motor pad (M1-M4). |
| Flight Controller     | UART TX/RX        | GPS Module       | RX/TX Pin          | UART       | For receiving GPS data. Cross TX to RX.                                  |
| Raspberry Pi Zero 2 W | UART TX/RX        | HC-12 Module     | RX/TX Pin          | UART       | For emergency telemetry and control. Cross TX to RX.                     |
| Raspberry Pi Zero 2 W          | CSI Port          | Pi Camera        | Ribbon Cable Port  | CSI        | Connects the camera module directly to the Pi.                           |
| Raspberry Pi Zero 2 W          | GPIO Pins (e.g., 18, 23) | Payload Servos (x2)    | Signal Pin         | PWM        | The servo's signal pin is connected to a GPIO pin for control.           |

**Reminder:** All components must share a common ground (GND) to function correctly.
