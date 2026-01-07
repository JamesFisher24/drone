import serial
import RPi.GPIO as GPIO
import time
import sys

SET_PIN = 22
PORT = "/dev/serial0"
GPIO.setmode(GPIO.BCM)
GPIO.setup(SET_PIN, GPIO.OUT, initial=GPIO.HIGH)

# Initialize Serial with a very low timeout
ser = serial.Serial(PORT, 9600, timeout=0.1)

def fast_manual():
    print("\n⚡ HIGH SPEED MODE (Type 'exit' to stop)")
    while True:
        msg = input("SEND > ")
        if msg.lower() == 'exit': break
        
        ser.reset_input_buffer()
        start = time.time()
        
        # Send without newline to save air-time bytes
        ser.write(msg.encode())
        
        # Immediate polling loop
        reply = b""
        timeout = 2.0 # Wait max 2s, but exit as soon as data arrives
        while (time.time() - start) < timeout:
            if ser.in_waiting > 0:
                reply += ser.read(ser.in_waiting)
                # If we got any data, wait a tiny bit for the rest then stop
                time.sleep(0.05) 
                break
            time.sleep(0.001) # High frequency polling
            
        if reply:
            ms = (time.time() - start) * 1000
            print(f"✅ REPLY: {reply.decode('utf-8', 'ignore')} | {ms:.1f}ms")
        else:
            print("❌ TIMEOUT")

if __name__ == "__main__":
    try: fast_manual()
    finally: GPIO.cleanup()