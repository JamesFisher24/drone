# **Project Summary: Autonomous Delivery Drone**

## **1\. Project Overview**

This project aims to build a fully autonomous drone capable of navigating between GPS waypoints and performing pick-and-place tasks using computer vision. The system uses a "Companion Computer" architecture, where a Raspberry Pi Zero 2 W handles high-level intelligence and a dedicated Flight Controller manages low-level flight stability.

## **2\. System Architecture**

The drone uses a tiered control structure:

* **High-Level (Decision Making):** Raspberry Pi Zero 2 W. Runs computer vision (OpenCV) and mission logic.  
* **Low-Level (Flight Stability):** Flight Controller (FC) running ArduPilot or PX4. Handles real-time motor control and sensor fusion.  
* **Communication:** The Pi and FC communicate via **MAVLink** protocol over a physical UART (Serial) connection.

## **3\. Materials & Components**

### **3.1 Flight Hardware (The "Body")**

* **Frame:** F450 Quadcopter frame (or similar size for payload capacity).  
* **Motors:** 4x 920kV \- 1000kV Brushless Motors.  
* **ESCs:** 4x 30A Electronic Speed Controllers.  
* **Battery:** 3S or 4S LiPo (5000mAh+ recommended).  
* **Propellers:** 9-10 inch props matched to motors.

### **3.2 Intelligence & Control (The "Brain")**

* **Companion Computer:** Raspberry Pi Zero 2 W.  
* **Flight Controller:** Matek H743-SLIM (Best value) or Holybro Pixhawk 6C.  
* **GPS/Compass:** Holybro M8N or Matek M10Q-5883 (Connects to FC via UART/I2C).  
* **Vision Sensor:** Raspberry Pi Camera Module v2/v3 (Connects to Pi via CSI port).  
* **Power:** 5V BEC (Battery Eliminator Circuit) to provide clean power to the Raspberry Pi.

### **3.3 Payload Mechanism**

* **Actuator:** 2x MG996R or similar high-torque Servos for gripper actuation.
* **Mechanism:** Custom 3D-printed gripper controlled by Pi GPIO.

## **4\. Communication Map**

| Source | Destination | Protocol | Function |
| :---- | :---- | :---- | :---- |
| **GPS Module** | Flight Controller | UART / I2C | Provides Lat/Long and Heading data. |
| **Pi Camera** | Raspberry Pi Zero 2 W | CSI | Video feed for object/target detection. |
| **Raspberry Pi Zero 2 W** | Flight Controller | MAVLink (UART) | Sends high-level commands (e.g., "Go to Waypoint"). |
| **Flight Controller** | ESCs/Motors | PWM / DShot | Real-time stabilization and movement. |
| **RC Receiver** | Flight Controller | SBUS / PPM | Manual emergency override. |

## **5\. Software Stack**

* **Firmware:** ArduPilot (Copter) \- robust support for autonomous missions.  
* **OS:** Raspberry Pi OS (Lite) for the companion computer.  
* **Libraries:**  
  * **DroneKit-Python** or **MAVSDK-Python**: For MAVLink communication.  
  * **OpenCV**: For image processing and target identification.  
  * **RPi.GPIO**: For controlling the payload servo.

## **6\. Development Milestones**

1. **Phase 1: Manual Flight.** Build the drone and fly it via RC to verify stability and motor configuration.  
2. **Phase 2: GPS Navigation.** Configure the GPS and fly simple autonomous waypoint missions via Ground Control Station (Mission Planner/QGC).  
3. **Phase 3: Companion Link.** Establish MAVLink communication between Pi and FC. Verify telemetry (reading GPS data on the Pi).  
4. **Phase 4: Computer Vision.** Develop scripts to identify landing markers/objects using the camera.  
5. **Phase 5: Full Autonomy.** Integrate vision-based landing and payload actuation into a single mission script.