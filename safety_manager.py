import math
import asyncio
from config import MIN_SAFE_DISTANCE, GEOFENCE_RADIUS, MAX_ALTITUDE

def _dist(lat1,lon1,lat2,lon2):
    R=6371000
    p1,p2=math.radians(lat1),math.radians(lat2)
    dp=math.radians(lat2-lat1); dl=math.radians(lon2-lon1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return R*2*math.atan2(math.sqrt(a),math.sqrt(1-a))

class SafetyManager:
    def __init__(self, telem, swarm):
        self.telem=telem; self.swarm=swarm
        self.home_lat=None; self.home_lon=None
        self.enabled=True; self._task=None

    def set_home(self,lat,lon):
        self.home_lat=lat; self.home_lon=lon

    async def start(self):
        self._task=asyncio.create_task(self._monitor())

    async def _monitor(self):
        while True:
            await asyncio.sleep(0.5)
            if not self.enabled:
                continue
            states=self.telem.all()
            names=list(states.keys())
            for i in range(len(names)):
                for j in range(i+1,len(names)):
                    s1=states[names[i]]; s2=states[names[j]]
                    if not (s1.in_air and s2.in_air):
                        continue
                    if _dist(s1.lat,s1.lon,s2.lat,s2.lon)<MIN_SAFE_DISTANCE:
                        print(f"[SAFETY] Collision risk: {names[i]} <-> {names[j]}")
                        await self.swarm.emergency_hover()
            for name,s in states.items():
                if s.rel_alt>MAX_ALTITUDE:
                    print(f"[SAFETY] {name} exceeded max alt {s.rel_alt:.1f}m")

    def stop(self):
        if self._task:
            self._task.cancel()
