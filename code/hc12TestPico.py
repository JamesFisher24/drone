import machine
import utime

# --- CONFIG ---
CHANNEL = "021"
SET_PIN = machine.Pin(2, machine.Pin.OUT, value=1)
LED = machine.Pin("LED", machine.Pin.OUT)

# Fast Sync (Keep this robust to ensure it boots)
def sync():
    for baud in [9600, 1200]:
        u = machine.UART(0, baudrate=baud, tx=machine.Pin(0), rx=machine.Pin(1), timeout=100)
        SET_PIN.value(0)
        utime.sleep_ms(100)
        u.write("AT+FU3\r\n")
        utime.sleep_ms(50)
        u.write("AT+B9600\r\n")
        utime.sleep_ms(50)
        SET_PIN.value(1)
        utime.sleep_ms(100)

sync()
# Re-init for speed
uart = machine.UART(0, baudrate=9600, tx=machine.Pin(0), rx=machine.Pin(1), timeout=5)

print("⚡ Pico High-Speed Mirror Active...")

while True:
    if uart.any():
        LED.value(1)
        # 1. Immediate read
        data = uart.read()
        if data:
            # 2. Minimum turnaround for HC-12 hardware (approx 15-20ms)
            utime.sleep_ms(20) 
            uart.write(data)
        LED.value(0)
    # 3. Minimum tick for CPU responsiveness
    utime.sleep_ms(1)f
