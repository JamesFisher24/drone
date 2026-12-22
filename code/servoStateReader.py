from pymavlink import mavutil
import time
import csv

# Configuration
PORT = '/dev/serial0'
BAUD = 57600
LOG_FILE = "servo_logs.csv"

def start_logging():
    master = mavutil.mavlink_connection(PORT, baud=BAUD)
    
    print("Waiting for heartbeat...")
    master.wait_heartbeat()
    print(f"Connected to System {master.target_system}")

    # Request data stream (specifically for RC/Servo outputs)
    master.mav.request_data_stream_send(
        master.target_system, master.target_component,
        mavutil.mavlink.MAV_DATA_STREAM_RC_CHANNELS, 10, 1)

    # Prepare the CSV file
    with open(LOG_FILE, mode='w', newline='') as f:
        writer = csv.writer(f)
        # Create header: Timestamp + Servo1 through Servo16
        header = ['timestamp'] + [f'servo{i}' for i in range(1, 17)]
        writer.writerow(header)

        print(f"Logging started. Saving to {LOG_FILE}...")
        print("Press Ctrl+C to stop.\n")

        try:
            while True:
                msg = master.recv_match(type='SERVO_OUTPUT_RAW', blocking=True)
                if msg:
                    # Collect all 16 channels into a list
                    # ArduPilot uses servo1_raw through servo16_raw
                    channels = [
                        msg.servo1_raw, msg.servo2_raw, msg.servo3_raw, msg.servo4_raw,
                        msg.servo5_raw, msg.servo6_raw, msg.servo7_raw, msg.servo8_raw,
                        msg.servo9_raw, msg.servo10_raw, msg.servo11_raw, msg.servo12_raw,
                        msg.servo13_raw, msg.servo14_raw, msg.servo15_raw, msg.servo16_raw
                    ]
                    
                    timestamp = time.time()
                    writer.writerow([timestamp] + channels)
                    
                    # Print first 8 channels to terminal for a quick view
                    print(f"[{timestamp:.2f}] PWM: {channels[:8]}")

        except KeyboardInterrupt:
            print(f"\nLogging stopped. Data saved to {LOG_FILE}")

if __name__ == "__main__":
    start_logging()