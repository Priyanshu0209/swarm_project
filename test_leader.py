import asyncio
from mavsdk import System

async def main():
    drone = System()

    await drone.connect(
        system_address="udpin://0.0.0.0:14590"
    )

    print("Waiting for connection...")

    async for state in drone.core.connection_state():
        print(state)
        if state.is_connected:
            print("CONNECTED")
            break

asyncio.run(main())
