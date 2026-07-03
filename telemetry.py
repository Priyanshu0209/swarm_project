import asyncio
from dataclasses import dataclass

@dataclass
class DroneState:
    name: str = ""
    connected: bool = False
    armed: bool = False
    flight_mode: str = "UNKNOWN"
    lat: float = 0.0
    lon: float = 0.0
    abs_alt: float = 0.0
    rel_alt: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    vz: float = 0.0
    heading: float = 0.0
    battery_pct: float = 100.0
    gps_fix: int = 0
    gps_sats: int = 0
    in_air: bool = False

class TelemetryManager:
    def __init__(self, drones: dict):
        self.drones = drones
        self.states = {name: DroneState(name=name) for name in drones}
        self._tasks = []

    async def start(self):
        for name, system in self.drones.items():
            self._tasks.append(asyncio.create_task(self._track(name, system)))

    async def _track(self, name, system):
        s = self.states[name]
        s.connected = True
        async def pos():
            async for p in system.telemetry.position():
                s.lat=p.latitude_deg; s.lon=p.longitude_deg
                s.abs_alt=p.absolute_altitude_m; s.rel_alt=p.relative_altitude_m
        async def vel():
            async for v in system.telemetry.velocity_ned():
                s.vx=v.north_m_s; s.vy=v.east_m_s; s.vz=v.down_m_s
        async def att():
            async for a in system.telemetry.attitude_euler():
                s.heading=a.yaw_deg % 360
        async def arm():
            async for a in system.telemetry.armed():
                s.armed=a
        async def mode():
            async for m in system.telemetry.flight_mode():
                s.flight_mode=str(m).replace("FlightMode.","")
        async def bat():
            async for b in system.telemetry.battery():
                s.battery_pct=min(100,max(0,b.remaining_percent))
        async def gps():
            async for g in system.telemetry.gps_info():
                s.gps_fix=g.fix_type.value; s.gps_sats=g.num_satellites
        async def air():
            async for i in system.telemetry.in_air():
                s.in_air=i
        await asyncio.gather(pos(),arm())

    def get(self, name):
        return self.states.get(name, DroneState())

    def all(self):
        return self.states

    def stop(self):
        for t in self._tasks:
            t.cancel()
