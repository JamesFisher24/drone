from pymavlink import mavutil

# Connect to the Flight Controller (assuming Serial on Pi Zero GPIO pins)
# /dev/serial0 is common for Pi Zero; baud 57600 or 115200
connection = mavutil.mavlink_connection('/dev/serial0', baud=115200)
# Extract translation vector (x, y, z)
# x = right/left, y = down/up, z = distance forward
pose_t = tag.pose_t.flatten() 
x, y, z = pose_t[0], pose_t[1], pose_t[2]

# Calculate angles in radians (required for MAVLink)
angle_x = np.arctan2(x, z)
angle_y = np.arctan2(y, z)

# Send the MAVLink LANDING_TARGET message
connection.mavlink.landing_target_send(
    0,               # Time since boot (can be 0)
    0,               # Target number (usually 0)
    mavutil.mavlink.MAV_FRAME_BODY_NED, # Frame (relative to drone)
    angle_x,         # Angle X (radians)
    angle_y,         # Angle Y (radians)
    z,               # Distance to target (meters)
    0, 0             # Size of target in radians (optional)
)