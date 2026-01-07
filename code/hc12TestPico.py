import machine
import utime

# --- CONFIG ---
SET_PIN = machine.Pin(2, machine.Pin.OUT, value=1)
LED = machine.Pin("LED", machine.Pin.OUT)

# Standard UART initialization
uart = machine.UART(0, baudrate=9600, tx=machine.Pin(0), rx=machine.Pin(1))

print("⚡ Pico Newline Mirror Active...")

while True:
    if uart.any():
        LED.value(1)
        
        # 1. Read until \n is encountered
        data = uart.readline()
        
        if data:
            # Short delay to allow HC-12/Serial buffers to settle
            utime.sleep_ms(20) 
            
            # 2. Write data back (it already contains the \n from readline)
            uart.write(data)
            
        LED.value(0)
    
    utime.sleep_ms(1)