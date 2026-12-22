import os
from gpiozero import AngularServo
from time import sleep

# Force gpiozero to use the hardware-timed pigpio library for smooth movement
os.environ["GPIOZERO_PIN_FACTORY"] = "pigpio"

# Configure the servo with your specific 1ms - 4ms timing
servo = AngularServo(
    23,                     # GPIO Pin 23
    min_angle=0,            # Mapping 1ms to 0 degrees
    max_angle=180,          # Mapping 4ms to 180 degrees
    min_pulse_width=0.001,  # 1ms in seconds
    max_pulse_width=0.004   # 4ms in seconds
)

try:
    while True:
        print("Moving to 0° (1ms)")
        servo.angle = 0
        sleep(2)

        print("Moving to 90° (2.5ms)")
        servo.angle = 90
        sleep(2)

        print("Moving to 180° (4ms)")
        servo.angle = 180
        sleep(2)

        print("Moving back to 90° (2.5ms)")
        servo.angle = 90
        sleep(2)

except KeyboardInterrupt:
    print("\nProgram stopped.")
    servo.detach() # Stop sending PWM signals to rest the motor