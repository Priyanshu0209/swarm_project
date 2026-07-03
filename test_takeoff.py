import asyncio
from mavsdk import System

async def connect(port):
    drone = System()

    await drone.connect(
        system_address=f"udp://:{port}"
    )

    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"Connected {port}")
            return drone

async def main():

    leader, f1, f2 = await asyncio.gather(
        connect(14540),
        connect(14541),
        connect(14542)
    )

    print("Arming...")

    await leader.action.arm()
    await f1.action.arm()
    await f2.action.arm()

    print("Takeoff...")

    await leader.action.takeoff()
    await f1.action.takeoff()
    await f2.action.takeoff()

    await asyncio.sleep(15)

    print("Landing...")

    await leader.action.land()
    await f1.action.land()
    await f2.action.land()

asyncio.run(main())
