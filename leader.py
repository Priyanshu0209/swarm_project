import asyncio, math
from mavsdk import System
from mavsdk.offboard import OffboardError, VelocityNedYaw
from config import TAKEOFF_ALTITUDE, DEFAULT_SPEED, YAW_RATE

class LeaderDrone:
    def __init__(self, system: System):
        self.system = system
        self.connected = True
        self.armed = False
        self.in_offboard = False
        self.vx = 0.0; self.vy = 0.0; self.vz = 0.0
        self.yaw = 0.0
        self.speed = DEFAULT_SPEED
        self._offboard_task = None
        self._hover = True

    async def arm_and_takeoff(self):
        print("[Leader] Arming...")
        await self.system.action.arm()
        self.armed = True
        await self.system.action.set_takeoff_altitude(TAKEOFF_ALTITUDE)
        print(f"[Leader] Taking off to {TAKEOFF_ALTITUDE}m...")
        await self.system.action.takeoff()
        # Wait until airborne
        async for inair in self.system.telemetry.in_air():
            if inair:
                break
        await asyncio.sleep(3)
        await self._start_offboard()

    async def _start_offboard(self):
        # Send multiple setpoints before enabling
        for _ in range(10):
            await self.system.offboard.set_velocity_ned(
                VelocityNedYaw(0, 0, 0, self.yaw))
            await asyncio.sleep(0.05)
        try:
            await self.system.offboard.start()
            self.in_offboard = True
            print("[Leader] Offboard active")
            self._offboard_task = asyncio.create_task(self._offboard_loop())
        except OffboardError as e:
            print(f"[Leader] Offboard error: {e}")

    async def _offboard_loop(self):
        while self.in_offboard:
            if self._hover:
                cmd = VelocityNedYaw(0, 0, 0, self.yaw)
            else:
                rad = math.radians(self.yaw)
                rvx = self.vx*math.cos(rad) - self.vy*math.sin(rad)
                rvy = self.vx*math.sin(rad) + self.vy*math.cos(rad)
                cmd = VelocityNedYaw(rvx, rvy, self.vz, self.yaw)
            try:
                await self.system.offboard.set_velocity_ned(cmd)
            except Exception:
                pass
            await asyncio.sleep(0.05)

    def move_forward(self):  self.vx=self.speed;  self.vy=0; self._hover=False
    def move_backward(self): self.vx=-self.speed; self.vy=0; self._hover=False
    def move_left(self):     self.vy=-self.speed; self.vx=0; self._hover=False
    def move_right(self):    self.vy=self.speed;  self.vx=0; self._hover=False
    def move_up(self):       self.vz=-self.speed; self._hover=False
    def move_down(self):     self.vz=self.speed;  self._hover=False
    def rotate_left(self):   self.yaw=(self.yaw-YAW_RATE)%360
    def rotate_right(self):  self.yaw=(self.yaw+YAW_RATE)%360

    def hover(self):
        self.vx=0; self.vy=0; self.vz=0; self._hover=True

    def stop_move(self):
        self.vx=0; self.vy=0; self.vz=0; self._hover=True

    def increase_speed(self):
        from config import MAX_SPEED, SPEED_STEP
        self.speed = min(self.speed+SPEED_STEP, MAX_SPEED)
        print(f"[OK] Speed: {self.speed:.1f} m/s")

    def decrease_speed(self):
        from config import SPEED_STEP
        self.speed = max(self.speed-SPEED_STEP, 0.5)
        print(f"[OK] Speed: {self.speed:.1f} m/s")

    async def land(self):
        self.hover()
        if self.in_offboard:
            try:
                await self.system.offboard.stop()
            except Exception: pass
            self.in_offboard = False
        await self.system.action.land()
        print("[Leader] Landing")

    async def return_to_launch(self):
        self.hover()
        if self.in_offboard:
            try:
                await self.system.offboard.stop()
            except Exception: pass
            self.in_offboard = False
        await self.system.action.return_to_launch()
        print("[Leader] RTL")

    async def emergency_stop(self):
        try: await self.system.offboard.stop()
        except: pass
        await self.system.action.kill()
        print("[Leader] KILLED")
