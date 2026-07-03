SWARM_CONFIG = {
    "leader": {
        "instance": 0,
        "sys_id": 1,
        "port": 14650,
        "name": "Leader"
    },
    "followers": [
        {
            "instance": 1,
            "sys_id": 2,
            "port": 14651,
            "name": "F1"
        },
        {
            "instance": 2,
            "sys_id": 3,
            "port": 14652,
            "name": "F2"
        }
    ]
}

MAVSDK_SERVER = "/home/priyanshu/swarm_project/swarm_env/lib/python3.12/site-packages/mavsdk/bin/mavsdk_server"

TAKEOFF_ALTITUDE = 10.0
MAX_ALTITUDE = 50.0
MIN_ALTITUDE = 1.5

DEFAULT_SPEED = 2.0
MAX_SPEED = 8.0
SPEED_STEP = 0.5

ALTITUDE_STEP = 1.0
YAW_RATE = 20.0
MOVE_STEP = 0.5

MIN_SAFE_DISTANCE = 2.0
GEOFENCE_RADIUS = 200.0
COMM_TIMEOUT = 3.0

FORMATION_SPACING = 3.0

TELEMETRY_HZ = 10
DASHBOARD_HZ = 1
