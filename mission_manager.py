import asyncio
from mavsdk.mission import MissionItem, MissionPlan

class MissionManager:
    def __init__(self,leader_system):
        self.system=leader_system
        self.active=False; self.paused=False

    async def upload_and_run(self,waypoints):
        items=[]
        for wp in waypoints:
            items.append(MissionItem(
                latitude_deg=wp["lat"],longitude_deg=wp["lon"],
                relative_altitude_m=wp.get("alt",10.0),
                speed_m_s=wp.get("speed",3.0),
                is_fly_through=True,
                gimbal_pitch_deg=float("nan"),gimbal_yaw_deg=float("nan"),
                camera_action=MissionItem.CameraAction.NONE,
                loiter_time_s=wp.get("loiter_sec",0),
                camera_photo_interval_s=float("nan"),
                acceptance_radius_m=wp.get("acceptance_radius_m",2.0),
                yaw_deg=float("nan"),camera_photo_distance_m=float("nan"),
                vehicle_action=MissionItem.VehicleAction.NONE,
            ))
        await self.system.mission.upload_mission(MissionPlan(items))
        await self.system.action.arm()
        await self.system.mission.start_mission()
        self.active=True
        asyncio.create_task(self._monitor())

    async def _monitor(self):
        async for p in self.system.mission.mission_progress():
            print(f"[Mission] WP {p.current}/{p.total}")
            if p.current==p.total:
                print("[Mission] Complete!")
                self.active=False; break

    async def pause(self):
        await self.system.mission.pause_mission()
        self.paused=True

    async def resume(self):
        await self.system.mission.start_mission()
        self.paused=False

    async def abort(self):
        await self.system.mission.clear_mission()
        self.active=False; self.paused=False
