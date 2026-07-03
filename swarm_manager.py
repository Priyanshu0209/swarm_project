import asyncio
from leader import LeaderDrone
from follower import FollowerDrone
from formation_manager import FormationManager
from drone_connector import connect_all_drones, kill_servers
from config import SWARM_CONFIG, TAKEOFF_ALTITUDE

class SwarmManager:
    def __init__(self):
        self.leader = None
        self.followers = []
        self.formation = FormationManager()
        self._leader_north = 0.0
        self._leader_east  = 0.0
        self._leader_alt   = TAKEOFF_ALTITUDE
        self._leader_yaw   = 0.0
        self.is_flying     = False
        self.mission_paused= False

    async def connect_all(self):
        print("[Swarm] Starting mavsdk_server for all drones...")
        systems = await connect_all_drones()
        cfg = SWARM_CONFIG
        self.leader = LeaderDrone(system=systems[cfg["leader"]["name"]])
        for i, f in enumerate(cfg["followers"]):
            self.followers.append(
                FollowerDrone(
                    name=f["name"],
                    system=systems[f["name"]],
                    offset_index=i
                )
            )
        print("[Swarm] All drones connected!")
        # Start tracking leader immediately
        asyncio.create_task(self._track_pos())
        asyncio.create_task(self._track_yaw())

    async def _track_pos(self):
        async for p in self.leader.system.telemetry.position_velocity_ned():
            self._leader_north = p.position.north_m
            self._leader_east  = p.position.east_m
            alt = -p.position.down_m
            if alt > 0.5:
                self._leader_alt = alt

    async def _track_yaw(self):
        async for a in self.leader.system.telemetry.attitude_euler():
            self._leader_yaw = a.yaw_deg % 360

    async def takeoff(self):
        print("[Swarm] Takeoff sequence...")
        self.is_flying = True

        # Start sync loop before takeoff so targets update continuously
        asyncio.create_task(self._sync_loop())

        # Leader takeoff — wait for it
        await self.leader.arm_and_takeoff()

        # Followers — staggered
        for i, f in enumerate(self.followers):
            await asyncio.sleep(2)
            asyncio.create_task(f.arm_and_takeoff())

        print("[Swarm] All airborne — formation active!")

    async def _sync_loop(self):
        while self.is_flying:
            if not self.mission_paused:
                offsets = self.formation.get_offsets(len(self.followers))
                for i, f in enumerate(self.followers):
                    if i < len(offsets):
                        f.update_target(
                            self._leader_north,
                            self._leader_east,
                            self._leader_alt,
                            self._leader_yaw,
                            offsets[i]
                        )
            await asyncio.sleep(0.1)

    async def land(self):
        self.is_flying = False
        await asyncio.gather(
            self.leader.land(),
            *[f.land() for f in self.followers]
        )

    async def return_to_launch(self):
        self.is_flying = False
        await asyncio.gather(
            self.leader.return_to_launch(),
            *[f.return_to_launch() for f in self.followers]
        )

    async def emergency_hover(self):
        self.leader.hover()

    async def emergency_stop(self):
        self.is_flying = False
        await asyncio.gather(
            self.leader.emergency_stop(),
            *[f.emergency_stop() for f in self.followers]
        )

    def pause_mission(self):
        self.mission_paused = True
        self.leader.hover()
        print("[Swarm] Paused")

    def continue_mission(self):
        self.mission_paused = False
        print("[Swarm] Continued")

    def set_formation(self, name):
        self.formation.set_formation(name)

    def cleanup(self):
        kill_servers()
