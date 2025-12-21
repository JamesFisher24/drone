
import asyncio
from mavsdk import System


async def run():
    drone = System()
    
    # Connect to the drone
    # For SITL (Software In The Loop) simulation, use "udp://:14540"
    # For a Pixhawk connected via USB, use a serial connection like "serial:///dev/ttyACM0:57600"
    # For a Raspberry Pi connected to a Pixhawk via UART, it might be "serial:///dev/ttyAMA0:57600"
    print("Waiting for drone to connect...")
    await drone.connect(system_address="serial:///dev/serial0:57600")

    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break

    print("Waiting for drone to have a global position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate ok")
            break

    print_task = asyncio.ensure_future(print_telemetry(drone))

    await print_task


async def print_telemetry(drone):
    async for position in drone.telemetry.position():
        print(f"Position: Lat: {position.latitude_deg:.6f}, Lon: {position.longitude_deg:.6f}, Alt: {position.absolute_altitude_m:.2f}m")

    async for battery in drone.telemetry.battery():
        print(f"Battery: {battery.remaining_percent:.2f}% remaining")

    async for flight_mode in drone.telemetry.flight_mode():
        print(f"Flight Mode: {flight_mode}")


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(run())
