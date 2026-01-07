import serial
import time

PORT = "/dev/cu.usbserial-0001"

# Set a longer timeout since readline() will block until \n is found
ser = serial.Serial(PORT, 9600, timeout=2.0)

def fast_manual():
    print("\n⚡ (Type 'exit' to stop)")
    while True:
        msg = input("SEND > ")
        if msg.lower() == 'exit': break
        
        ser.reset_input_buffer()
        start = time.time()
        
        # 1. Append the newline character and encode
        formatted_msg = (msg + "\n").encode()
        ser.write(formatted_msg)
        
        # 2. Use readline() - it waits for the Pico's \n reply
        reply = ser.readline()
            
        if reply:
            ms = (time.time() - start) * 1000
            # Strip the newline for clean printing
            clean_reply = reply.decode('utf-8', 'ignore').strip()
            print(f"✅ REPLY: {clean_reply} | {ms:.1f}ms")
        else:
            print("❌ TIMEOUT (No newline received)")

if __name__ == "__main__":
    try: fast_manual()
    except KeyboardInterrupt: pass