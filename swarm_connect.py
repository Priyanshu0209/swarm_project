import asyncio
from mavsdk import System

PORTS = {
    "Leader":14650,
    "Follower1":14651,
    "Follower2":14652,
    "Follower3":14653,
    "Follower4":14654
}

async def connect(name, port):
    drone = System()

    await drone.connect(
        system_address=f"udpin://0.0.0.0:{port}"
    )

    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"{name} Connected")
            break

    return drone

async def main():

    drones=[]

    for name, port in PORTS.items():
        drones.append(
            await connect(name, port)
        )

    print("All drones connected")

asyncio.run(main())
