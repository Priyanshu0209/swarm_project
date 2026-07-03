import asyncio
from mavsdk import System

PORTS = [14540, 14541, 14542]

async def connect(port):
    drone = System()
    await drone.connect(system_address=f"udpin://0.0.0.0:{port}")

    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"Connected on {port}")
            return drone

async def main():
    await asyncio.gather(
        connect(14540),
        connect(14541),
        connect(14542)
    )

asyncio.run(main())
