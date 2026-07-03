import asyncio, math
from mavsdk import System
from mavsdk.offboard import OffboardError, PositionNedYaw
from config import TAKEOFF_ALTITUDE

class FollowerDrone:
    def __init__(self, name: str, system: System, offset_index: int):
        self.name = name
        self.system = system
        self.offset_index = offset_index
        self.connected = True
        self.in_offboard = False
        self._task = None
        self.target_north = 0.0
        self.target_east  = 0.0
        self.target_alt   = TAKEOFF_ALTITUDE
        self.target_yaw   = 0.0

    async def arm_and_takeoff(self):
        print(f"[{self.name}] Arming...")
        await self.system.action.arm()
        await self.system.action.set_takeoff_altitude(TAKEOFF_ALTITUDE)
        print(f"[{self.name}] Takeoff...")
        await self.system.action.takeoff()
        # Wait until airborne
        async for inair in self.system.telemetry.in_air():
            if inair:
                break
        print(f"[{self.name}] Airborne!")
        await asyncio.sleep(5)
        await self._start_offboard()

    async def _start_offboard(self):
        print(f"[{self.name}] Enabling offboard...")
        # Send 30 setpoints — PX4 needs this before offboard starts
        for _ in range(30):
            try:
                await self.system.offboard.set_position_ned(
                    PositionNedYaw(
                        self.target_north,
                        self.target_east,
                        -self.target_alt,
                        self.target_yaw
                    ))
            except Exception:
                pass
            await asyncio.sleep(0.05)

        try:
            await self.system.offboard.start()
            self.in_offboard = True
            print(f"[{self.name}] Offboard active!")
            self._task = asyncio.create_task(self._follow_loop())
        except OffboardError as e:
            print(f"[{self.name}] Retry offboard...")
            await asyncio.sleep(1)
            try:
                await self.system.offboard.start()
                self.in_offboard = True
                print(f"[{self.name}] Offboard active!")
                self._task = asyncio.create_task(self._follow_loop())
            except Exception as e2:
                print(f"[{self.name}] Failed: {e2}")

    async def _follow_loop(self):
        while self.in_offboard:
            try:
                await self.system.offboard.set_position_ned(
                    PositionNedYaw(
                        self.target_north,
                        self.target_east,
                        -self.target_alt,
                        self.target_yaw
                    ))
            except Exception:
                pass
            await asyncio.sleep(0.05)

    def update_target(self, leader_north, leader_east,
                      leader_alt, leader_yaw, offset):
        on, oe, od = offset
        rad = math.radians(leader_yaw)
        self.target_north = leader_north + on*math.cos(rad) - oe*math.sin(rad)
        self.target_east  = leader_east  + on*math.sin(rad) + oe*math.cos(rad)
        self.target_alt   = leader_alt   + od
        self.target_yaw   = leader_yaw

    async def land(self):
        if self.in_offboard:
            try: await self.system.offboard.stop()
            except: pass
            self.in_offboard = False
        await self.system.action.land()
        print(f"[{self.name}] Landing")

    async def return_to_launch(self):
        if self.in_offboard:
            try: await self.system.offboard.stop()
            except: pass
            self.in_offboard = False
        await self.system.action.return_to_launch()
        print(f"[{self.name}] RTL")

    async def emergency_stop(self):
        try: await self.system.offboard.stop()
        except: pass
        await self.system.action.kill()
        print(f"[{self.name}] KILLED")
